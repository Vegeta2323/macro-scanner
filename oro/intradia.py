"""Backtest intradía: comprar una caída fuerte dentro de la sesión y cerrar antes del cierre.

Datos: velas de 60 min de GC=F en Yahoo (solo ~2 años disponibles).
Sesión: de 18:00 a 17:00 hora de Nueva York. Se cierra todo antes del rollover de las 17:00,
así que no hay swap. Coste: spread de 0,30 $/oz por operación. Riesgo: 1 % por operación.
Señal: el cierre de una vela de 60 min queda k·ATR_diario por debajo de la apertura de la sesión
(ATR diario de 14 días, conocido al empezar la sesión). Entrada en la apertura de la vela siguiente.
"""
import itertools
import numpy as np, pandas as pd
from motor import cargar, SPREAD, RIESGO, APALANC_MAX, metricas

H = pd.read_csv("data/GC_F_60m.csv", index_col=0)
H.index = pd.to_datetime(H.index, utc=True).tz_convert("America/New_York")
H = H[["Open", "High", "Low", "Close"]].dropna()
H = H[(H.Close > 0) & (H.Low > 0)]
H["sesion"] = (H.index + pd.Timedelta(hours=6)).date          # 18:00 ET abre la sesión del día siguiente
H["hora"] = H.index.hour
DIA = cargar()
atr = DIA.ATR.shift(1); atr.index = atr.index.date              # ATR del día anterior
tend = DIA.F_TEND.shift(1); tend.index = tend.index.date
macro = DIA.F_MACRO.shift(1); macro.index = macro.index.date


def bt(k=1.0, stop=1.0, objetivo="apertura", filtro="ninguno", horas=(3, 15)):
    cap, eq, trades = 100_000.0, [], []
    for ses, g in H.groupby("sesion"):
        a = atr.get(ses, np.nan)
        if np.isnan(a) or len(g) < 10:
            continue
        if filtro == "tend" and not bool(tend.get(ses, False)):
            continue
        if filtro == "tend+macro" and not (bool(tend.get(ses, False)) and bool(macro.get(ses, False))):
            continue
        o0 = g.Open.iloc[0]
        g = g[g.index.hour != 17]
        rows = g.itertuples()
        pos = None; entrar = False
        lista = list(rows)
        for j, r in enumerate(lista):
            if entrar and pos is None:
                px = r.Open; st = px - stop * a
                oz = min(cap * RIESGO / (px - st), cap * APALANC_MAX / px)
                obj = o0 if objetivo == "apertura" else (px + (o0 - px) * 0.5 if objetivo == "mitad" else None)
                pos = dict(px=px, st=st, oz=oz, obj=obj, t=r.Index); entrar = False
            if pos is not None:
                sal = None
                if r.Low <= pos["st"]:
                    sal, mot = min(r.Open, pos["st"]), "stop"
                elif pos["obj"] is not None and r.High >= pos["obj"]:
                    sal, mot = max(r.Open, pos["obj"]), "objetivo"
                elif j == len(lista) - 1:
                    sal, mot = r.Close, "cierre sesión"
                if sal is not None:
                    pnl = pos["oz"] * (sal - pos["px"] - SPREAD)
                    trades.append(dict(entrada=pos["t"], salida=r.Index, px_entrada=pos["px"], px_salida=sal, motivo=mot,
                                       sesiones=1, pnl=pnl, R=pnl / (pos["oz"] * (pos["px"] - pos["st"]))))
                    cap += pnl; break
            elif (horas[0] <= r.hora < horas[1]) and r.Close <= o0 - k * a and j < len(lista) - 1:
                entrar = True
        eq.append((pd.Timestamp(ses), cap))
    t = pd.DataFrame(trades)
    e = pd.Series(dict(eq)).sort_index()
    return t, e


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    res = []
    for k, s, o, f in itertools.product([0.5, 0.75, 1.0, 1.5], [0.5, 1.0], ["apertura", "mitad", "ninguno"], ["ninguno", "tend", "tend+macro"]):
        t, e = bt(k, s, o, f)
        m = metricas(t, e) if len(t) else dict(ops=0)
        if len(t):
            m["exposicion"] = np.nan
        res.append(dict(k_atr=k, stop_atr=s, objetivo=o, filtro=f, **m))
    r = pd.DataFrame(res)
    r.to_csv("resultados/grid_intradia.csv", index=False)
    print(H.index[0], "→", H.index[-1], "| sesiones:", H.sesion.nunique())
    print(r.sort_values("R_medio", ascending=False).drop(columns=["exposicion", "sesiones_med"]).round(3).to_string(index=False))
    print("\nR medio mediano por k y filtro:")
    print(r.pivot_table(index="k_atr", columns="filtro", values="R_medio", aggfunc="median").round(3).to_string())

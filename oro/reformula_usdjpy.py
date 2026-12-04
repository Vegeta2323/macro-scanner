"""Reformulación de las compras de USDJPY tras las pérdidas del 2 y 4-12-2026.
Parte de la versión v1.10 (JM+JO+JD, una compra a la vez, stop 2 ATR) y prueba cambios con 22 años de datos de MT4.
Un cambio solo vale si mejora el R medio en los tres periodos (A 2005-12, B 2013-18, C 2019-26) sin dejar demasiado pocas operaciones."""
import numpy as np, pandas as pd
import scalp as s

d = s.cargar("USDJPY", "1h", "mt4")
diario = d.Close.resample("1D").last().dropna()
DIST = (diario / diario.rolling(252).max() - 1).shift(1)
d["DIST252"] = d.index.normalize().map(DIST)
d["RANGO_ATR"] = (d.High - d.Low) / d.ATR
d["EXT"] = (d.Close - d.EMA50) / d.ATR            # cuánto se ha alejado del promedio de 50 velas, en ATR
d["SUBIDA24"] = (d.Close - d.Close.shift(24)) / d.ATR   # subida de las últimas 24 velas en ATR


def _nfp():
    """Primeros viernes de cada mes a las 08:30 de Nueva York, en UTC, redondeados a la hora de la vela."""
    out = []
    for m in pd.period_range("2005-01", "2026-12", freq="M"):
        dias = pd.date_range(m.start_time, m.end_time, freq="D"); v = [x for x in dias if x.weekday() == 4][0]
        out.append(pd.Timestamp(f"{v.date()} 08:30", tz="America/New_York").tz_convert("UTC").floor("h"))
    return set(out)
NFP = _nfp()


def bt(p, veto=None, cierre_hora=None, nfp=False, trail=None, be=None):
    """Igual que scalp.backtest (compras, modo libre) con dos extras: veto de la señal y cierre a una hora UTC."""
    O, H, Lo, C, A = (d[x].values for x in ["Open", "High", "Low", "Close", "ATR"])
    hora = d.HORA.values; t = d.index
    L, _ = s.senales(d, p)
    coste = s.COSTE_PIPS * s.PIP["USDJPY"]
    out = []; pos = None
    for i in range(len(d) - 1):
        if pos is not None:
            sal = None
            if Lo[i] <= pos["st"]: sal = min(O[i], pos["st"]); mot = "stop"
            elif H[i] >= pos["ob"]: sal = max(O[i], pos["ob"]); mot = "objetivo"
            elif i - pos["i0"] >= p.max_barras: sal = C[i]; mot = "tiempo"
            elif cierre_hora is not None and hora[i] == cierre_hora: sal = C[i]; mot = "cierre hora"
            elif nfp and t[i + 1] in NFP: sal = C[i]; mot = "cierre NFP"
            if sal is not None:
                noches = ((t[i] - pd.Timedelta(hours=21)).normalize() - (pos["t0"] - pd.Timedelta(hours=21)).normalize()).days
                swap = pos["px"] * s.SWAP["USDJPY"][1] * max(noches, 0) / 365
                out.append((pos["t0"], t[i], 1, pos["px"], sal, mot, i - pos["i0"], (sal - pos["px"] - coste - swap) / pos["dist"]))
                pos = None
            elif trail is not None:                      # stop que sigue al precio: máximo cierre menos trail·ATR (se aplica desde la vela siguiente)
                pos["mx"] = max(pos["mx"], C[i]); pos["st"] = max(pos["st"], pos["mx"] - trail * A[i])
            if pos is not None and be is not None and C[i] - pos["px"] >= be * pos["dist"]:   # al llegar a +be·R, el stop sube a la entrada
                pos["st"] = max(pos["st"], pos["px"])
        if pos is None and L[i] and not np.isnan(A[i]) and A[i] > 0:
            if veto is not None and veto[i]: continue
            if cierre_hora is not None and hora[i] >= cierre_hora - 1: continue
            if nfp and t[i + 1] in NFP: continue
            dist = p.k * A[i]; st, ob = C[i] - dist, C[i] + p.R * dist; px = O[i + 1]
            if px - st <= 0 or ob - px <= 0: continue
            pos = dict(px=px, st=st, ob=ob if trail is None else 1e9, dist=dist, i0=i + 1, t0=t[i + 1], mx=px)
    return pd.DataFrame(out, columns=["entrada", "salida", "dir", "px_entrada", "px_salida", "motivo", "barras", "R"])


def cartera(k=2.0, R=4.0, veto=None, cierre_hora=None, nfp=False, trail=None, be=None, mb=None):
    P = {"JM": s.P("donchian55", "sesion", k, R, mb or 48, "libre", "compra"), "JO": s.P("orb", "ninguno", k, R, mb or 24, "libre", "compra"),
         "JD": s.P("donchian20", "ninguno", k, R, mb or 24, "libre", "compra")}
    al = pd.concat([bt(p, veto, cierre_hora, nfp, trail, be).assign(est=e) for e, p in P.items()])
    return al.sort_values(["entrada", "est"], key=lambda c: c.map({"JM": 0, "JO": 1, "JD": 2}) if c.name == "est" else c)


def secuencia(t, espera_tras_stop_h=0):
    """Una sola compra a la vez; opcionalmente, esperar N horas tras un stop antes de volver a comprar."""
    lib = pd.Timestamp("1900-01-01", tz="UTC"); fl = []
    for _, r in t.iterrows():
        if r.entrada >= lib:
            fl.append(r); lib = r.salida
            if r.motivo == "stop" and espera_tras_stop_h: lib = r.salida + pd.Timedelta(hours=espera_tras_stop_h)
    return pd.DataFrame(fl)


def linea(nombre, t, anos=21.9):
    c = t.R.cumsum(); dd = (c - c.cummax()).min()
    f = lambda a, b: t[(t.entrada >= a) & (t.entrada < b)].R
    A, B, C = f("2000", "2013"), f("2013", "2019"), f("2019", "2030")
    yr = t.groupby(t.entrada.dt.year).R.sum()
    rach = max(len(x) for x in "".join("1" if r < 0 else "0" for r in t.R).split("0"))
    ok = "✔" if min(A.mean(), B.mean(), C.mean()) > 0 else " "
    print(f"{nombre:46s} ops/año {len(t)/anos:5.1f} | acierto {(t.R>0).mean():.0%} | R medio {t.R.mean():+.3f} (A {A.mean():+.2f} B {B.mean():+.2f} C {C.mean():+.2f}) {ok} | R/año {t.R.sum()/anos:5.1f} | caída {dd:6.1f} R | años+ {(yr>0).sum()}/{len(yr)} | racha {rach}")
    return t


if __name__ == "__main__":
    base = cartera()
    print("=== Referencia (v1.10: una compra a la vez, stop 2 ATR, objetivo 4R) ===")
    t0 = linea("v1.10 actual", secuencia(base))
    print("\n=== 1. Esperar tras un stop (rupturas fallidas seguidas en la misma zona) ===")
    for h in (12, 24, 48, 96): linea(f"esperar {h} h tras un stop", secuencia(base, h))
    print("\n=== 2. No comprar picos (vela de señal grande o precio muy alejado de su media) ===")
    for u in (1.2, 1.5, 2.0): linea(f"vetar si la vela de señal > {u} ATR", secuencia(cartera(veto=(d.RANGO_ATR > u).values)))
    for u in (2.0, 3.0, 4.0): linea(f"vetar si precio > {u} ATR sobre su EMA50", secuencia(cartera(veto=(d.EXT > u).values)))
    for u in (3.0, 4.0, 5.0): linea(f"vetar si subió > {u} ATR en 24 velas", secuencia(cartera(veto=(d.SUBIDA24 > u).values)))
    print("\n=== 3. Evitar la ventana de datos de EE. UU. (12:30-14:30 UTC) ===")
    for h in (12, 13): linea(f"cerrar todo a las {h}:00 UTC", secuencia(cartera(cierre_hora=h)))
    vh = d.HORA.isin([11, 12, 13]).values
    linea("no abrir entre 11 y 13:59 UTC", secuencia(cartera(veto=vh)))
    print("\n=== 4. Objetivo más cercano ===")
    for R in (1.5, 2.0, 3.0): linea(f"objetivo {R}R (stop 2 ATR)", secuencia(cartera(R=R)))
    print("\n=== 5. Solo cerca del máximo de 1 año (referencia anterior) ===")
    for u in (0.01, 0.02): linea(f"solo si está a ≤{u:.0%} del máx. de 1 año", secuencia(cartera(veto=(d.DIST252 < -u).fillna(True).values)))

    print("\n=== 6. Cerrar antes del informe de empleo de EE. UU. (primer viernes, 08:30 Nueva York) ===")
    tn = linea("cerrar y no abrir justo antes del NFP", secuencia(cartera(nfp=True)))
    # ¿Cómo rinden las operaciones que sí estaban abiertas durante el NFP?
    t = secuencia(base); h = pd.DatetimeIndex(sorted(NFP))
    abierta = np.array([((h > r.entrada) & (h <= r.salida)).any() for _, r in t.iterrows()])
    print(f"operaciones abiertas durante un NFP: {abierta.sum()} ({abierta.mean():.1%}) | R medio {t.R[abierta].mean():+.3f} frente a {t.R[~abierta].mean():+.3f} el resto | R total {t.R[abierta].sum():+.1f}")
    print(f"por periodo (R medio con NFP): A {t[abierta & (t.entrada<'2013')].R.mean():+.2f}  B {t[abierta & (t.entrada>='2013') & (t.entrada<'2019')].R.mean():+.2f}  C {t[abierta & (t.entrada>='2019')].R.mean():+.2f}")

    print("\n=== 7. Gestión de la salida: stop que sigue al precio (sin objetivo fijo) y stop a cero ===")
    for tr in (2.0, 3.0, 4.0):
        for mb in (48, 96, 240): linea(f"stop móvil {tr} ATR, máx. {mb} velas", secuencia(cartera(trail=tr, mb=mb)))
    for b in (1.0, 1.5): linea(f"stop a cero al llegar a +{b}R (objetivo 4R)", secuencia(cartera(be=b)))

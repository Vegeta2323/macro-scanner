"""Motor de backtest para comprar el oro tras caídas (CFD XAUUSD, solo compras).

Supuestos (ver README del proyecto):
- La señal se calcula con el cierre del día y se entra en la APERTURA del día siguiente
  (el usuario ejecuta manualmente tras la alerta).
- Stop y objetivo se comprueban con el máximo y el mínimo diarios. Si ambos caben en
  la misma vela, se asume que primero salta el stop (supuesto conservador).
  Si la apertura abre con hueco más allá del stop, se ejecuta en la apertura.
- Costes: spread de 0,30 $/oz por operación completa y swap de compra de −6 % anual
  sobre el nominal, por noche natural.
- Tamaño: el riesgo hasta el stop es el 1 % del capital (en la escalera, 0,5 % por tramo).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import numpy as np
import pandas as pd

SPREAD = 0.30          # $/oz, operación completa
SWAP_ANUAL = 0.06      # coste anual de mantener la compra
RIESGO = 0.01          # fracción del capital por operación
APALANC_MAX = 10.0     # tope de nominal/capital (margen de CFD)


def cargar(path="data/GC_F.csv", macro="data/macro_fred.csv", desde="2005-01-01", cot_path="data/cot_oro.csv"):
    d = pd.read_csv(path, index_col=0, parse_dates=True)[["Open", "High", "Low", "Close"]].dropna()
    d = d[d.index >= desde]
    # Limpia velas imposibles (algunos días de Yahoo traen Open/High/Low a 0 o fuera de rango)
    d["Open"] = d.Open.where((d.Open > 0) & (d.Open.between(d.Close * 0.85, d.Close * 1.15)), d.Close.shift())
    d["High"] = d[["High", "Open", "Close"]].max(axis=1)
    d["Low"] = d.Low.where(d.Low > d.Close * 0.85, d[["Open", "Close"]].min(axis=1))
    d["Low"] = d[["Low", "Open", "Close"]].min(axis=1)
    tr = pd.concat([d.High - d.Low, (d.High - d.Close.shift()).abs(), (d.Low - d.Close.shift()).abs()], axis=1).max(axis=1)
    d["ATR"] = tr.rolling(14).mean()
    d["SMA200"] = d.Close.rolling(200).mean()
    d["SMA5"] = d.Close.rolling(5).mean()
    d["MAX252"] = d.Close.rolling(252, min_periods=120).max()
    d["DD"] = d.Close / d.MAX252 - 1
    for lb in (20, 60):                                                # caídas desde máximos más cortos
        d[f"MAX{lb}"] = d.Close.rolling(lb).max()
        d[f"DD{lb}"] = d.Close / d[f"MAX{lb}"] - 1
    d["MAX252_"] = d.MAX252; d["DD252"] = d.DD
    delta = d.Close.diff()
    up, dn = delta.clip(lower=0), -delta.clip(upper=0)
    rs = up.ewm(alpha=1 / 2, adjust=False).mean() / dn.ewm(alpha=1 / 2, adjust=False).mean()
    d["RSI2"] = 100 - 100 / (1 + rs)
    d["Z20"] = (d.Close - d.Close.rolling(20).mean()) / d.Close.rolling(20).std()
    m = pd.read_csv(macro, index_col=0, parse_dates=True).reindex(d.index).ffill()
    # Macro con un día de retraso (FRED publica con desfase): sin mirar el futuro
    d["RY_CH20"] = (m.DFII10 - m.DFII10.shift(20)).shift(1)
    d["USD_CH20"] = (m.DTWEXBGS / m.DTWEXBGS.shift(20) - 1).shift(1)
    # Filtros
    d["F_TEND"] = d.SMA200 > d.SMA200.shift(20)                       # media de 200 creciente
    d["F_MACRO"] = (d.RY_CH20 <= 0) & (d.USD_CH20 <= 0)               # rend. real y dólar no suben
    d["F_SOBRE200"] = d.Close > d.SMA200                              # precio sobre la media de 200
    d["F_RY"] = d.RY_CH20 <= 0                                        # solo rendimiento real
    # COT (CFTC, Disaggregated, oro COMEX 088691): posición neta de Managed Money / interés abierto.
    # El informe es del martes y se publica el viernes: se usa desde el lunes siguiente (+6 días).
    try:
        cot = pd.read_csv(cot_path, index_col=0, parse_dates=True)
        net = (cot.m_money_positions_long_all - cot.m_money_positions_short_all) / cot.open_interest_all
        pct = net.rolling(156, min_periods=52).rank(pct=True)          # percentil de 3 años
        disp = pd.DataFrame({"COT_NET": net, "COT_PCT": pct})
        disp.index = disp.index + pd.Timedelta(days=6)
        disp = disp.reindex(d.index.union(disp.index)).ffill().reindex(d.index)
        d["COT_NET"], d["COT_PCT"] = disp.COT_NET, disp.COT_PCT
        d["F_COTBAJO"] = d.COT_PCT <= 0.25                             # especuladores poco cargados (contrario alcista)
        d["F_COTNOALTO"] = d.COT_PCT < 0.75                            # evita posicionamiento saturado
    except FileNotFoundError:
        pass
    return d


@dataclass
class Params:
    nombre: str
    entrada: str = "umbral"        # umbral | escalera | rsi2 | z | cot (umbral = percentil)
    umbral: float = 0.10           # caída desde el máximo de 252 días
    umbral2: float = 0.10          # segundo tramo de la escalera (el primero usa `umbral`)
    lookback: int = 252            # máximo de referencia para la caída: 20 | 60 | 252 sesiones
    filtro: str = "ninguno"        # ninguno | tend | macro | ry | cotbajo | cotnoalto, combinables con "+"
    stop_atr: float = 3.0
    objetivo: str = "50"           # 50 | 100 | sma5 | ninguno | R3, R4… (k veces el riesgo hasta el stop)
    max_dias: int = 30             # salida por tiempo (sesiones)


def senales(d: pd.DataFrame, p: Params) -> pd.Series:
    """Serie booleana: True el día cuyo CIERRE genera la alerta de compra."""
    if p.entrada in ("umbral", "escalera"):
        dd = d[f"DD{p.lookback}"]
        s = (dd <= -p.umbral) & (dd.shift() > -p.umbral)              # cruce del umbral
    elif p.entrada == "rsi2":
        s = d.RSI2 < 10
    elif p.entrada == "z":
        s = (d.Z20 <= -2) & (d.Z20.shift() > -2)
    elif p.entrada == "cot":                                           # capitulación de especuladores
        s = (d.COT_PCT <= p.umbral) & (d.COT_PCT.shift() > p.umbral)
    else:
        raise ValueError(p.entrada)
    if p.filtro != "ninguno":
        for c in ["F_" + f.upper() for f in p.filtro.split("+")]:
            s &= d[c].fillna(False)
    return s.fillna(False)


def backtest(d: pd.DataFrame, p: Params, capital0=100_000.0, desde="2006-01-01", hasta=None):
    d = d[(d.index >= desde) & ((d.index <= hasta) if hasta else True)]
    sig = senales(d, p)
    if p.entrada == "escalera":
        dd = d[f"DD{p.lookback}"]
        sig2 = (dd <= -p.umbral2) & (dd.shift() > -p.umbral2)
    idx = d.index
    O, H, L, C, A, MX = (d[c].values for c in ["Open", "High", "Low", "Close", "ATR", f"MAX{p.lookback}"])
    sma5 = d.SMA5.values
    cap = capital0
    eq = np.full(len(d), np.nan)
    trades = []
    pos = None   # dict con tramos
    pend = None  # orden pendiente para la apertura siguiente
    for i in range(len(d)):
        # 1) ejecutar entrada pendiente en la apertura
        if pend is not None:
            px = O[i]
            stop = pend["stop"]
            if px > stop:
                # El lote se calcula con el precio de la ALERTA (cierre de la señal), como haría el usuario
                oz = min(cap * pend["riesgo"] / (pend["ref"] - stop), cap * APALANC_MAX / px)
                tramo = dict(fecha=idx[i], px=px, oz=oz, riesgo_usd=oz * (pend["ref"] - stop))
                if pos is None:
                    pos = dict(tramos=[tramo], stop=stop, obj=pend["obj"], entrada_i=i, ref_max=pend["ref_max"])
                else:
                    pos["tramos"].append(tramo)
            pend = None
        # 2) gestionar posición abierta
        if pos is not None:
            stop, obj = pos["stop"], pos["obj"]
            salida, motivo = None, None
            if O[i] <= stop:
                salida, motivo = O[i], "stop (hueco)"
            elif L[i] <= stop:
                salida, motivo = stop, "stop"
            elif obj is not None and O[i] >= obj:
                salida, motivo = O[i], "objetivo"
            elif obj is not None and H[i] >= obj:
                salida, motivo = obj, "objetivo"
            elif p.objetivo == "sma5" and C[i] > sma5[i]:
                salida, motivo = C[i], "cierre>SMA5"
            elif i - pos["entrada_i"] >= p.max_dias:
                salida, motivo = C[i], "tiempo"
            if salida is not None:
                pnl = 0.0
                oz_tot = sum(t["oz"] for t in pos["tramos"])
                for t in pos["tramos"]:
                    noches = (idx[i] - t["fecha"]).days
                    pnl += t["oz"] * (salida - t["px"] - SPREAD) - t["oz"] * t["px"] * SWAP_ANUAL * noches / 365
                px_medio = sum(t["oz"] * t["px"] for t in pos["tramos"]) / oz_tot
                riesgo_usd = sum(t["riesgo_usd"] for t in pos["tramos"])   # riesgo planificado en la alerta
                trades.append(dict(entrada=pos["tramos"][0]["fecha"], salida=idx[i], tramos=len(pos["tramos"]),
                                   px_entrada=px_medio, px_salida=salida, motivo=motivo,
                                   sesiones=i - pos["entrada_i"], pnl=pnl, ret_cap=pnl / cap,
                                   R=pnl / riesgo_usd if riesgo_usd > 0 else np.nan))
                cap += pnl
                pos = None
        # 3) generar señales al cierre
        if np.isnan(A[i]):
            eq[i] = cap
            continue
        if p.entrada == "escalera":
            if pos is None and sig.iloc[i]:
                stop = MX[i] * (1 - p.umbral2) - p.stop_atr * A[i]   # stop bajo el nivel del 2º tramo
                pend = dict(stop=stop, riesgo=RIESGO / 2, obj=_obj(p, C[i], MX[i], stop), ref_max=MX[i], ref=C[i])
            elif pos is not None and len(pos["tramos"]) == 1 and sig2.iloc[i] and C[i] > pos["stop"]:
                pend = dict(stop=pos["stop"], riesgo=RIESGO / 2, obj=None, ref_max=pos["ref_max"], ref=C[i])
        elif pos is None and sig.iloc[i]:
            stop = C[i] - p.stop_atr * A[i]
            pend = dict(stop=stop, riesgo=RIESGO, obj=_obj(p, C[i], MX[i], stop), ref_max=MX[i], ref=C[i])
        # valoración a cierre
        if pos is not None:
            eq[i] = cap + sum(t["oz"] * (C[i] - t["px"]) for t in pos["tramos"])
        else:
            eq[i] = cap
    eqs = pd.Series(eq, index=idx).ffill()
    return pd.DataFrame(trades), eqs


def _obj(p, c, mx, stop=None):
    if p.objetivo.startswith("R"):                                     # relación riesgo:beneficio 1:k
        return c + float(p.objetivo[1:]) * (c - stop)
    if p.objetivo in ("50", "100"):
        return c + (mx - c) * int(p.objetivo) / 100
    return None


def metricas(trades: pd.DataFrame, eq: pd.Series) -> dict:
    anos = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = (eq.iloc[-1] / eq.iloc[0]) ** (1 / anos) - 1 if anos > 0 else np.nan
    dd = (eq / eq.cummax() - 1).min()
    n = len(trades)
    if n == 0:
        return dict(ops=0, ops_ano=0, cagr=cagr, max_dd=dd, acierto=np.nan, pf=np.nan, R_medio=np.nan,
                    sesiones_med=np.nan, exposicion=0.0, mar=np.nan)
    g, l = trades.pnl[trades.pnl > 0].sum(), -trades.pnl[trades.pnl < 0].sum()
    expo = trades.sesiones.sum() / len(eq)
    return dict(ops=n, ops_ano=n / anos, cagr=cagr, max_dd=dd, acierto=(trades.pnl > 0).mean(),
                pf=g / l if l > 0 else np.inf, R_medio=trades.R.mean(), sesiones_med=trades.sesiones.median(),
                exposicion=expo, mar=cagr / abs(dd) if dd < 0 else np.nan)

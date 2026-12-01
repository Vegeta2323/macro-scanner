"""Motor intradía (scalping / intradía corto) para EURUSD y USDJPY, compras y ventas en corto.

Supuestos:
- Señal al cierre de la vela; entrada a la apertura de la siguiente.
- Stop = k·ATR(14) de la temporalidad; objetivo = R·stop (R >= 3, lo que pide el usuario).
- Si stop y objetivo caben en la misma vela, se asume que salta primero el stop (conservador).
- Coste por operación completa (spread + comisión ECN): 0,7 pips (stress test: 1,5 pips).
- Swap por noche (rollover 21:00 UTC) con los valores reales de LiteFinance (30-11-2026).
- Modo "dia": cierra todo a las 20:00 UTC (sin swap). Modo "libre": solo stop/objetivo/tiempo.
- Resultado en R (múltiplos del riesgo planificado), independiente del tamaño de la cuenta.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd

PIP = {"EURUSD": 0.0001, "USDJPY": 0.01}
SWAP = {"EURUSD": {1: 0.0363, -1: -0.0009}, "USDJPY": {1: -0.0078, -1: 0.0696}}   # coste anual (+ = pagas)
COSTE_PIPS = 0.7


def cargar(par: str, tf: str, fuente: str = "yahoo") -> pd.DataFrame:
    ruta = f"data/fx_intra/{par}_{tf}.csv" if fuente == "yahoo" else f"data/fx_intra/{fuente}_{par}_{tf}.csv"
    d = pd.read_csv(ruta, index_col=0)
    d.index = pd.to_datetime(d.index, utc=True)
    d = d[~d.index.duplicated()].sort_index()
    d = d[(d.High >= d.Low) & (d.Close > 0)]
    d.attrs["par"] = par
    c = d.Close
    tr = pd.concat([d.High - d.Low, (d.High - c.shift()).abs(), (d.Low - c.shift()).abs()], axis=1).max(axis=1)
    d["ATR"] = tr.rolling(14).mean()
    d["EMA20"] = c.ewm(span=20, adjust=False).mean()
    d["EMA50"] = c.ewm(span=50, adjust=False).mean()
    d["EMA200"] = c.ewm(span=200, adjust=False).mean()
    delta = c.diff()
    up, dn = delta.clip(lower=0), -delta.clip(upper=0)
    d["RSI2"] = 100 - 100 / (1 + up.ewm(alpha=0.5, adjust=False).mean() / dn.ewm(alpha=0.5, adjust=False).mean())
    m, s = c.rolling(20).mean(), c.rolling(20).std()
    d["BBU"], d["BBL"] = m + 2 * s, m - 2 * s
    for n in (20, 55):
        d[f"HH{n}"] = d.High.rolling(n).max().shift(1)
        d[f"LL{n}"] = d.Low.rolling(n).min().shift(1)
    d["HORA"] = d.index.hour
    d["FECHA"] = d.index.normalize()
    # Rango de apertura de Londres (07:00-08:00 UTC) de cada día
    rng = d[d.HORA == 7].groupby("FECHA").agg(ORH=("High", "max"), ORL=("Low", "min"))
    d = d.join(rng, on="FECHA")
    d["TEND_UP"] = (c > d.EMA200) & (d.EMA200 > d.EMA200.shift(20))
    d["TEND_DN"] = (c < d.EMA200) & (d.EMA200 < d.EMA200.shift(20))
    d["SESION"] = d.HORA.between(7, 16)
    d.attrs["par"] = par
    return d


@dataclass
class P:
    familia: str           # donchian20 | donchian55 | rsi2 | orb | boll | pullback
    filtro: str = "ninguno"   # ninguno | tend | sesion | tend+sesion
    k: float = 1.5         # stop en ATR
    R: float = 3.0         # objetivo en múltiplos del riesgo
    max_barras: int = 24
    modo: str = "dia"      # dia | libre
    lados: str = "ambos"   # ambos | compra | venta


def senales(d: pd.DataFrame, p: P):
    c, o = d.Close, d.Open
    f = p.familia
    if f.startswith("donchian"):
        n = int(f[8:]); L = c > d[f"HH{n}"]; S = c < d[f"LL{n}"]
    elif f == "rsi2":
        L = d.RSI2 < 5; S = d.RSI2 > 95
    elif f == "orb":
        ok = d.HORA.between(8, 11)
        L = ok & (c > d.ORH) & (c.shift() <= d.ORH); S = ok & (c < d.ORL) & (c.shift() >= d.ORL)
    elif f == "boll":
        L = (c.shift() < d.BBL.shift()) & (c > d.BBL); S = (c.shift() > d.BBU.shift()) & (c < d.BBU)
    elif f == "pullback":
        L = (d.EMA50 > d.EMA200) & (d.Low <= d.EMA20) & (c > d.EMA20) & (c > o)
        S = (d.EMA50 < d.EMA200) & (d.High >= d.EMA20) & (c < d.EMA20) & (c < o)
    else:
        raise ValueError(f)
    if "tend" in p.filtro:
        L &= d.TEND_UP; S &= d.TEND_DN
    if "sesion" in p.filtro:
        L &= d.SESION; S &= d.SESION
    if p.lados == "compra": S = S & False
    if p.lados == "venta": L = L & False
    return L.fillna(False).values, S.fillna(False).values


def backtest(d: pd.DataFrame, p: P, coste_pips: float = COSTE_PIPS, desde=None, hasta=None):
    par = d.attrs["par"]
    if desde is not None or hasta is not None:
        d = d[(d.index >= pd.Timestamp(desde or d.index[0], tz="UTC") if desde else d.index >= d.index[0]) &
              (d.index <= pd.Timestamp(hasta, tz="UTC") if hasta else d.index <= d.index[-1])]
    coste = coste_pips * PIP[par]
    L, S = senales(d, p)
    O, H, Lo, C, A = (d[x].values for x in ["Open", "High", "Low", "Close", "ATR"])
    hora = d.HORA.values
    t = d.index
    trades = []
    pos = None
    n = len(d)
    for i in range(n - 1):
        if pos is not None:
            k = pos["dir"]; sal = None
            if (Lo[i] if k == 1 else H[i]) * k <= pos["st"] * k:
                sal = min(O[i], pos["st"]) if k == 1 else max(O[i], pos["st"]); mot = "stop"
            elif (H[i] if k == 1 else Lo[i]) * k >= pos["ob"] * k:
                sal = max(O[i], pos["ob"]) if k == 1 else min(O[i], pos["ob"]); mot = "objetivo"
            elif i - pos["i0"] >= p.max_barras:
                sal = C[i]; mot = "tiempo"
            elif p.modo == "dia" and hora[i] >= 20:
                sal = C[i]; mot = "cierre dia"
            if sal is not None:
                noches = ((t[i] - pd.Timedelta(hours=21)).normalize() - (pos["t0"] - pd.Timedelta(hours=21)).normalize()).days
                swap = pos["px"] * SWAP[par][k] * max(noches, 0) / 365
                pnl = k * (sal - pos["px"]) - coste - swap
                trades.append((pos["t0"], t[i], k, pos["px"], sal, mot, i - pos["i0"], pnl / pos["dist"]))
                pos = None
        if pos is None and (L[i] or S[i]) and not np.isnan(A[i]) and A[i] > 0:
            if p.modo == "dia" and hora[i] >= 19:
                continue
            k = 1 if L[i] else -1
            dist = p.k * A[i]
            st, ob = C[i] - k * dist, C[i] + k * p.R * dist
            px = O[i + 1]
            if (px - st) * k <= 0 or (ob - px) * k <= 0:
                continue
            pos = dict(dir=k, px=px, st=st, ob=ob, dist=dist, i0=i + 1, t0=t[i + 1])
    return pd.DataFrame(trades, columns=["entrada", "salida", "dir", "px_entrada", "px_salida", "motivo", "barras", "R"])


def metricas(tr: pd.DataFrame, anos: float) -> dict:
    if len(tr) == 0:
        return dict(ops=0, ops_ano=0, acierto=np.nan, R_medio=np.nan, R_ano=0.0, pf=np.nan, dd_R=0.0, racha=0, pct_obj=np.nan)
    r = tr.R.values
    cum = np.cumsum(r)
    g, l = r[r > 0].sum(), -r[r < 0].sum()
    neg = (r < 0).astype(int)
    racha = max((len(s) for s in "".join(map(str, neg)).split("0")), default=0)
    return dict(ops=len(r), ops_ano=len(r) / anos, acierto=(r > 0).mean(), R_medio=r.mean(), R_ano=r.sum() / anos,
                pf=g / l if l > 0 else np.inf, dd_R=(cum - np.maximum.accumulate(np.maximum(cum, 0))).min(),
                racha=racha, pct_obj=(tr.motivo == "objetivo").mean())

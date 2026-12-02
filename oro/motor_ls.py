"""Motor de backtest en ambas direcciones (compras y ventas en corto) para CFD XAUUSD.

Mismos supuestos que motor.py:
- Señal al cierre, entrada en la apertura siguiente.
- El lote se calcula con el precio de la alerta.
- Si el stop y el objetivo caben en la misma vela, se asume que primero salta el stop.
Costes: spread de 0,30 $/oz; swap de −6 % anual en compras y de −2 % anual en ventas
(supuesto genérico: en los CFD de oro, el swap corto suele ser menor o incluso positivo; depende del bróker).
Salidas: stop fijo en ATR, objetivo en R, salida por tiempo, stop dinámico ("trail": k·ATR desde el
mejor cierre) o reversión a la media de 5 ("sma5").
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd
from motor import cargar as _cargar

SPREAD = 0.30
SWAP = {1: 0.06, -1: 0.02}
APALANC_MAX = 10.0


# Costes por activo: spread en unidades de precio y swap anual (compra, venta). Supuestos genéricos hasta tener los del bróker.
COSTES = {"GC_F": (0.30, {1: 0.09, -1: -0.0035}),   # swap real LiteFinance (30-11-2026): largo -89,1 pt/lote/noche (~9 % anual), corto +3,45 pt (~+0,35 %)
          "EURUSD": (0.00012, {1: 0.0363, -1: -0.0009}),   # swap real LiteFinance (30-11-2026): largo -10,84 pt (~3,6 % anual), corto +0,254 pt
          "USDJPY": (0.015, {1: -0.0078, -1: 0.0696})}        # swap real LiteFinance (30-11-2026): largo +3,424 pt (+0,78 % anual a favor), corto -30,428 pt (-7,0 % anual)


def cargar(activo="GC_F"):
    d = _cargar(path=f"data/{activo}.csv")
    d.attrs["activo"] = activo
    d["MIN252"] = d.Close.rolling(252, min_periods=120).min()
    for n in (20, 55):
        d[f"HH{n}"] = d.Close.rolling(n).max().shift(1)
        d[f"LL{n}"] = d.Close.rolling(n).min().shift(1)
    for n in (20, 60):
        d[f"UP{n}"] = d.Close / d.Close.rolling(n).min() - 1           # rebote desde el mínimo de n sesiones
    d["F_TENDBAJA"] = d.SMA200 < d.SMA200.shift(20)                   # media de 200 cayendo
    d["F_BAJO200"] = d.Close < d.SMA200
    d["F_RYSUBE"] = d.RY_CH20 > 0                                     # rendimiento real subiendo
    d["F_USDSUBE"] = d.USD_CH20 > 0
    d["F_USDBAJA"] = d.USD_CH20 <= 0
    d["F_MACROMALO"] = d.F_RYSUBE & d.F_USDSUBE
    d["F_NINGUNO"] = True
    return d


@dataclass
class P:
    nombre: str
    senal: str                     # nombre de la señal (ver SENALES)
    dir: int = 1                   # 1 compra, −1 venta en corto
    filtro: str = "ninguno"        # columnas F_*, combinables con "+"
    stop_atr: float = 2.0
    salida: str = "R3"             # R2..R5 | trail | sma5 | tiempo
    max_dias: int = 30


def senal(d, p: P) -> pd.Series:
    s = p.senal
    if s.startswith("rsi2<"):   x = d.RSI2 < float(s[5:])
    elif s.startswith("rsi2>"): x = d.RSI2 > float(s[5:])
    elif s.startswith("rebote"):                                      # p. ej. "rebote5_60": +5 % desde el mínimo de 60
        u, n = s[6:].split("_"); u = float(u) / 100
        up = d[f"UP{n}"]; x = (up >= u) & (up.shift() < u)
    elif s.startswith("caida"):                                       # "caida5_252"
        u, n = s[5:].split("_"); u = float(u) / 100
        dd = d[f"DD{n}"]; x = (dd <= -u) & (dd.shift() > -u)
    elif s.startswith("ruptura_alza"):  n = s.split("_")[-1]; x = d.Close > d[f"HH{n}"]
    elif s.startswith("ruptura_baja"):  n = s.split("_")[-1]; x = d.Close < d[f"LL{n}"]
    else: raise ValueError(s)
    for f in p.filtro.split("+"):
        x &= d["F_" + f.upper()].fillna(False).astype(bool)
    return x.fillna(False)


def backtest(d, p: P, riesgo=0.02, capital0=100_000.0, desde="2006-01-01", hasta=None):
    spread, swap = COSTES.get(d.attrs.get("activo", "GC_F"), (SPREAD, SWAP))
    d = d[(d.index >= desde) & ((d.index <= hasta) if hasta else True)]
    sig = senal(d, p).values
    O, H, L, C, A, S5 = (d[c].values for c in ["Open", "High", "Low", "Close", "ATR", "SMA5"])
    idx = d.index; k = p.dir
    cap = capital0; eq = np.empty(len(d)); trades = []; pos = None; pend = None
    for i in range(len(d)):
        if pend is not None:
            px = O[i]
            if (px - pend["stop"]) * k > 0:
                oz = min(cap * riesgo / abs(pend["ref"] - pend["stop"]), cap * APALANC_MAX / px)
                pos = dict(px=px, oz=oz, stop=pend["stop"], obj=pend["obj"], i0=i, t0=idx[i],
                           riesgo=oz * abs(pend["ref"] - pend["stop"]), mejor=px)
            pend = None
        if pos is not None:
            st, ob = pos["stop"], pos["obj"]; sal = None
            if (O[i] - st) * k <= 0: sal, mot = O[i], "stop (hueco)"
            elif (L[i] if k == 1 else H[i]) * k <= st * k: sal, mot = st, "stop"
            elif ob is not None and (O[i] - ob) * k >= 0: sal, mot = O[i], "objetivo"
            elif ob is not None and ((H[i] if k == 1 else L[i]) - ob) * k >= 0: sal, mot = ob, "objetivo"
            elif p.salida == "sma5" and (C[i] - S5[i]) * k > 0: sal, mot = C[i], "media 5"
            elif i - pos["i0"] >= p.max_dias: sal, mot = C[i], "tiempo"
            if sal is not None:
                noches = (idx[i] - pos["t0"]).days
                pnl = pos["oz"] * (k * (sal - pos["px"]) - spread) - pos["oz"] * pos["px"] * swap[k] * noches / 365
                trades.append(dict(dir=k, entrada=pos["t0"], salida=idx[i], px_entrada=pos["px"], px_salida=sal, motivo=mot,
                                   sesiones=i - pos["i0"], pnl=pnl, R=pnl / pos["riesgo"]))
                cap += pnl; pos = None
            elif p.salida == "trail":                                   # stop dinámico desde el mejor cierre
                pos["mejor"] = max(pos["mejor"] * k, C[i] * k) * k
                pos["stop"] = max(pos["stop"] * k, (pos["mejor"] - k * p.stop_atr * A[i]) * k) * k
        if pos is None and pend is None and sig[i] and not np.isnan(A[i]):
            st = C[i] - k * p.stop_atr * A[i]
            ob = C[i] + k * float(p.salida[1:]) * p.stop_atr * A[i] if p.salida.startswith("R") else None
            pend = dict(stop=st, obj=ob, ref=C[i])
        eq[i] = cap + (pos["oz"] * k * (C[i] - pos["px"]) if pos is not None else 0.0)
    return pd.DataFrame(trades), pd.Series(eq, index=idx)


def metricas(t, e):
    anos = (e.index[-1] - e.index[0]).days / 365.25
    dd = (e / e.cummax() - 1).min()
    if len(t) == 0:
        return dict(ops=0, R_medio=np.nan, R_ano=0.0, acierto=np.nan, pf=np.nan, cagr=0.0, max_dd=dd)
    g, l = t.pnl[t.pnl > 0].sum(), -t.pnl[t.pnl < 0].sum()
    return dict(ops=len(t), R_medio=t.R.mean(), R_ano=t.R.sum() / anos, acierto=(t.pnl > 0).mean(),
                pf=g / l if l > 0 else np.inf, cagr=(e.iloc[-1] / e.iloc[0]) ** (1 / anos) - 1, max_dd=dd)


def combinar(curvas, capital0=100_000.0):
    """Cuenta única: cada día suma los rendimientos de cada estrategia (cada una arriesga su % sobre el capital TOTAL)."""
    df = pd.concat([c.rename(i) for i, c in enumerate(curvas)], axis=1).sort_index().ffill()
    ret = df.pct_change().fillna(0).sum(axis=1)
    return capital0 * (1 + ret).cumprod()

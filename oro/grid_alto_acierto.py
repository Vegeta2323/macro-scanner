"""Estrategias diarias de alto acierto en 10 pares de divisas y el oro (2004/2005-2026), compras y ventas.
Periodos: A hasta 2012, B 2013-2018, C 2019-2026. Robusta = gana en A, B y C."""
import itertools
from multiprocessing import Pool
import numpy as np, pandas as pd
import motor_ls as m

PARES = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD", "EURJPY", "GBPJPY", "EURGBP", "GC_F"]
# Costes (spread + comisión, en precio) y swap anual supuesto (+ = pagas). EURUSD/USDJPY/oro: reales de LiteFinance.
for p in ["GBPUSD", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD"]:
    m.COSTES[p] = (0.00015, {1: 0.01, -1: 0.01})
for p in ["EURJPY", "GBPJPY"]:
    m.COSTES[p] = (0.020, {1: 0.01, -1: 0.01})
m.COSTES["EURGBP"] = (0.00015, {1: 0.01, -1: 0.01})
DATA = {p: m.cargar(p) for p in PARES}
LARGO = [("rsi2<5", "compra"), ("rsi2<10", "compra"), ("caida2_20", "compra")]
CORTO = [("rsi2>95", "venta"), ("rsi2>90", "venta"), ("rebote2_20", "venta")]
FIL = {"compra": ["ninguno", "tend", "sobre200"], "venta": ["ninguno", "tendbaja", "bajo200"]}
SAL = [("sma5", 5), ("sma5", 10), ("R1", 10), ("R1", 20), ("R1.5", 20), ("R2", 20)]


def correr(args):
    par, sen, lado, fil, k, sal, dd = args
    p = m.P(sen, sen, 1 if lado == "compra" else -1, fil, k, sal, dd)
    t, e = m.backtest(DATA[par], p, riesgo=0.01, desde="2004-01-01")
    o = dict(par=par, senal=sen, lado=lado, filtro=fil, k=k, salida=sal, max_dias=dd)
    if len(t) == 0: return o
    anos = (DATA[par].index[-1] - DATA[par].index[0]).days / 365.25
    for nom, a, b in [("A", "2000", "2013"), ("B", "2013", "2019"), ("C", "2019", "2030")]:
        x = t[(t.entrada >= a) & (t.entrada < b)]
        o[f"ops_{nom}"] = len(x); o[f"R_{nom}"] = x.R.mean() if len(x) else np.nan; o[f"acierto_{nom}"] = (x.R > 0).mean() if len(x) else np.nan
    g, l = t.R[t.R > 0].sum(), -t.R[t.R < 0].sum(); c = t.R.cumsum()
    yr = t.groupby(t.entrada.dt.year).R.sum()
    o.update(ops=len(t), ops_ano=len(t) / anos, acierto=(t.R > 0).mean(), R_medio=t.R.mean(), R_ano=t.R.sum() / anos, pf=g / l if l else np.inf,
             dd_R=(c - c.cummax()).min(), anos_pos=(yr > 0).mean(), gan_media=t.R[t.R > 0].mean(), per_media=t.R[t.R <= 0].mean())
    return o


if __name__ == "__main__":
    tareas = [(par, sen, lado, fil, k, sal, dd) for par in PARES for (sen, lado) in LARGO + CORTO for fil in FIL[lado]
              for k in [1.5, 2.0, 3.0] for sal, dd in SAL]
    with Pool() as pool:
        r = pd.DataFrame(pool.map(correr, tareas, chunksize=20))
    r.to_csv("resultados/grid_alto_acierto.csv", index=False)
    print(len(r), "variantes")

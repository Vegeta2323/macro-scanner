"""Rejilla intradía con 22 años de velas de 1 hora de MT4/MetaQuotes (EURUSD y USDJPY).
Periodos: A = 2005-2012, B = 2013-2018, C = 2019-2026 (C es el más reciente). Una variante solo es 'robusta' si gana en A, B y C."""
import itertools, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
import scalp as s

TF, FUENTE = "1h", "mt4"
DATA = {p: s.cargar(p, TF, FUENTE) for p in ["EURUSD", "USDJPY"]}
CORTES = [pd.Timestamp("2013-01-01", tz="UTC"), pd.Timestamp("2019-01-01", tz="UTC")]
ANOS = {"A": 8.0, "B": 6.0, "C": 7.9}
FAM = ["donchian20", "donchian55", "rsi2", "orb", "boll", "pullback"]
FIL = ["ninguno", "tend", "sesion", "tend+sesion"]


def correr(args):
    par, p = args
    d = DATA[par]
    tr = s.backtest(d, p)
    o = dict(par=par, familia=p.familia, filtro=p.filtro, k=p.k, R=p.R, max_barras=p.max_barras, modo=p.modo, lados=p.lados)
    partes = {"A": tr[tr.entrada < CORTES[0]], "B": tr[(tr.entrada >= CORTES[0]) & (tr.entrada < CORTES[1])], "C": tr[tr.entrada >= CORTES[1]]}
    for k, t in partes.items():
        m = s.metricas(t, ANOS[k])
        o.update({f"ops_{k}": m["ops"], f"R_{k}": m["R_medio"], f"Rano_{k}": m["R_ano"], f"acierto_{k}": m["acierto"]})
    m = s.metricas(tr, sum(ANOS.values()))
    o.update({f"{k}_tot": m[k] for k in ["ops", "ops_ano", "acierto", "R_medio", "R_ano", "pf", "dd_R", "racha", "pct_obj"]})
    return o


if __name__ == "__main__":
    tareas = [(par, s.P(f, fi, k, R, mb, mo, la)) for par in DATA for f, fi, k, R, mb, mo, la in itertools.product(
        FAM, FIL, [1.0, 1.5, 2.0], [3.0, 4.0, 5.0], [12, 24, 48], ["dia", "libre"], ["ambos", "compra", "venta"])]
    with Pool() as pool:
        r = pd.DataFrame(pool.map(correr, tareas, chunksize=20))
    r.to_csv(f"resultados/grid_scalp_{FUENTE}_{TF}.csv", index=False)
    print(len(r), "variantes")

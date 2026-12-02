"""Rejilla intradía en velas de 1 hora (EURUSD y USDJPY), compras y ventas, objetivo >= 3R.
Dentro de muestra: feb-2024 a jul-2025. Fuera de muestra: ago-2025 a dic-2026."""
import itertools
from multiprocessing import Pool
import pandas as pd
import scalp as s

TF = "1h"
CORTE = "2025-08-01"
DATA = {p: s.cargar(p, TF) for p in ["EURUSD", "USDJPY"]}
FAM = ["donchian20", "donchian55", "rsi2", "orb", "boll", "pullback"]
FIL = ["ninguno", "tend", "sesion", "tend+sesion"]


def anos(d, a=None, b=None):
    x = d.index
    a = pd.Timestamp(a, tz="UTC") if a else x[0]
    b = pd.Timestamp(b, tz="UTC") if b else x[-1]
    return (b - a).days / 365.25


def correr(args):
    par, p = args
    d = DATA[par]
    o = dict(par=par, familia=p.familia, filtro=p.filtro, k=p.k, R=p.R, max_barras=p.max_barras, modo=p.modo, lados=p.lados)
    for tag, (a, b) in [("is", (None, CORTE)), ("oos", (CORTE, None)), ("tot", (None, None))]:
        tr = s.backtest(d, p, desde=a, hasta=b)
        o.update({f"{k}_{tag}": v for k, v in s.metricas(tr, anos(d, a, b)).items()})
    return o


if __name__ == "__main__":
    tareas = [(par, s.P(f, fi, k, R, mb, mo, la)) for par in DATA for f, fi, k, R, mb, mo, la in itertools.product(
        FAM, FIL, [1.0, 1.5, 2.0], [3.0, 4.0, 5.0], [12, 24, 48], ["dia", "libre"], ["ambos", "compra", "venta"])]
    with Pool() as pool:
        r = pd.DataFrame(pool.map(correr, tareas, chunksize=30))
    r.to_csv(f"resultados/grid_scalp_{TF}.csv", index=False)
    print(len(r), "variantes")

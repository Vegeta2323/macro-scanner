"""Búsqueda de estrategias con objetivo mínimo 1:3 (riesgo:beneficio).
Dentro de muestra 2006-2018, fuera de muestra 2019-hoy. Costes de CFD incluidos."""
import itertools
from multiprocessing import Pool
import pandas as pd
from motor import cargar, Params, backtest, metricas

D = cargar()
FILTROS = ["ninguno", "tend", "sobre200", "macro", "ry", "tend+macro", "tend+ry"]


def variantes():
    ents = [(f"caída {u*100:g}% máx {lb}", dict(entrada="umbral", umbral=u, lookback=lb))
            for u, lb in itertools.product([0.03, 0.05, 0.075, 0.10], [20, 60, 252])]
    ents += [("escalera 5%+10% máx 252", dict(entrada="escalera", umbral=0.05, umbral2=0.10)),
             ("RSI(2)<10", dict(entrada="rsi2")), ("z-score<-2", dict(entrada="z"))]
    for (nom, kw), f, s, o, m in itertools.product(ents, FILTROS, [1.5, 2.0, 3.0], ["R3", "R4", "R5"], [30, 60, 120]):
        yield Params(nom, filtro=f, stop_atr=s, objetivo=o, max_dias=m, **kw)


def correr(p):
    out = dict(estrategia=p.nombre, filtro=p.filtro, stop_atr=p.stop_atr, objetivo=p.objetivo, max_dias=p.max_dias)
    for tag, (a, b) in [("is", ("2006-01-01", "2018-12-31")), ("oos", ("2019-01-01", None)), ("total", ("2006-01-01", None))]:
        t, e = backtest(D, p, desde=a, hasta=b)
        out.update({f"{k}_{tag}": v for k, v in metricas(t, e).items()})
        out[f"Rsum_{tag}"] = t.R.sum() if len(t) else 0.0
        if tag == "total" and len(t):
            out["pct_objetivo"] = (t.motivo == "objetivo").mean()
            out["R_2011_15"] = t[(t.entrada >= "2011-09-01") & (t.entrada <= "2015-12-31")].R.sum()
            out["R_2026"] = t[t.entrada >= "2026-01-01"].R.sum()
    return out


if __name__ == "__main__":
    with Pool() as pool:
        r = pd.DataFrame(pool.map(correr, list(variantes()), chunksize=20))
    r.to_csv("resultados/grid_r3.csv", index=False)
    print(len(r), "variantes")

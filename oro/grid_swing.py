"""Rejilla de variantes swing: dentro de muestra 2006-2018, fuera de muestra 2019-hoy."""
import itertools
from multiprocessing import Pool
import pandas as pd
from motor import cargar, Params, backtest, metricas

D = cargar()
IS = ("2006-01-01", "2018-12-31")
OOS = ("2019-01-01", None)


def variantes():
    filtros = ["ninguno", "tend", "ry", "macro", "tend+macro"]
    for (u, u2), f, s, o, m in itertools.product(
            [(0.05, 0), (0.075, 0), (0.10, 0), (0.15, 0), (0.05, 0.10), (0.05, 0.15)],
            filtros, [2.0, 3.0, 4.0], ["50", "100", "ninguno"], [10, 20, 30]):
        ent = "escalera" if u2 else "umbral"
        nom = f"{ent} {int(u*1000)/10:g}%" + (f"+{int(u2*100)}%" if u2 else "")
        yield Params(nom, entrada=ent, umbral=u, umbral2=u2 or 0.10, filtro=f, stop_atr=s, objetivo=o, max_dias=m)
    for e, f, s, o, m in itertools.product(["rsi2", "z"], filtros, [2.0, 3.0, 4.0], ["sma5", "50"], [5, 10]):
        yield Params({"rsi2": "RSI(2)<10", "z": "z-score<-2"}[e], entrada=e, filtro=f, stop_atr=s, objetivo=o, max_dias=m)


def correr(p):
    out = dict(estrategia=p.nombre, entrada=p.entrada, umbral=p.umbral, filtro=p.filtro,
               stop_atr=p.stop_atr, objetivo=p.objetivo, max_dias=p.max_dias)
    for tag, (a, b) in [("is", IS), ("oos", OOS), ("total", ("2006-01-01", None))]:
        t, e = backtest(D, p, desde=a, hasta=b)
        out.update({f"{k}_{tag}": v for k, v in metricas(t, e).items()})
    return out


if __name__ == "__main__":
    ps = list(variantes())
    with Pool() as pool:
        res = pd.DataFrame(pool.map(correr, ps))
    res.to_csv("resultados/grid_swing.csv", index=False)
    print(len(res), "variantes")

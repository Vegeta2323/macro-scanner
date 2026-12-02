"""Rejilla de ventas en corto y compras por ruptura (2 % de riesgo). Dentro de muestra 2006-2018, fuera 2019-hoy."""
import itertools
from multiprocessing import Pool
import pandas as pd
import motor_ls as m

D = m.cargar()
CORTO_SEN = ["rsi2>90", "rebote3_20", "rebote5_20", "rebote5_60", "rebote8_60", "rebote10_60",
             "ruptura_baja_20", "ruptura_baja_55", "caida5_252", "caida10_252", "caida5_60"]
CORTO_FIL = ["ninguno", "tendbaja", "bajo200", "rysube", "macromalo", "tendbaja+rysube", "bajo200+rysube"]
LARGO_SEN = ["ruptura_alza_20", "ruptura_alza_55"]
LARGO_FIL = ["ninguno", "tend", "sobre200", "ry", "tend+ry"]
SALIDAS = [(s, d) for s in ["R2", "R3", "R4", "R5"] for d in [10, 30, 60]] + [("trail", 60), ("trail", 120)]


def variantes():
    for s, f, k, (sal, dias) in itertools.product(CORTO_SEN, CORTO_FIL, [1.5, 2.0, 3.0], SALIDAS):
        yield m.P(s, s, -1, f, k, sal, dias)
    for f, k in itertools.product(CORTO_FIL, [1.5, 2.0, 3.0]):
        yield m.P("rsi2>90", "rsi2>90", -1, f, k, "sma5", 5)
    for s, f, k, (sal, dias) in itertools.product(LARGO_SEN, LARGO_FIL, [1.5, 2.0, 3.0], SALIDAS):
        yield m.P(s, s, 1, f, k, sal, dias)


def correr(p):
    o = dict(senal=p.senal, dir=p.dir, filtro=p.filtro, stop_atr=p.stop_atr, salida=p.salida, max_dias=p.max_dias)
    for tag, (a, b) in [("is", ("2006-01-01", "2018-12-31")), ("oos", ("2019-01-01", None)), ("tot", ("2006-01-01", None))]:
        t, e = m.backtest(D, p, desde=a, hasta=b)
        o.update({f"{k}_{tag}": v for k, v in m.metricas(t, e).items()})
        if tag == "tot" and len(t):
            for n, (x, y) in {"R_06_11": ("2006", "2011-08-31"), "R_11_15": ("2011-09-01", "2015-12-31"),
                              "R_16_25": ("2016", "2025-12-31"), "R_2026": ("2026", "2027")}.items():
                o[n] = t[(t.entrada >= x) & (t.entrada <= y)].R.sum()
    return o


if __name__ == "__main__":
    with Pool() as pool:
        r = pd.DataFrame(pool.map(correr, list(variantes()), chunksize=25))
    r.to_csv("resultados/grid_ls.csv", index=False)
    print(len(r), "variantes")

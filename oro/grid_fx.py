"""Estrategias en EURUSD y USDJPY (compras y ventas), 2 % de riesgo. Dentro de muestra 2006-2018, fuera 2019-hoy."""
import itertools
from multiprocessing import Pool
import pandas as pd
import motor_ls as m

DATA = {a: m.cargar(a) for a in ["EURUSD", "USDJPY"]}
SEN = [("rsi2<10", 1), ("caida3_60", 1), ("caida5_252", 1), ("ruptura_alza_20", 1), ("ruptura_alza_55", 1),
       ("rsi2>90", -1), ("rebote3_20", -1), ("ruptura_baja_20", -1), ("ruptura_baja_55", -1), ("caida5_252", -1), ("caida10_252", -1)]
FIL = ["ninguno", "tend", "tendbaja", "sobre200", "bajo200", "ry", "rysube", "usdsube", "usdbaja"]
SAL = [(s, d) for s in ["R2", "R3", "R4", "R5"] for d in [10, 30, 60]] + [("trail", 60), ("trail", 120)]


def correr(args):
    a, p = args; D = DATA[a]
    o = dict(activo=a, senal=p.senal, dir=p.dir, filtro=p.filtro, stop_atr=p.stop_atr, salida=p.salida, max_dias=p.max_dias)
    for tag, (x, y) in [("is", ("2006-01-01", "2018-12-31")), ("oos", ("2019-01-01", None)), ("tot", ("2006-01-01", None))]:
        t, e = m.backtest(D, p, desde=x, hasta=y)
        o.update({f"{k}_{tag}": v for k, v in m.metricas(t, e).items()})
    return o


if __name__ == "__main__":
    tareas = [(a, m.P(s, s, d, f, k, sal, dd)) for a in DATA for (s, d), f, k, (sal, dd) in itertools.product(SEN, FIL, [1.5, 2.0, 3.0], SAL)]
    with Pool() as pool:
        r = pd.DataFrame(pool.map(correr, tareas, chunksize=40))
    r.to_csv("resultados/grid_fx.csv", index=False)
    pd.set_option("display.width", 260)
    cols = ["activo", "senal", "dir", "filtro", "stop_atr", "salida", "max_dias", "ops_tot", "acierto_tot", "R_medio_is", "R_medio_oos", "R_ano_tot", "max_dd_tot"]
    for a in DATA:
        x = r[r.activo == a]
        q = x[(x.ops_is >= 20) & (x.ops_oos >= 10) & (x.R_medio_is > 0) & (x.R_medio_oos > 0)]
        print(f"\n===== {a}: {len(q)} de {len(x)} positivas dentro y fuera de muestra")
        print(q.sort_values("R_ano_tot", ascending=False)[cols].head(12).round(2).to_string(index=False))
        x = x.assign(fam=x.senal + (" L" if True else "") + x.dir.map({1: " compra", -1: " venta"}))
        print("Mediana de R/año por señal y filtro:")
        print(x.pivot_table(index="fam", columns="filtro", values="R_ano_tot", aggfunc="median").round(2).to_string())

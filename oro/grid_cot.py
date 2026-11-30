"""¿Mejora el posicionamiento COT a las estrategias? Rejilla con filtros COT (desde 2007, primer año con percentil)."""
import itertools
from multiprocessing import Pool
import pandas as pd
from motor import cargar, Params, backtest, metricas

D = cargar()
DESDE = "2007-07-01"          # el percentil de 3 años necesita 1 año mínimo de historia COT
FILTROS = ["ninguno", "cotbajo", "cotnoalto", "tend", "tend+cotnoalto", "tend+cotbajo",
           "macro", "macro+cotbajo", "tend+macro", "tend+macro+cotnoalto"]


def variantes():
    entradas = [("umbral 5%", dict(entrada="umbral", umbral=0.05)), ("umbral 10%", dict(entrada="umbral", umbral=0.10)),
                ("umbral 15%", dict(entrada="umbral", umbral=0.15)),
                ("escalera 5%+10%", dict(entrada="escalera", umbral=0.05, umbral2=0.10))]
    for (nom, kw), f, s, m in itertools.product(entradas, FILTROS, [2.0, 3.0], [20, 30, 60]):
        yield Params(nom, filtro=f, stop_atr=s, objetivo="ninguno", max_dias=m, **kw)
    for f, s, m in itertools.product(FILTROS, [2.0, 3.0], [5, 10]):
        yield Params("RSI(2)<10", entrada="rsi2", filtro=f, stop_atr=s, objetivo="sma5", max_dias=m)
    for u, f, s, m in itertools.product([0.10, 0.20], ["ninguno", "tend", "macro"], [2.0, 3.0], [20, 30, 60]):
        yield Params(f"COT percentil<{int(u*100)}", entrada="cot", umbral=u, filtro=f, stop_atr=s, objetivo="ninguno", max_dias=m)


def correr(p):
    out = dict(estrategia=p.nombre, filtro=p.filtro, stop_atr=p.stop_atr, max_dias=p.max_dias)
    for tag, (a, b) in [("is", (DESDE, "2018-12-31")), ("oos", ("2019-01-01", None)), ("total", (DESDE, None))]:
        t, e = backtest(D, p, desde=a, hasta=b)
        out.update({f"{k}_{tag}": v for k, v in metricas(t, e).items()})
        if tag == "total":
            out["R_total"] = t.R.sum() if len(t) else 0.0
            out["R_2011_15"] = t[(t.entrada >= "2011-09-01") & (t.entrada <= "2015-12-31")].R.sum() if len(t) else 0.0
    return out


if __name__ == "__main__":
    with Pool() as pool:
        r = pd.DataFrame(pool.map(correr, list(variantes())))
    r.to_csv("resultados/grid_cot.csv", index=False)
    pd.set_option("display.width", 250)
    for met in ["R_medio_total", "R_medio_oos", "ops_total", "R_2011_15"]:
        print(f"\n== {met} (mediana de variantes de stop y plazo)")
        print(r.pivot_table(index="estrategia", columns="filtro", values=met, aggfunc="median")[FILTROS].round(2).to_string())

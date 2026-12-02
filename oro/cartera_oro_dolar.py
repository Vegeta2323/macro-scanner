"""Cartera oro (D/E/G/S) + dólar (J: USDJPY, U: EURUSD). ¿Mejora el beneficio y el riesgo?"""
import itertools, numpy as np, pandas as pd
import motor_ls as m
from cartera_ls import EST as EST_ORO
ORO = m.cargar(); FX = {a: m.cargar(a) for a in ["USDJPY", "EURUSD"]}
EST = {**{k: (ORO, p) for k, p in EST_ORO.items()},
       "J": (FX["USDJPY"], m.P("J · USDJPY compra (dólar ↑): ruptura máx. 55 + tendencia · 1:4", "ruptura_alza_55", 1, "tend", 2.0, "R4", 60)),
       "U": (FX["EURUSD"], m.P("U · EURUSD compra (dólar ↓): caída 5 % + sin filtro · 1:4", "caida5_252", 1, "ninguno", 1.5, "R4", 30))}
NIV = [0, 0.01, 0.02, 0.03, 0.04]
cache = {(k, r): m.backtest(d, p, riesgo=r) for k, (d, p) in EST.items() for r in NIV if r > 0}
idx = cache[("D", 0.02)][1].index
def curva(rs):
    act = [(k, r) for k, r in rs.items() if r > 0]
    return m.combinar([cache[a][1] for a in act]).reindex(idx).ffill()
def st(eq):
    y = (eq.index[-1] - eq.index[0]).days / 365.25; an = eq.resample("YE").last().pct_change().dropna()
    return dict(cagr=(eq.iloc[-1]/eq.iloc[0])**(1/y)-1, dd=(eq/eq.cummax()-1).min(), peor=an.min(), neg=int((an<0).sum()))
if __name__ == "__main__":
    pd.set_option("display.width", 250)
    print("Estrategias del dólar (2 % de riesgo):")
    for k in ["J", "U"]:
        t, e = cache[(k, 0.02)]; mm = m.metricas(t, e)
        print(f"  {EST[k][1].nombre}: {len(t)} op ({len(t)/20.9:.1f}/año), acierto {mm['acierto']:.0%}, R medio {mm['R_medio']:+.2f}, "
              f"R/año {mm['R_ano']:.2f}, máx caída {mm['max_dd']:.1%}, 2011-15 {t[(t.entrada>='2011-09')&(t.entrada<='2015-12-31')].R.sum():+.1f}R, 2026 {t[t.entrada>='2026'].R.sum():+.1f}R")
    men = pd.DataFrame({k: cache[(k, 0.02)][1].reindex(idx).ffill().resample("ME").last().pct_change() for k in EST}).dropna()
    print("\nCorrelación mensual:"); print(men.corr().round(2).to_string())
    base = dict(D=.02, E=.02, G=.02, S=.02, J=0, U=0)
    filas = []
    for j, u in itertools.product(NIV, NIV):
        rs = {**base, "J": j, "U": u}; eq = curva(rs)
        f = dict(J=j, U=u); f.update({f"{k}_tot": v for k, v in st(eq).items()})
        f.update({f"{k}_is": v for k, v in st(eq[eq.index <= "2018-12-31"]).items()})
        f.update({f"{k}_oos": v for k, v in st(eq[eq.index >= "2019-01-01"]).items()})
        filas.append(f)
    r = pd.DataFrame(filas); r.to_csv("resultados/cartera_oro_dolar.csv", index=False)
    print("\nOro (D, E, G, S al 2 %) + dólar (J, U):")
    print(r.sort_values("cagr_tot", ascending=False).round(3).to_string(index=False))

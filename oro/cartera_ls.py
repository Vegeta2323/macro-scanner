"""Carteras combinando compras en caída, compras por ruptura y cortos (2 % de riesgo por operación)."""
import itertools, pandas as pd, numpy as np
import motor_ls as m
D = m.cargar()
EST = {
 "D": m.P("D · RSI(2)<10 + rend. real ↓ · 1:4", "rsi2<10", 1, "ry", 1.5, "R4", 30),
 "E": m.P("E · Caída 5 % + tendencia · 1:5", "caida5_252", 1, "tend", 2.0, "R5", 120),
 "G": m.P("G · Ruptura de máximo 55 + tendencia · 1:3", "ruptura_alza_55", 1, "tend", 1.5, "R3", 60),
 "S": m.P("S · CORTO: caída 10 % + rend. real ↑ · 1:3", "caida10_252", -1, "rysube", 1.5, "R3", 60),
}
PER = {"2006-11 alcista": ("2006", "2011-08-31"), "2011-15 bajista": ("2011-09-01", "2015-12-31"),
       "2016-25 alcista": ("2016", "2025-12-31"), "2026 bajista": ("2026", "2027")}
def run(riesgo=0.02):
    return {k: m.backtest(D, p, riesgo=riesgo) for k, p in EST.items()}
if __name__ == "__main__":
    pd.set_option("display.width", 250)
    res = run()
    filas = []
    for k, (t, e) in res.items():
        mm = m.metricas(t, e); f = dict(est=EST[k].nombre, ops_ano=mm["ops"]/20.9, acierto=mm["acierto"], R_medio=mm["R_medio"],
            R_ano=mm["R_ano"], pf=mm["pf"], cagr=mm["cagr"], max_dd=mm["max_dd"], objetivo=(t.motivo=="objetivo").mean(),
            racha=(t.R<0).astype(int).groupby((t.R>=0).cumsum()).sum().max())
        for n,(a,b) in PER.items(): f[n]=t[(t.entrada>=a)&(t.entrada<=b)].R.sum()
        filas.append(f)
    print(pd.DataFrame(filas).set_index("est").round(2).T.to_string())
    # correlación mensual de resultados
    men = pd.DataFrame({k: e.resample("ME").last().pct_change() for k,(t,e) in res.items()}).fillna(0)
    print("\nCorrelación mensual:"); print(men.corr().round(2).to_string())
    print("\nCarteras (2 % de riesgo por operación en cada estrategia):")
    filas=[]
    for n in range(1,5):
        for c in itertools.combinations(EST, n):
            eq = sum(res[k][1] for k in c) - 100000*(len(c)-1)
            an = eq.resample("YE").last().pct_change().dropna(); yrs=(eq.index[-1]-eq.index[0]).days/365.25
            cagr=(eq.iloc[-1]/eq.iloc[0])**(1/yrs)-1; dd=(eq/eq.cummax()-1).min()
            def per(a,b):
                x=eq[(eq.index>=a)&(eq.index<=b)]; return x.iloc[-1]/x.iloc[0]-1
            filas.append(dict(cartera="+".join(c), cagr=cagr, max_dd=dd, cagr_dd=cagr/abs(dd), peor_ano=an.min(), mejor_ano=an.max(),
                anos_neg=int((an<0).sum()), r_2011_15=per("2011-09-01","2015-12-31"), r_2026=per("2026-01-01","2027-01-01")))
    c=pd.DataFrame(filas).sort_values("cagr",ascending=False); c.to_csv("resultados/carteras_ls.csv",index=False)
    print(c.round(3).to_string(index=False))
    best = ["D","E","G","S"]; eq = sum(res[k][1] for k in best) - 300000
    print("\nD+E+G+S por año:"); print((eq.resample("YE").last().pct_change().dropna()*100).round(1).rename(lambda x:x.year).to_frame("%").T.to_string())
    for k,(t,e) in res.items(): t.to_csv(f"resultados/operaciones_ls_{k}.csv", index=False)
    pd.DataFrame({k:e for k,(t,e) in res.items()}).to_csv("resultados/curvas_ls.csv")

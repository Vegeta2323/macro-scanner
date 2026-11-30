"""Comparación con la misma simulación: solo oro frente a oro + dólar."""
import numpy as np, pandas as pd
import motor_ls as m
from cartera_oro_dolar import EST
rng = np.random.default_rng(7)
CONF = {"Solo oro · 2 % en D, E, G, S": dict(D=.02, E=.02, G=.02, S=.02),
        "Oro + dólar · 1,5 % en las 6": dict(D=.015, E=.015, G=.015, S=.015, J=.015, U=.015),
        "Oro + dólar · 2 % en las 6": dict(D=.02, E=.02, G=.02, S=.02, J=.02, U=.02)}
filas = []
for nom, rs in CONF.items():
    eq = m.combinar([m.backtest(EST[k][0], EST[k][1], riesgo=r)[1] for k, r in rs.items()])
    eq = eq[eq.index >= "2006-01-01"]
    men = eq.resample("ME").last().pct_change().dropna().values; yrs = (eq.index[-1]-eq.index[0]).days/365.25
    an = eq.resample("YE").last().pct_change().dropna()
    cg, dd = [], []
    for _ in range(5000):
        r = np.concatenate([men[i:i+6] for i in rng.integers(0, len(men)-6, 20)])[:120]; c = np.cumprod(1+r)
        cg.append(c[-1]**0.1-1); dd.append((c/np.maximum.accumulate(c)-1).min())
    cg, dd = np.array(cg), np.array(dd)
    def per(a, b): x = eq[(eq.index >= a) & (eq.index <= b)]; return x.iloc[-1]/x.iloc[0]-1
    filas.append({"Cartera": nom, "Anual histórico": f"{(eq.iloc[-1]/eq.iloc[0])**(1/yrs)-1:.1%}", "Peor caída histórica": f"{(eq/eq.cummax()-1).min():.1%}",
                  "Años negativos": f"{(an<0).sum()} de {len(an)}", "Peor año": f"{an.min():.1%}", "2019-26 anual": f"{(per('2019','2027')+1)**(1/7.9)-1:.1%}",
                  "2011-15": f"{per('2011-09-01','2015-12-31'):.1%}", "2026": f"{per('2026','2027'):.1%}",
                  "Simul. anual (mediana)": f"{np.median(cg):.1%}", "Simul. peor caída (mediana)": f"{np.median(dd):.1%}",
                  "Simul. peor caída (peor 5 %)": f"{np.percentile(dd,5):.1%}", "Prob. caída > 25 %": f"{(dd<-0.25).mean():.0%}",
                  "Anual / peor caída": f"{((eq.iloc[-1]/eq.iloc[0])**(1/yrs)-1)/abs((eq/eq.cummax()-1).min()):.2f}"})
t = pd.DataFrame(filas).set_index("Cartera"); t.to_csv("resultados/montecarlo_oro_dolar.csv")
pd.set_option("display.width", 250); print(t.T.to_string())

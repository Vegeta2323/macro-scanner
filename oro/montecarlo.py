"""Simulación de 5.000 escenarios de 10 años remuestreando bloques de 6 meses de la cartera histórica."""
import numpy as np, pandas as pd
import motor_ls as m
from cartera_ls import EST
D = m.cargar(); rng = np.random.default_rng(7)
CONFIG = {"Conservador (1 % cada una)": (0.01,)*4, "Actual (2 % cada una)": (0.02,)*4,
          "Equilibrado (D 3 · E 1 · G 4 · S 3)": (0.03, 0.01, 0.04, 0.03), "Agresivo (4 % cada una)": (0.04,)*4}
filas = []
for nom, rs in CONFIG.items():
    eq = m.combinar([m.backtest(D, p, riesgo=r)[1] for p, r in zip(EST.values(), rs)])
    men = eq.resample("ME").last().pct_change().dropna().values
    yrs = (eq.index[-1]-eq.index[0]).days/365.25
    cagrs, dds = [], []
    for _ in range(5000):
        bloques = [men[i:i+6] for i in rng.integers(0, len(men)-6, 20)]
        r = np.concatenate(bloques)[:120]; c = np.cumprod(1+r)
        cagrs.append(c[-1]**(1/10)-1); dds.append((c/np.maximum.accumulate(c)-1).min())
    cagrs, dds = np.array(cagrs), np.array(dds)
    filas.append({"Configuración": nom, "Histórico: anual": f"{(eq.iloc[-1]/eq.iloc[0])**(1/yrs)-1:.1%}",
                  "Histórico: peor caída": f"{(eq/eq.cummax()-1).min():.1%}",
                  "Simul.: anual (mediana)": f"{np.median(cagrs):.1%}", "Simul.: anual (peor 5 %)": f"{np.percentile(cagrs,5):.1%}",
                  "Simul.: peor caída (mediana)": f"{np.median(dds):.1%}", "Simul.: peor caída (peor 5 %)": f"{np.percentile(dds,5):.1%}",
                  "Prob. caída > 25 %": f"{(dds < -0.25).mean():.0%}", "Prob. perder en 10 años": f"{(cagrs < 0).mean():.1%}",
                  "10.000 $ → (mediana 10 años)": f"{10000*(1+np.median(cagrs))**10:,.0f} $"})
t = pd.DataFrame(filas).set_index("Configuración"); t.to_csv("resultados/montecarlo.csv")
pd.set_option("display.width", 250); print(t.T.to_string())

"""¿Qué riesgo asignar a cada estrategia (D, E, G, S) para maximizar el beneficio según la caída máxima tolerada?
Se prueban riesgos de 0-4 % por operación en cada una (625 combinaciones). Validación: se elige con 2006-2018 y se mide 2019-2026."""
import itertools, numpy as np, pandas as pd
import motor_ls as m
from cartera_ls import EST
D = m.cargar()
NIV = [0, 0.01, 0.02, 0.03, 0.04]
cache = {(k, r): m.backtest(D, p, riesgo=r)[1] for k, p in EST.items() for r in NIV if r > 0}

def stats(eq):
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    an = eq.resample("YE").last().pct_change().dropna()
    return dict(cagr=(eq.iloc[-1] / eq.iloc[0]) ** (1 / yrs) - 1, dd=(eq / eq.cummax() - 1).min(), peor_ano=an.min(), anos_neg=int((an < 0).sum()))

filas = []
for combo in itertools.product(NIV, repeat=4):
    act = [(k, r) for k, r in zip(EST, combo) if r > 0]
    if not act: continue
    eq = sum(cache[a] for a in act) - 100000 * (len(act) - 1)
    f = dict(D=combo[0], E=combo[1], G=combo[2], S=combo[3], riesgo_max_simult=None)
    f.update({f"{k}_tot": v for k, v in stats(eq).items()})
    f.update({f"{k}_is": v for k, v in stats(eq[eq.index <= "2018-12-31"]).items()})
    f.update({f"{k}_oos": v for k, v in stats(eq[eq.index >= "2019-01-01"]).items()})
    filas.append(f)
r = pd.DataFrame(filas); r.to_csv("resultados/optimo_riesgos.csv", index=False)
pd.set_option("display.width", 250)
cols = ["D", "E", "G", "S", "cagr_tot", "dd_tot", "peor_ano_tot", "anos_neg_tot", "cagr_is", "dd_is", "cagr_oos", "dd_oos"]
print("== Frontera: máxima rentabilidad para cada caída máxima tolerada (2006-2026)")
for lim in [0.10, 0.15, 0.20, 0.25, 0.30, 0.40]:
    q = r[r.dd_tot >= -lim].sort_values("cagr_tot", ascending=False).head(1)
    print(f"caída ≤ {lim:.0%}:"); print(q[cols].round(3).to_string(index=False, header=True))
print("\n== Validación: elegir con 2006-2018 (caída ≤ límite) y medir en 2019-2026")
for lim in [0.15, 0.20, 0.25]:
    q = r[r.dd_is >= -lim].sort_values("cagr_is", ascending=False).head(1)
    print(f"límite {lim:.0%} →"); print(q[cols].round(3).to_string(index=False))
eq_ref = sum(cache[(k, 0.02)] for k in EST) - 300000
print("\nReferencia D+E+G+S al 2 % cada una:", {k: round(v, 3) for k, v in stats(eq_ref).items()})

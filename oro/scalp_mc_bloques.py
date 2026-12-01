"""Monte Carlo por bloques mensuales (conserva rachas reales) para EV, JC, JO y su cartera, y tamaños de lote."""
import numpy as np, pandas as pd
import scalp as s
from scalp_candidatos import CAND
rng = np.random.default_rng(5)
tr = {k.split(" ")[0]: pd.read_csv(f"resultados/operaciones_scalp_{k.split(' ')[0]}.csv", parse_dates=["entrada"]) for k in CAND}
for k, t in tr.items():
    w, l = t.R[t.R > 0], t.R[t.R <= 0]
    print(f"{k}: ganadora media {w.mean():+.2f} R | perdedora media {l.mean():+.2f} R | salidas: {t.motivo.value_counts(normalize=True).round(2).to_dict()}")
def mc(combo, riesgo, n=10000, meses=12):
    t = pd.concat([tr[k] for k in combo])
    t["mes"] = t.entrada.dt.to_period("M")
    bloques = [g.sort_values("entrada").R.values for _, g in t.groupby("mes")]
    fin, dd = [], []
    for _ in range(n):
        r = np.concatenate([bloques[i] for i in rng.integers(0, len(bloques), meses)])
        eq = np.cumprod(1 + riesgo * r)
        fin.append(eq[-1] - 1); dd.append((eq / np.maximum.accumulate(np.maximum(eq, 1)) - 1).min())
    fin, dd = np.array(fin), np.array(dd)
    neg_mes = np.mean([b.sum() < 0 for b in bloques])
    return dict(cartera="+".join(combo), riesgo=f"{riesgo:.2%}", anual_mediana=np.median(fin), anual_p5=np.percentile(fin, 5),
                prob_perder_ano=(fin < 0).mean(), dd_mediana=np.median(dd), dd_p5=np.percentile(dd, 5),
                prob_dd_10=(dd < -0.10).mean(), prob_dd_20=(dd < -0.20).mean(), meses_negativos=neg_mes)
filas = [mc(c, r) for c in [["EV"], ["JC"], ["JO"], ["EV", "JC"], ["EV", "JC", "JO"]] for r in [0.0025, 0.005, 0.01]]
pd.set_option("display.width", 250)
print(pd.DataFrame(filas).round(3).to_string(index=False))
pd.DataFrame(filas).to_csv("resultados/montecarlo_scalp_bloques.csv", index=False)
# Lotes: riesgo por 0,01 lote con el ATR de 1 hora actual
for par, k in [("EURUSD", 1.5), ("USDJPY", 1.5), ("USDJPY", 2.0)]:
    d = s.cargar(par, "1h"); atr = d.ATR.iloc[-200:].median(); px = d.Close.iloc[-1]
    dist = k * atr; usd_001 = dist * 1000 * (1 if par == "EURUSD" else 1 / px)
    print(f"{par} stop {k} ATR = {dist / s.PIP[par]:.1f} pips -> riesgo con 0,01 lote: {usd_001:.2f} USD | cuenta 500 USD: {usd_001/500:.2%} | cuenta 10.000 USD al 0,5 %: {50/usd_001*0.01:.2f} lotes")

"""Candidatas intradía (EURUSD y USDJPY), estrés de costes, comprobación en 15 y 5 minutos y Monte Carlo."""
import numpy as np, pandas as pd
import scalp as s

CAND = {
    "EV · EURUSD VENTA rebote en tendencia bajista (EMA20) · sesión · 1,5 ATR · 1:4": ("EURUSD", s.P("pullback", "tend+sesion", 1.5, 4.0, 24, "dia", "venta")),
    "JC · USDJPY COMPRA ruptura máx. 55 velas · sesión · 1,5 ATR · 1:4": ("USDJPY", s.P("donchian55", "sesion", 1.5, 4.0, 24, "dia", "compra")),
    "JO · USDJPY COMPRA ruptura apertura Londres · 2 ATR · 1:4": ("USDJPY", s.P("orb", "ninguno", 2.0, 4.0, 24, "dia", "compra")),
}
CORTE = pd.Timestamp("2025-08-01", tz="UTC")
rng = np.random.default_rng(11)


def anos(tr_or_d):
    x = tr_or_d.index
    return (x[-1] - x[0]).days / 365.25


def montecarlo(R, ops_ano, riesgo, n=10000, anos_sim=1.0):
    k = max(int(round(ops_ano * anos_sim)), 1)
    fin, dd, peor_racha = [], [], []
    for _ in range(n):
        r = rng.choice(R, size=k, replace=True)
        eq = np.cumprod(1 + riesgo * r)
        fin.append(eq[-1] - 1)
        dd.append((eq / np.maximum.accumulate(np.maximum(eq, 1)) - 1).min())
    fin, dd = np.array(fin), np.array(dd)
    return dict(mediana=np.median(fin), p5=np.percentile(fin, 5), p95=np.percentile(fin, 95), prob_perder=(fin < 0).mean(),
                dd_mediana=np.median(dd), dd_p5=np.percentile(dd, 5), prob_dd10=(dd < -0.10).mean(), prob_dd20=(dd < -0.20).mean())


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    data = {(p, tf): s.cargar(p, tf) for p in ["EURUSD", "USDJPY"] for tf in ["1h", "15m", "5m"]}
    filas, todas = [], {}
    for nom, (par, p) in CAND.items():
        d = data[(par, "1h")]; a = anos(d)
        tr = s.backtest(d, p); todas[nom] = tr
        m = s.metricas(tr, a)
        is_, oos = tr[tr.entrada < CORTE], tr[tr.entrada >= CORTE]
        f = dict(estrategia=nom.split(" · ")[0], ops_ano=m["ops_ano"], acierto=m["acierto"], llega_obj=m["pct_obj"], R_medio=m["R_medio"],
                 R_is=is_.R.mean(), R_oos=oos.R.mean(), R_ano=m["R_ano"], pf=m["pf"], dd_R=m["dd_R"], racha=m["racha"])
        tr2 = s.backtest(d, p, coste_pips=1.5); f["R_medio_coste_x2"] = tr2.R.mean()
        for tf in ["15m", "5m"]:
            t3 = s.backtest(data[(par, tf)], p); f[f"{tf}_ops"] = len(t3); f[f"{tf}_R_medio"] = t3.R.mean() if len(t3) else np.nan
        filas.append(f)
        tr.to_csv(f"resultados/operaciones_scalp_{nom.split(' ')[0]}.csv", index=False)
    t = pd.DataFrame(filas).set_index("estrategia")
    print(t.round(2).T.to_string())
    print("\nR por trimestre:")
    q = pd.DataFrame({k.split(" ")[0]: v.groupby(v.entrada.dt.to_period("Q")).R.sum() for k, v in todas.items()}).fillna(0).round(1)
    print(q.T.to_string())
    print("\nMonte Carlo (10.000 años simulados remuestreando operaciones):")
    mc = []
    for nom, tr in todas.items():
        e = nom.split(" ")[0]; ops = len(tr) / anos(data[(CAND[nom][0], "1h")])
        for riesgo in [0.005, 0.01]:
            for base, R in [("todas", tr.R.values), ("solo fuera de muestra", tr[tr.entrada >= CORTE].R.values)]:
                mc.append(dict(estrategia=e, riesgo=f"{riesgo:.1%}", base=base, **montecarlo(R, ops, riesgo)))
    # cartera EV + JC (+JO): operaciones juntas, misma cuenta
    for combo in [["EV", "JC"], ["EV", "JC", "JO"]]:
        R = np.concatenate([todas[k].R.values for k in todas if k.split(" ")[0] in combo])
        ops = sum(len(todas[k]) for k in todas if k.split(" ")[0] in combo) / 2.8
        for riesgo in [0.005, 0.01]:
            mc.append(dict(estrategia="+".join(combo), riesgo=f"{riesgo:.1%}", base="todas", **montecarlo(R, ops, riesgo)))
    mc = pd.DataFrame(mc); mc.to_csv("resultados/montecarlo_scalp.csv", index=False)
    print(mc.round(3).to_string(index=False))

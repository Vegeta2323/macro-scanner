"""Candidatas intradía con 22 años de datos de MT4: detalle por año, sensibilidad, costes, 15 min y Monte Carlo."""
import numpy as np, pandas as pd
import scalp as s

CAND = {
    "JO · USDJPY COMPRA ruptura de la apertura de Londres": ("USDJPY", s.P("orb", "ninguno", 1.5, 4.0, 24, "libre", "compra")),
    "JD · USDJPY COMPRA ruptura del máximo de 20 velas": ("USDJPY", s.P("donchian20", "ninguno", 1.5, 4.0, 24, "libre", "compra")),
    "JM · USDJPY COMPRA ruptura del máximo de 55 velas (sesión)": ("USDJPY", s.P("donchian55", "sesion", 1.5, 4.0, 48, "libre", "compra")),
    "EO · EURUSD VENTA ruptura del mínimo de la apertura de Londres": ("EURUSD", s.P("orb", "ninguno", 2.0, 4.0, 24, "libre", "venta")),
    "EV · EURUSD VENTA rebote a la EMA20 (la de la prueba anterior)": ("EURUSD", s.P("pullback", "tend+sesion", 1.5, 4.0, 24, "dia", "venta")),
}
rng = np.random.default_rng(3)


def anos(d):
    return (d.index[-1] - d.index[0]).days / 365.25


if __name__ == "__main__":
    pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
    D = {(p, tf): s.cargar(p, tf, "mt4") for p in ["EURUSD", "USDJPY"] for tf in ["1h", "15m"]}
    resumen, trs = [], {}
    for nom, (par, p) in CAND.items():
        d = D[(par, "1h")]; tr = s.backtest(d, p); trs[nom] = tr
        m = s.metricas(tr, anos(d)); e = nom.split(" ")[0]
        y = tr.groupby(tr.entrada.dt.year).R.sum()
        tr2 = s.backtest(d, p, coste_pips=1.5)
        t15 = s.backtest(D[(par, "15m")], p)
        resumen.append(dict(est=e, ops_ano=m["ops_ano"], acierto=m["acierto"], obj=m["pct_obj"], R_medio=m["R_medio"], R_ano=m["R_ano"], pf=m["pf"],
                            dd_R=m["dd_R"], racha=m["racha"], anos_pos=f"{(y > 0).sum()}/{len(y)}", R_coste2=tr2.R.mean(),
                            R_15m=t15.R.mean() if len(t15) else np.nan, ops_15m=len(t15)))
        tr.to_csv(f"resultados/operaciones_scalp22_{e}.csv", index=False)
    print(pd.DataFrame(resumen).set_index("est").round(3).T.to_string())
    print("\nR por año:")
    yy = pd.DataFrame({k.split(" ")[0]: v.groupby(v.entrada.dt.year).R.sum() for k, v in trs.items()}).fillna(0).round(0).astype(int)
    print(yy.T.to_string())
    # sensibilidad: vecinos de cada candidata (k, R, barras) -> R medio por periodo
    print("\nSensibilidad (mediana de vecinos: k±0,5, R 3-5, barras 12-48) R medio por periodo A/B/C:")
    for nom, (par, p) in CAND.items():
        if nom.startswith("EV"): continue
        filas = []
        for k in [p.k - 0.5, p.k, p.k + 0.5]:
            for R in [3.0, 4.0, 5.0]:
                for mb in [12, 24, 48]:
                    q = s.P(p.familia, p.filtro, max(k, 0.5), R, mb, p.modo, p.lados)
                    t = s.backtest(D[(par, "1h")], q)
                    a = t[t.entrada < "2013-01-01"].R.mean(); b = t[(t.entrada >= "2013-01-01") & (t.entrada < "2019-01-01")].R.mean(); c = t[t.entrada >= "2019-01-01"].R.mean()
                    filas.append((a, b, c))
        f = np.array(filas)
        print(f"  {nom.split(' ')[0]}: A {np.median(f[:,0]):+.3f} | B {np.median(f[:,1]):+.3f} | C {np.median(f[:,2]):+.3f} | % de vecinos positivos en los 3 periodos: {np.mean((f > 0).all(axis=1)):.0%}")
    # correlación mensual y cartera
    mens = pd.DataFrame({k.split(" ")[0]: v.set_index("entrada").R.resample("ME").sum() for k, v in trs.items()}).fillna(0)
    print("\nCorrelación mensual de R:"); print(mens.corr().round(2).to_string())
    # Monte Carlo por bloques mensuales (22 años de meses)
    def mc(combo, riesgo, n=10000, meses=12):
        bl = [mens[combo].sum(axis=1).values]
        m = mens[combo].sum(axis=1).values
        # usamos R mensual agregado como bloque; reconstruimos curva multiplicativa aproximada por mes
        fin, dd = [], []
        for _ in range(n):
            r = m[rng.integers(0, len(m), meses)] * riesgo
            eq = np.cumprod(1 + r)
            fin.append(eq[-1] - 1); dd.append((eq / np.maximum.accumulate(np.maximum(eq, 1)) - 1).min())
        fin, dd = np.array(fin), np.array(dd)
        return dict(cartera="+".join(combo), riesgo=f"{riesgo:.2%}", anual_mediana=np.median(fin), anual_p5=np.percentile(fin, 5), prob_perder_ano=(fin < 0).mean(),
                    dd_mediana=np.median(dd), dd_p5=np.percentile(dd, 5), prob_dd10=(dd < -0.10).mean(), prob_dd20=(dd < -0.20).mean())
    filas = [mc(c, r) for c in [["JO"], ["JD"], ["JO", "JD"], ["JO", "JM", "EO"], ["JO", "JD", "JM"]] for r in [0.0025, 0.005]]
    print("\nMonte Carlo (10.000 años simulados con meses reales de 22 años):")
    out = pd.DataFrame(filas); out.to_csv("resultados/montecarlo_scalp22.csv", index=False)
    print(out.round(3).to_string(index=False))
    # peor racha histórica en R mensual y peor año
    for k in ["JO", "JD", "EO"]:
        c = mens[k].cumsum(); print(f"{k}: peor caída histórica en R {(c - c.cummax()).min():.1f} R | peor año {yy[k].min()} R | meses negativos {(mens[k] < 0).mean():.0%}")

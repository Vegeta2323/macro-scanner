"""Filtro 'USDJPY cerca de su máximo de 1 año' + stop 2 ATR + una sola posición. Robustez por periodos y Monte Carlo."""
import numpy as np, pandas as pd
import scalp as s
d = s.cargar("USDJPY", "1h", "mt4")
diario = d.Close.resample("1D").last().dropna()
dist = (diario / diario.rolling(252).max() - 1).shift(1)
rng = np.random.default_rng(9)
def cartera(k):
    P = {"JM": s.P("donchian55", "sesion", k, 4.0, 48, "libre", "compra"), "JO": s.P("orb", "ninguno", k, 4.0, 24, "libre", "compra"),
         "JD": s.P("donchian20", "ninguno", k, 4.0, 24, "libre", "compra")}
    al = pd.concat([s.backtest(d, p).assign(est=e) for e, p in P.items()])
    al = al.sort_values(["entrada", "est"], key=lambda c: c.map({"JM": 0, "JO": 1, "JD": 2}) if c.name == "est" else c)
    al["dist"] = al.entrada.dt.normalize().map(dist)
    return al
def una_a_la_vez(t):
    lib = pd.Timestamp("1900-01-01", tz="UTC"); fl = []
    for _, r in t.iterrows():
        if r.entrada >= lib: fl.append(r); lib = r.salida
    return pd.DataFrame(fl)
def linea(nombre, t, anos=21.9):
    c = t.R.cumsum(); dd = (c - c.cummax()).min()
    p = lambda a, b: t[(t.entrada >= a) & (t.entrada < b)].R
    A, B, C = p("2000", "2013"), p("2013", "2019"), p("2019", "2030")
    yr = t.groupby(t.entrada.dt.year).R.sum()
    print(f"{nombre:34s} ops/año {len(t)/anos:5.1f} | acierto {(t.R>0).mean():.0%} | R medio {t.R.mean():+.3f} (A {A.mean():+.2f} B {B.mean():+.2f} C {C.mean():+.2f}) | R/año {t.R.sum()/anos:5.1f} | caída {dd:6.1f} R | años+ {(yr>0).sum()}/{len(yr)} | racha {max(len(x) for x in ''.join('1' if r<0 else '0' for r in t.R).split('0'))}")
    return t
res = {}
for k in [1.5, 2.0]:
    al = cartera(k)
    print(f"\n=== stop {k} ATR, una sola compra de USDJPY a la vez ===")
    res[(k, None)] = linea("sin filtro", una_a_la_vez(al))
    for u in [0.005, 0.01, 0.02]:
        res[(k, u)] = linea(f"solo si está a ≤{u:.1%} del máx. 1 año", una_a_la_vez(al[al.dist >= -u]))
# Monte Carlo por meses reales para la versión elegida
def mc(t, riesgo, n=10000):
    m = t.set_index("entrada").R.resample("ME").sum().reindex(pd.period_range("2005-01", "2026-12", freq="M").to_timestamp("M").tz_localize("UTC"), fill_value=0).values
    fin, dd = [], []
    for _ in range(n):
        eq = np.cumprod(1 + riesgo * m[rng.integers(0, len(m), 12)])
        fin.append(eq[-1] - 1); dd.append((eq / np.maximum.accumulate(np.maximum(eq, 1)) - 1).min())
    fin, dd = np.array(fin), np.array(dd)
    return f"riesgo {riesgo:.2%}: anual mediana {np.median(fin):+.1%}, peor 5 % {np.percentile(fin,5):+.1%}, prob. perder un año {(fin<0).mean():.0%}, caída mediana {np.median(dd):.1%}, peor 5 % {np.percentile(dd,5):.1%}"
print("\nMonte Carlo (meses reales 2005-2026):")
for nombre, key in [("actual (1,5 ATR, sin filtro)", (1.5, None)), ("2 ATR, sin filtro", (2.0, None)), ("2 ATR + máx. 1 año ≤1 %", (2.0, 0.01)), ("2 ATR + máx. 1 año ≤2 %", (2.0, 0.02))]:
    for r in [0.0025, 0.005]: print(f"  {nombre:30s} {mc(res[key], r)}")
res[(2.0, 0.01)].to_csv("resultados/operaciones_fxintra_v2.csv", index=False)

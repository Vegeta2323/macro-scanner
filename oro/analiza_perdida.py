"""¿Qué cambios mejoran JO/JD/JM de forma robusta (22 años, periodos A/B/C)? Sin ajustar a la operación de hoy."""
import numpy as np, pandas as pd
import scalp as s
d = s.cargar("USDJPY", "1h", "mt4")
P = {"JO": s.P("orb", "ninguno", 1.5, 4.0, 24, "libre", "compra"),
     "JD": s.P("donchian20", "ninguno", 1.5, 4.0, 24, "libre", "compra"),
     "JM": s.P("donchian55", "sesion", 1.5, 4.0, 48, "libre", "compra")}
tr = {k: s.backtest(d, p) for k, p in P.items()}
per = lambda t: (t[t.entrada < "2013"].R.mean(), t[(t.entrada >= "2013") & (t.entrada < "2019")].R.mean(), t[t.entrada >= "2019"].R.mean())
# 1) ¿Cuántas veces entran juntas en la misma vela?
todas = pd.concat([t.assign(est=k) for k, t in tr.items()])
n_por_vela = todas.groupby("entrada").est.count()
todas["n_juntas"] = todas.entrada.map(n_por_vela)
print("Operaciones por número de estrategias que entran en la misma vela:")
print(todas.groupby("n_juntas").R.agg(["count", "mean"]).round(3).to_string())
# 2) Cartera sin duplicar: solo una compra de USDJPY abierta a la vez (prioridad JM > JO > JD)
orden = todas.sort_values(["entrada", "est"], key=lambda c: c.map({"JM": 0, "JO": 1, "JD": 2}) if c.name == "est" else c)
libre_desde = pd.Timestamp("1900-01-01", tz="UTC"); filas = []
for _, r in orden.iterrows():
    if r.entrada >= libre_desde:
        filas.append(r); libre_desde = r.salida
dedup = pd.DataFrame(filas)
def resumen(nombre, t, anos=21.9):
    c = t.sort_values("entrada").R.cumsum(); dd = (c - c.cummax()).min()
    a, b, cc = per(t)
    print(f"{nombre:38s} ops/año {len(t)/anos:6.1f} | R medio {t.R.mean():+.3f} (A {a:+.3f} B {b:+.3f} C {cc:+.3f}) | R/año {t.R.sum()/anos:5.1f} | peor caída {dd:6.1f} R | R/año ÷ caída {t.R.sum()/anos/abs(dd):.2f}")
print()
resumen("Las 3 juntas (como hoy, hasta 3 a la vez)", todas)
resumen("Una sola compra USDJPY a la vez", dedup)
for k, t in tr.items(): resumen(f"Solo {k}", t)
# 3) ¿Comprar rupturas cuando el USDJPY está en máximos de 1 año empeora?
dd1 = s.cargar("USDJPY", "1h", "mt4")
diario = dd1.Close.resample("1D").last().dropna(); max252 = diario.rolling(252).max()
dist = (diario / max252 - 1).shift(1)  # día anterior, sin mirar el futuro
dedup["dist_max1a"] = dedup.entrada.dt.normalize().map(dist)
dedup["zona"] = pd.cut(dedup.dist_max1a, [-1, -0.05, -0.02, -0.005, 0.01], labels=["más de 5 % bajo el máx.", "2-5 % bajo", "0,5-2 % bajo", "en máximos (≤0,5 %)"])
print("\nUna sola a la vez: R medio según distancia al máximo de 1 año (por periodo)")
g = dedup.groupby("zona", observed=False)
print(pd.DataFrame({"ops": g.R.count(), "R_medio": g.R.mean(),
    "A": dedup[dedup.entrada < "2013"].groupby("zona", observed=False).R.mean(),
    "B": dedup[(dedup.entrada >= "2013") & (dedup.entrada < "2019")].groupby("zona", observed=False).R.mean(),
    "C": dedup[dedup.entrada >= "2019"].groupby("zona", observed=False).R.mean()}).round(3).to_string())
# 4) Stop más ancho (ruido de noticias): k = 1,5 / 2 / 2,5 con una sola a la vez
print("\nStop en ATR (una sola a la vez):")
for k in [1.5, 2.0, 2.5]:
    tt = {e: s.backtest(d, s.P(p.familia, p.filtro, k, p.R, p.max_barras, p.modo, p.lados)) for e, p in P.items()}
    al = pd.concat([t.assign(est=e) for e, t in tt.items()])
    o = al.sort_values(["entrada", "est"], key=lambda c: c.map({"JM": 0, "JO": 1, "JD": 2}) if c.name == "est" else c)
    lib = pd.Timestamp("1900-01-01", tz="UTC"); fl = []
    for _, r in o.iterrows():
        if r.entrada >= lib: fl.append(r); lib = r.salida
    resumen(f"  stop {k} ATR", pd.DataFrame(fl))

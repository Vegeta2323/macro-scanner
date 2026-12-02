"""Regla única de reversión en tendencia (estilo Connors), igual para los 11 mercados. Sin optimizar por par."""
import numpy as np, pandas as pd
import motor_ls as m
import grid_alto_acierto as g   # carga datos y costes
rng = np.random.default_rng(21)
VARIANTES = {
    "RU1 · salida al cruzar la media de 5 días (máx. 10 días), stop 2 ATR": ("sma5", 10, 2.0),
    "RU2 · objetivo 1R (máx. 10 días), stop 2 ATR": ("R1", 10, 2.0),
}
def corre(par, sal, dd, k):
    tl, el = m.backtest(g.DATA[par], m.P("L", "rsi2<5", 1, "sobre200", k, sal, dd), riesgo=0.005, desde="2004-01-01")
    ts, es = m.backtest(g.DATA[par], m.P("S", "rsi2>95", -1, "bajo200", k, sal, dd), riesgo=0.005, desde="2004-01-01")
    return pd.concat([tl, ts]), [el, es]
for nom, (sal, dd, k) in VARIANTES.items():
    print(f"\n===== {nom}  (compra si RSI(2)<5 y precio > media 200; venta si RSI(2)>95 y precio < media 200)")
    filas, curvas, todas = [], [], []
    for par in g.PARES:
        t, eqs = corre(par, sal, dd, k); curvas += eqs; todas.append(t.assign(par=par))
        per = lambda a, b: t[(t.entrada >= a) & (t.entrada < b)].R
        A, B, C = per("2000", "2013"), per("2013", "2019"), per("2019", "2030")
        filas.append(dict(par=par, ops_ano=len(t) / 21.5, acierto=(t.R > 0).mean(), R_medio=t.R.mean(), A=A.mean(), B=B.mean(), C=C.mean(),
                          gana_ABC=(A.mean() > 0) & (B.mean() > 0) & (C.mean() > 0), compras=(t.dir == 1).sum(), ventas=(t.dir == -1).sum()))
    f = pd.DataFrame(filas); print(f.round(3).to_string(index=False))
    T = pd.concat(todas)
    print(f"TOTAL: {len(T)/21.5:.0f} ops/año | acierto {(T.R>0).mean():.1%} | R medio {T.R.mean():+.3f} | ganadora media {T.R[T.R>0].mean():+.2f} R, perdedora media {T.R[T.R<=0].mean():+.2f} R | pares que ganan en A, B y C: {f.gana_ABC.sum()}/11")
    eq = m.combinar(curvas); y = (eq.iloc[-1] / eq.iloc[0]) ** (1 / ((eq.index[-1] - eq.index[0]).days / 365.25)) - 1
    an = eq.resample("YE").last().pct_change().dropna()
    print(f"Cartera 11 mercados al 0,5 % por operación: {y:.1%} anual, peor caída {(eq/eq.cummax()-1).min():.1%}, años negativos {(an<0).sum()}/{len(an)}, peor año {an.min():.1%}")
    men = eq.resample("ME").last().pct_change().dropna().values
    fin, ddd = [], []
    for _ in range(10000):
        r = np.concatenate([men[i:i+3] for i in rng.integers(0, len(men)-3, 4)]); c = np.cumprod(1+r)
        fin.append(c[-1]-1); ddd.append((c/np.maximum.accumulate(c)-1).min())
    fin, ddd = np.array(fin), np.array(ddd)
    print(f"Monte Carlo 1 año (0,5 %): mediana {np.median(fin):+.1%}, peor 5 % {np.percentile(fin,5):+.1%}, prob. perder {(fin<0).mean():.0%}, caída mediana {np.median(ddd):.1%}, peor 5 % {np.percentile(ddd,5):.1%}")
    T.to_csv(f"resultados/operaciones_{nom.split(' ')[0]}.csv", index=False)

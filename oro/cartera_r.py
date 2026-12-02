"""Estrategias con objetivo 1:4/1:5 y su combinación en cartera."""
import pandas as pd, numpy as np, motor
from motor import cargar, Params, backtest, metricas
D = cargar()
EST = {
 "D · RSI(2)<10 + rend. real · 1:4": Params("D", entrada="rsi2", filtro="ry", stop_atr=1.5, objetivo="R4", max_dias=30),
 "D2 · RSI(2)<10 + tendencia + rend. real · 1:4": Params("D2", entrada="rsi2", filtro="tend+ry", stop_atr=1.5, objetivo="R4", max_dias=30),
 "E · Caída 5 % (máx 252) + tendencia · 1:5": Params("E", entrada="umbral", umbral=0.05, lookback=252, filtro="tend", stop_atr=2, objetivo="R5", max_dias=120),
 "F · Caída 3 % (máx 60) + tendencia · 1:4": Params("F", entrada="umbral", umbral=0.03, lookback=60, filtro="tend", stop_atr=2, objetivo="R4", max_dias=60),
}
PER = {"2006-11": ("2006-01-01","2011-08-31"), "2011-15 bajista": ("2011-09-01","2015-12-31"), "2016-25": ("2016-01-01","2025-12-31"), "2026 bajista": ("2026-01-01", None)}
def corre(riesgo=0.01):
    motor.RIESGO = riesgo
    out = {k: backtest(D, p) for k, p in EST.items()}
    motor.RIESGO = 0.01
    return out
if __name__ == "__main__":
    pd.set_option("display.width", 250)
    res = corre()
    filas = []
    for k, (t, e) in res.items():
        m = metricas(t, e)
        f = dict(estrategia=k, ops=m["ops"], ops_ano=m["ops_ano"], acierto=m["acierto"], pct_objetivo=(t.motivo=="objetivo").mean(),
                 pct_stop=t.motivo.str.startswith("stop").mean(), R_medio=m["R_medio"], R_ano=t.R.sum()/20.9, pf=m["pf"], max_dd=m["max_dd"],
                 dias_med=m["sesiones_med"], racha_perd=(t.R<0).astype(int).groupby((t.R>=0).cumsum()).sum().max())
        for n,(a,b) in PER.items(): f[n] = t[(t.entrada>=a)&((t.entrada<=b) if b else True)].R.sum()
        filas.append(f)
    print(pd.DataFrame(filas).round(2).T.to_string())
    for combo in [["D · RSI(2)<10 + rend. real · 1:4","E · Caída 5 % (máx 252) + tendencia · 1:5"],
                  ["D · RSI(2)<10 + rend. real · 1:4","E · Caída 5 % (máx 252) + tendencia · 1:5","F · Caída 3 % (máx 60) + tendencia · 1:4"]]:
        print("\nCartera:", " + ".join(c.split(" ·")[0] for c in combo))
        for r in [0.01, 0.02]:
            rr = corre(r)
            eq = sum(rr[c][1] for c in combo) - 100000*(len(combo)-1)
            yrs = (eq.index[-1]-eq.index[0]).days/365.25; an = eq.resample("YE").last().pct_change().dropna()
            print(f"  riesgo {r:.0%} por operación: CAGR {(eq.iloc[-1]/eq.iloc[0])**(1/yrs)-1:.1%} | máx caída {(eq/eq.cummax()-1).min():.1%} | mejor año {an.max():.1%} | peor año {an.min():.1%} | años negativos {(an<0).sum()}/{len(an)} | 2026 {an.iloc[-1]:.1%}")
        tt = pd.concat([res[c][0] for c in combo])
        print(f"  operaciones/año {len(tt)/20.9:.1f} | R/año {tt.R.sum()/20.9:.2f}")
    t = res["D · RSI(2)<10 + rend. real · 1:4"][0]
    print("\nD por año (R):"); print(t.groupby(t.entrada.dt.year).R.sum().round(1).to_frame().T.to_string())
    for k,(t,e) in res.items(): t.to_csv(f"resultados/operaciones_{k.split(' ')[0]}.csv", index=False)

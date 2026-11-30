"""Análisis detallado de las estrategias candidatas y su combinación."""
import pandas as pd, numpy as np
from motor import cargar, Params, backtest, metricas

D = cargar()
CANDIDATOS = {
    "A · Caída 5 % + tendencia": Params("A", entrada="umbral", umbral=0.05, filtro="tend", stop_atr=3, objetivo="ninguno", max_dias=30),
    "B · RSI(2) + tendencia + macro": Params("B", entrada="rsi2", filtro="tend+macro", stop_atr=2, objetivo="sma5", max_dias=5),
    "C · Escalera 5 %+10 % + tendencia": Params("C", entrada="escalera", umbral=0.05, umbral2=0.10, filtro="tend", stop_atr=3, objetivo="ninguno", max_dias=30),
    "Ref · Caída 10 % sin filtro": Params("R10", entrada="umbral", umbral=0.10, filtro="ninguno", stop_atr=3, objetivo="ninguno", max_dias=30),
    "Ref · Caída 5 % sin filtro": Params("R5", entrada="umbral", umbral=0.05, filtro="ninguno", stop_atr=3, objetivo="ninguno", max_dias=30),
}
PERIODOS = {"2006-11 alcista": ("2006-01-01", "2011-08-31"), "2011-15 bajista": ("2011-09-01", "2015-12-31"),
            "2016-25 alcista": ("2016-01-01", "2025-12-31"), "2026 bajista": ("2026-01-01", None)}


def tabla():
    filas, trades_all, eqs = [], {}, {}
    for nom, p in CANDIDATOS.items():
        t, e = backtest(D, p)
        trades_all[nom], eqs[nom] = t, e
        m = metricas(t, e)
        fila = {"estrategia": nom, **m}
        for pn, (a, b) in PERIODOS.items():
            tt = t[(t.entrada >= a) & ((t.entrada <= b) if b else True)]
            fila[f"R {pn}"] = tt.R.sum()
            fila[f"ops {pn}"] = len(tt)
        filas.append(fila)
    # Combinación A + B (cada una con 1 % de riesgo y su propio capital nocional)
    comb = eqs[list(CANDIDATOS)[0]] + eqs[list(CANDIDATOS)[1]] - 100_000
    tc = pd.concat([trades_all[list(CANDIDATOS)[0]], trades_all[list(CANDIDATOS)[1]]])
    mc = metricas(tc, comb); mc["ret_total"] = comb.iloc[-1] / comb.iloc[0] - 1
    filas.append({"estrategia": "A + B combinadas", **mc,
                  **{f"R {pn}": tc[(tc.entrada >= a) & ((tc.entrada <= b) if b else True)].R.sum() for pn, (a, b) in PERIODOS.items()},
                  **{f"ops {pn}": len(tc[(tc.entrada >= a) & ((tc.entrada <= b) if b else True)]) for pn, (a, b) in PERIODOS.items()}})
    return pd.DataFrame(filas), trades_all, eqs, comb


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    t, trades, eqs, comb = tabla()
    t.to_csv("resultados/candidatos.csv", index=False)
    print(t.round(3).T.to_string())
    for nom, tr in trades.items():
        tr.to_csv(f"resultados/operaciones_{nom.split(' ')[0].replace('Ref','ref')}{'_10' if '10 %' in nom and 'Ref' in nom else ''}{'_5' if 'Ref · Caída 5' in nom else ''}.csv", index=False)
    print("\nA por año (R):"); a = trades[list(trades)[0]]; print(a.groupby(a.entrada.dt.year).R.agg(['count', 'sum']).round(2).T.to_string())
    print("\nB por año (R):"); b = trades[list(trades)[1]]; print(b.groupby(b.entrada.dt.year).R.agg(['count', 'sum']).round(2).T.to_string())
    print("\nOperaciones en 2026:")
    for nom in list(trades)[:3] + ["Ref · Caída 10 % sin filtro"]:
        tr = trades[nom]; print(nom); print(tr[tr.entrada >= "2026-01-01"][["entrada", "salida", "tramos", "px_entrada", "px_salida", "motivo", "R"]].round(2).to_string(index=False))
    pd.DataFrame({**eqs, "A + B combinadas": comb}).to_csv("resultados/curvas_capital.csv")

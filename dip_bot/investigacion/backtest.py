"""Backtest de acumulación: $100/mes, nunca se vende, el efectivo en espera rinde T-Bills (^IRX).

Señales con el cierre del día t (drawdown del ^GSPC respecto a su máximo histórico, RSI14),
ejecución al cierre del día t+1 en SPY (precio ajustado por dividendos). Se permiten fracciones.
"""
import json
import math
import numpy as np
import pandas as pd
from data import load

MONTHLY = 100.0
FEE = 0.0005          # 5 pb por compra (comisión + slippage)
MAIN_START, MAIN_END = "2006-12-01", None


def rsi(px: pd.Series, n=14):
    d = px.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def prepare():
    df = load()
    df["dd"] = df["spx"] / df["spx"].cummax() - 1
    df["ath"] = df["dd"] >= 0
    df["rsi"] = rsi(df["spx"])
    df["cash_g"] = (1 + df["irx"] / 100) ** (1 / 252)
    m = df.index.to_period("M")
    df["first_of_month"] = np.r_[True, m[1:] != m[:-1]]
    return df


STRATS = {
    "DCA mensual (benchmark)": dict(kind="dca"),
    "Reserva → todo a −5%": dict(levels=[(0.05, 1)]),
    "Reserva → todo a −10%": dict(levels=[(0.10, 1)]),
    "Reserva → todo a −15%": dict(levels=[(0.15, 1)]),
    "Reserva → todo a −20%": dict(levels=[(0.20, 1)]),
    "Reserva → todo a −10% (máx. 12 meses)": dict(levels=[(0.10, 1)], timeout=12),
    "Reserva → todo a −20% (máx. 24 meses)": dict(levels=[(0.20, 1)], timeout=24),
    "Escalera 5/10/20/30% (25% c/u)": dict(levels=[(0.05, 1), (0.10, 1), (0.20, 1), (0.30, 1)]),
    "Escalera 10/20/30/40% (25% c/u)": dict(levels=[(0.10, 1), (0.20, 1), (0.30, 1), (0.40, 1)]),
    "Escalera 5/10/20/30% (máx. 12 meses)": dict(levels=[(0.05, 1), (0.10, 1), (0.20, 1), (0.30, 1)], timeout=12),
    "Híbrida 50% DCA + 50% escalera": dict(dca_frac=0.5, levels=[(0.05, 1), (0.10, 1), (0.20, 1), (0.30, 1)]),
    "Híbrida 50% DCA + 50% escalera (máx. 12m)": dict(dca_frac=0.5, levels=[(0.05, 1), (0.10, 1), (0.20, 1), (0.30, 1)], timeout=12),
    "Híbrida 80% DCA + 20% reserva a −10%": dict(dca_frac=0.8, levels=[(0.10, 1)], timeout=24),
    "Escalera 3 niveles 10/20/30% (20/30/50%, máx. 12m)": dict(levels=[(0.10, 2), (0.20, 3), (0.30, 5)], timeout=12),
    "Híbrida 50% DCA + escalera 3 niveles (máx. 12m)": dict(dca_frac=0.5, levels=[(0.10, 2), (0.20, 3), (0.30, 5)], timeout=12),
    "Sobreventa RSI(14) < 30": dict(rsi=30),
    "Sobreventa RSI(14) < 30 (máx. 6 meses)": dict(rsi=30, timeout=6),
}


def run(df: pd.DataFrame, p: dict, start=MAIN_START, end=MAIN_END, keep_curve=False):
    w = df.loc[start:end]
    spy, dd, ath, r, g, fom = (w["spy"].values, w["dd"].values, w["ath"].values, w["rsi"].values,
                              w["cash_g"].values, w["first_of_month"].values)
    fom = fom.copy(); fom[0] = True
    n = len(w)
    dca = p.get("kind") == "dca"
    dca_frac = 1.0 if dca else p.get("dca_frac", 0.0)
    levels = p.get("levels", [])
    timeout = p.get("timeout")
    rsi_thr = p.get("rsi")
    cash = shares = contributed = 0.0
    hit = [False] * len(levels)
    pending = 0.0
    last_deploy = 0          # índice del último día en que se desplegó reserva
    months_waiting = 0
    buys, cash_frac_sum = 0, 0.0
    flows = []               # (día, flujo) para TIR
    curve = []
    for i in range(n):
        cash *= g[i]
        if pending > 0:                         # ejecución de la orden de ayer
            amt = min(pending, cash)
            shares += amt * (1 - FEE) / spy[i]; cash -= amt; buys += 1; pending = 0.0
        if fom[i]:
            cash += MONTHLY; contributed += MONTHLY; flows.append((i, -MONTHLY))
            months_waiting += 1
            direct = MONTHLY * dca_frac
            if direct > 0:                      # parte DCA: compra hoy al cierre
                shares += direct * (1 - FEE) / spy[i]; cash -= direct
                if dca: buys += 1
        if dca:
            pass
        else:
            if ath[i]:
                hit = [False] * len(levels)
            order = 0.0
            # escalera de niveles: al tocar un nivel nuevo se despliega su peso relativo al resto
            new = [k for k, (t, _) in enumerate(levels) if not hit[k] and dd[i] <= -t]
            if new:
                remaining = sum(wt for k, (_, wt) in enumerate(levels) if not hit[k])
                wsum = sum(levels[k][1] for k in new)
                for k in new: hit[k] = True
                order = cash * wsum / remaining
            elif levels and all(hit) and fom[i]:
                order = cash                     # pasado el último nivel: el aporte se invierte
            if rsi_thr is not None and r[i] < rsi_thr:
                order = cash
            if timeout is not None and months_waiting > timeout and cash > 1:
                order = cash                     # válvula de seguridad: no esperar indefinidamente
            if order > 0.01:
                pending = order; months_waiting = 0
        val = cash + shares * spy[i]
        cash_frac_sum += cash / val if val > 0 else 0
        if keep_curve:
            curve.append((val, contributed, cash))
    final = cash + shares * spy[-1]
    flows.append((n - 1, final))
    res = dict(final=final, contributed=contributed, profit=final - contributed,
               multiple=final / contributed, irr=xirr(flows, w.index), buys=buys,
               avg_cash_pct=cash_frac_sum / n, cash_end=cash)
    if keep_curve:
        v = np.array([c[0] for c in curve]); inv = np.array([c[1] for c in curve])
        # máximo drawdown de la ganancia sobre lo aportado (independiente de los aportes)
        res["max_dd_value"] = float(np.min(v / np.maximum.accumulate(v) - 1))
        res["curve"] = curve
    return res


def xirr(flows, idx):
    t = np.array([(idx[i] - idx[0]).days / 365.25 for i, _ in flows]); c = np.array([f for _, f in flows])
    f = lambda r: np.sum(c / (1 + r) ** t)
    lo, hi = -0.99, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if f(mid) > 0: lo = mid
        else: hi = mid
    return mid


def rolling(df, years, step_months=1, strats=None):
    strats = strats or STRATS
    starts = pd.date_range("1994-01-01", df.index[-1] - pd.DateOffset(years=years), freq=f"{step_months}MS")
    out = {k: [] for k in strats}
    for s in starts:
        e = s + pd.DateOffset(years=years) - pd.Timedelta(days=1)
        base = run(df, STRATS["DCA mensual (benchmark)"], s, e)["final"]
        for k, p in strats.items():
            out[k].append(run(df, p, s, e)["final"] / base - 1)
    summ = {}
    for k, v in out.items():
        v = np.array(v)
        summ[k] = dict(windows=len(v), beat_pct=float(np.mean(v > 1e-9)), median=float(np.median(v)),
                       worst=float(v.min()), best=float(v.max()))
    return summ, [s.date().isoformat() for s in starts], out


if __name__ == "__main__":
    df = prepare()
    main = {}
    for k, p in STRATS.items():
        main[k] = run(df, p, keep_curve=True)
    base = main["DCA mensual (benchmark)"]["final"]
    rows = []
    for k, r in main.items():
        rows.append(dict(strategy=k, final=r["final"], contributed=r["contributed"], vs_dca=r["final"] / base - 1,
                         irr=r["irr"], buys=r["buys"], avg_cash_pct=r["avg_cash_pct"], cash_end=r["cash_end"],
                         max_dd_value=r["max_dd_value"]))
    tab = pd.DataFrame(rows)
    pd.set_option("display.width", 220)
    print(tab.round(4).to_string())
    roll = {}
    for y in (5, 10, 20):
        s, starts, series = rolling(df, y)
        roll[f"{y}y"] = dict(summary=s, starts=starts, series={k: [round(x, 4) for x in v] for k, v in series.items()})
        print(f"\nVentanas de {y} años:")
        print(pd.DataFrame(s).T.round(4).to_string())
    w = df.loc[MAIN_START:]
    curves = {k: [[round(c[0], 2), c[1], round(c[2], 2)] for c in r["curve"][::5]] for k, r in main.items()}
    json.dump(dict(table=rows, dates=[d.date().isoformat() for d in w.index[::5]], curves=curves,
                   rolling=roll, monthly=MONTHLY, fee=FEE, start=MAIN_START, end=w.index[-1].date().isoformat()),
              open("output/backtest.json", "w"), default=float)
    tab.to_csv("output/backtest_table.csv", index=False)

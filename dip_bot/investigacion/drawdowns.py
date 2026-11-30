"""Episodios de caída del S&P 500 (pico -> valle -> recuperación del máximo previo).

Un episodio empieza en un máximo histórico y termina cuando el índice vuelve a cerrar
en/por encima de ese máximo. Se usan cierres diarios del índice de precios ^GSPC.
"""
import json
import numpy as np
import pandas as pd
from data import load

START = "2006-11-30"           # últimos 20 años
MIN_DEPTH = 0.05               # caídas >= 5%
BUCKETS = [(0.05, 0.10, "5–10%"), (0.10, 0.20, "10–20%"), (0.20, 0.30, "20–30%"),
           (0.30, 0.50, "30–50%"), (0.50, 1.00, "≥50%")]
THRESHOLDS = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
HORIZONS = {"3m": 63, "6m": 126, "12m": 252, "24m": 504}


def episodes(px: pd.Series, min_depth=MIN_DEPTH):
    peak_val, peak_date = px.iloc[0], px.index[0]
    trough_val, trough_date = peak_val, peak_date
    out = []
    for d, v in px.items():
        if v >= peak_val:
            depth = 1 - trough_val / peak_val
            if depth >= min_depth:
                out.append(dict(peak=peak_date, trough=trough_date, recovery=d, depth=depth,
                                peak_px=peak_val, trough_px=trough_val))
            peak_val, peak_date, trough_val, trough_date = v, d, v, d
        elif v < trough_val:
            trough_val, trough_date = v, d
    depth = 1 - trough_val / peak_val
    if depth >= min_depth:  # episodio abierto (sin recuperar)
        out.append(dict(peak=peak_date, trough=trough_date, recovery=None, depth=depth,
                        peak_px=peak_val, trough_px=trough_val))
    return out


def fwd(series, date, n):
    i = series.index.get_loc(date)
    return None if i + n >= len(series) else float(series.iloc[i + n] / series.iloc[i] - 1)


def analyze():
    df = load()
    spx, spy = df["spx"], df["spy"]
    eps = [e for e in episodes(spx) if e["peak"] >= pd.Timestamp(START)]
    rows = []
    for e in eps:
        seg = spx.loc[e["peak"]: e["recovery"] or spx.index[-1]]
        r = dict(peak=e["peak"].date().isoformat(), trough=e["trough"].date().isoformat(),
                 recovery=e["recovery"].date().isoformat() if e["recovery"] is not None else None,
                 depth=round(e["depth"], 4), peak_px=round(e["peak_px"], 2), trough_px=round(e["trough_px"], 2),
                 days_to_trough=int(np.busday_count(e["peak"].date(), e["trough"].date())),
                 days_to_recover=(int(np.busday_count(e["trough"].date(), e["recovery"].date()))
                                  if e["recovery"] is not None else None),
                 cal_days_total=((e["recovery"] or spx.index[-1]) - e["peak"]).days)
        for k, n in HORIZONS.items():  # rendimiento SPY (con dividendos) desde el valle
            r[f"from_trough_{k}"] = fwd(spy, e["trough"], n)
        # cruces de umbral: fecha, caída adicional posterior y rendimiento futuro
        r["crossings"] = {}
        for t in THRESHOLDS:
            hit = seg[seg <= e["peak_px"] * (1 - t)]
            if len(hit):
                d = hit.index[0]
                c = dict(date=d.date().isoformat(),
                         further_drop=round(1 - e["trough_px"] / spx.loc[d], 4))
                for k, n in HORIZONS.items():
                    c[k] = fwd(spy, d, n)
                r["crossings"][f"{int(t*100)}"] = c
        rows.append(r)

    # tabla por rango de profundidad
    table = []
    for lo, hi, name in BUCKETS:
        g = [r for r in rows if lo <= r["depth"] < hi]
        rec = [r for r in g if r["recovery"]]
        def avg(key, src):
            vals = [r[key] for r in src if r[key] is not None]
            return float(np.mean(vals)) if vals else None
        table.append(dict(bucket=name, count=len(g), recovered=len(rec),
                          avg_depth=avg("depth", g), max_depth=max([r["depth"] for r in g], default=None),
                          avg_days_to_trough=avg("days_to_trough", g),
                          avg_days_to_recover=avg("days_to_recover", rec),
                          median_days_to_recover=(float(np.median([r["days_to_recover"] for r in rec])) if rec else None),
                          avg_from_trough_12m=avg("from_trough_12m", g),
                          avg_from_trough_6m=avg("from_trough_6m", g)))

    # estadística por umbral de entrada: qué pasa si compras al cruzar -X%
    thr = []
    for t in THRESHOLDS:
        key = f"{int(t*100)}"
        cs = [r["crossings"][key] for r in rows if key in r["crossings"]]
        def m(k):
            v = [c[k] for c in cs if c[k] is not None]
            return (float(np.mean(v)) if v else None, float(np.mean([x > 0 for x in v])) if v else None)
        thr.append(dict(threshold=t, times=len(cs),
                        avg_further_drop=float(np.mean([c["further_drop"] for c in cs])) if cs else None,
                        max_further_drop=float(max([c["further_drop"] for c in cs])) if cs else None,
                        **{f"avg_{k}": m(k)[0] for k in HORIZONS}, **{f"win_{k}": m(k)[1] for k in HORIZONS}))

    # frecuencia: % del tiempo en drawdown
    w = spx.loc[START:]
    dd = w / spx.cummax().loc[START:] - 1
    time_in = {f"{int(t*100)}": float((dd <= -t).mean()) for t in [0.05, 0.10, 0.20, 0.30, 0.50]}

    sw = swings(spx.loc[START:])
    sw_tab = [dict(bucket=n, count=sum(lo <= x["depth"] < hi for x in sw),
                   avg_depth=(float(np.mean([x["depth"] for x in sw if lo <= x["depth"] < hi]))
                              if any(lo <= x["depth"] < hi for x in sw) else None)) for lo, hi, n in BUCKETS]
    res = dict(start=START, swings=sw, swing_table=sw_tab, end=spx.index[-1].date().isoformat(), episodes=rows, table=table,
               thresholds=thr, time_in_drawdown=time_in,
               dd_series=[[d.date().isoformat(), round(float(x), 4), round(float(p), 2)]
                          for d, x, p in zip(dd.index[::5], dd.values[::5], w.values[::5])])
    json.dump(res, open("output/drawdowns.json", "w"), indent=1, default=str)
    pd.DataFrame([{k: v for k, v in r.items() if k != "crossings"} for r in rows]).to_csv("output/episodes.csv", index=False)
    pd.DataFrame(table).to_csv("output/drawdown_table.csv", index=False)
    pd.DataFrame(thr).to_csv("output/thresholds.csv", index=False)
    return res


def swings(px: pd.Series, rev=0.10):
    """Caídas desde máximos locales (zig-zag): una caída termina cuando el índice rebota >= 10% desde el valle
    (o al marcar nuevo máximo local). Capta correcciones dentro de mercados que aún no recuperan su máximo."""
    hi_v, hi_d, lo_v, lo_d = px.iloc[0], px.index[0], px.iloc[0], px.index[0]
    out = []
    for d, v in px.items():
        if v > hi_v and lo_v >= hi_v:   # tendencia alcista sin caída en curso
            hi_v, hi_d, lo_v, lo_d = v, d, v, d
            continue
        if v < lo_v:
            lo_v, lo_d = v, d
        depth = 1 - lo_v / hi_v
        if v >= lo_v * (1 + rev) or v > hi_v:  # rebote suficiente => caída cerrada
            if depth >= MIN_DEPTH:
                out.append(dict(high=hi_d.date().isoformat(), low=lo_d.date().isoformat(), depth=round(depth, 4)))
            hi_v, hi_d, lo_v, lo_d = v, d, v, d
    depth = 1 - lo_v / hi_v
    if depth >= MIN_DEPTH:
        out.append(dict(high=hi_d.date().isoformat(), low=lo_d.date().isoformat(), depth=round(depth, 4), open=True))
    return out


def swing_table():
    spx = load()["spx"].loc[START:]
    s = swings(spx)
    tab = [dict(bucket=n, count=sum(lo <= x["depth"] < hi for x in s)) for lo, hi, n in BUCKETS]
    return s, tab


if __name__ == "__main__":
    r = analyze()
    pd.set_option("display.width", 220)
    print(pd.DataFrame([{k: v for k, v in e.items() if k not in ("crossings",) and not k.startswith("from_trough_2")}
                        for e in r["episodes"]]).to_string())
    print(pd.DataFrame(r["table"]).round(3).to_string())
    print(pd.DataFrame(r["thresholds"]).round(3).to_string())
    print(r["time_in_drawdown"])

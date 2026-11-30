"""Monte Carlo por bootstrap estacionario de bloques (Politis-Romano) sobre la historia diaria 1993-2026.

Se remuestrean filas completas (retorno ^GSPC, retorno SPY ajustado, tasa ^IRX) para conservar la relación entre
índice, ETF y tasa, y el agrupamiento de las crisis. Cada trayectoria dura 20 años (240 meses x 21 sesiones),
empieza en máximo histórico y aplica las mismas reglas que backtest.run, vectorizadas sobre trayectorias.
"""
import json
import sys
import numpy as np
import pandas as pd
from backtest import prepare, run, STRATS, FEE, MONTHLY

LADDER3 = [(0.10, 2), (0.20, 3), (0.30, 5)]
MC_STRATS = {
    "DCA mensual": dict(kind="dca"),
    "Escalera 3 niveles pura": dict(levels=LADDER3, timeout=12),
    "Escalera 3 niveles híbrida 50/50": dict(dca_frac=0.5, levels=LADDER3, timeout=12),
}
MONTHS, SPM = 240, 21
DEPTHS = [("≥50%", -1, -0.5), ("40–50%", -0.5, -0.4), ("30–40%", -0.4, -0.3), ("20–30%", -0.3, -0.2), ("<20%", -0.2, 0)]


class VecStrat:
    """Estado de una estrategia para N trayectorias a la vez. Reglas idénticas a backtest.run."""

    def __init__(self, p, n):
        self.dca = p.get("kind") == "dca"
        self.dca_frac = 1.0 if self.dca else p.get("dca_frac", 0.0)
        lv = p.get("levels", [])
        self.t = np.array([x[0] for x in lv]); self.w = np.array([x[1] for x in lv], float)
        self.timeout = p.get("timeout")
        self.cash = np.zeros(n); self.shares = np.zeros(n); self.pending = np.zeros(n)
        self.hit = np.zeros((n, len(lv)), bool); self.waiting = np.zeros(n)
        self.cash_frac = np.zeros(n); self.level_hits = np.zeros(len(lv)); self.buys = np.zeros(n)
        self.days = 0

    def step(self, spy, dd, ath, g, fom):
        self.cash *= g
        ex = self.pending > 0
        amt = np.minimum(self.pending, self.cash)
        self.shares += np.where(ex, amt * (1 - FEE) / spy, 0); self.cash -= np.where(ex, amt, 0)
        self.buys += ex; self.pending[:] = 0
        if fom:
            self.cash += MONTHLY; self.waiting += 1
            d = MONTHLY * self.dca_frac
            if d > 0:
                self.shares += d * (1 - FEE) / spy; self.cash -= d
                if self.dca: self.buys += 1
        if not self.dca:
            self.hit[ath] = False
            new = (~self.hit) & (dd[:, None] <= -self.t[None, :])
            anynew = new.any(1)
            remaining = ((~self.hit) * self.w).sum(1); wsum = (new * self.w).sum(1)
            self.level_hits += new.sum(0)
            self.hit |= new
            order = np.where(anynew, self.cash * wsum / np.where(remaining > 0, remaining, 1), 0.0)
            if fom and len(self.t):
                order = np.where(~anynew & self.hit.all(1), self.cash, order)
            if self.timeout is not None:
                order = np.where((self.waiting > self.timeout) & (self.cash > 1), self.cash, order)
            s = order > 0.01
            self.pending = np.where(s, order, 0.0); self.waiting[s] = 0
        val = self.cash + self.shares * spy
        self.cash_frac += np.where(val > 0, self.cash / np.where(val > 0, val, 1), 0); self.days += 1

    def value(self, spy):
        return self.cash + self.shares * spy


def irr_monthly(final, months=MONTHS):
    """TIR anual con aportes de 100 al inicio de cada mes y valor final al cierre del último (vectorizado)."""
    t = np.arange(months) / 12.0; T = months / 12.0
    lo, hi = np.full(final.shape, -0.99), np.full(final.shape, 1.0)
    for _ in range(80):
        mid = (lo + hi) / 2
        f = -MONTHLY * ((1 + mid[:, None]) ** -t[None, :]).sum(1) + final * (1 + mid) ** -T
        lo = np.where(f > 0, mid, lo); hi = np.where(f > 0, hi, mid)
    return mid


def simulate(n=5000, block=252, seed=7, chunk=1000):
    df = prepare()
    r_spx = df["spx"].pct_change().fillna(0).values; r_spy = df["spy"].pct_change().fillna(0).values
    g = df["cash_g"].values; L = len(df); T = MONTHS * SPM
    rng = np.random.default_rng(seed)
    out = {k: dict(final=[], cash_frac=[], buys=[], level_hits=np.zeros(len(p.get("levels", [])))) for k, p in MC_STRATS.items()}
    min_dd_all, dca_paths_pct = [], []
    for c0 in range(0, n, chunk):
        m = min(chunk, n - c0)
        idx = rng.integers(1, L, m)
        spx = np.ones(m); spy = np.ones(m); peak = np.ones(m); min_dd = np.zeros(m)
        strats = {k: VecStrat(p, m) for k, p in MC_STRATS.items()}
        val_pct = []  # percentiles mensuales del valor
        for i in range(T):
            if i > 0:
                jump = rng.random(m) < 1.0 / block
                idx = np.where(jump, rng.integers(1, L, m), idx + 1)
                idx = np.where(idx >= L, 1, idx)
                spx = spx * (1 + r_spx[idx]); spy = spy * (1 + r_spy[idx]); gi = g[idx]
            else:
                gi = np.ones(m)
            peak = np.maximum(peak, spx); dd = spx / peak - 1; min_dd = np.minimum(min_dd, dd)
            ath = dd >= 0; fom = i % SPM == 0
            for s in strats.values():
                s.step(spy, dd, ath, gi, fom)
            if (i + 1) % SPM == 0:
                val_pct.append({k: s.value(spy) for k, s in strats.items()})
        for k, s in strats.items():
            out[k]["final"].append(s.value(spy)); out[k]["cash_frac"].append(s.cash_frac / s.days)
            out[k]["buys"].append(s.buys); out[k]["level_hits"] += s.level_hits
        min_dd_all.append(min_dd); dca_paths_pct.append(val_pct)
        print(f"  {c0 + m}/{n}", file=sys.stderr)
    min_dd = np.concatenate(min_dd_all)
    for k in out:
        for f in ("final", "cash_frac", "buys"):
            out[k][f] = np.concatenate(out[k][f])
    # trayectorias de valor mensual: unir chunks -> percentiles por mes
    fan = {}
    for k in MC_STRATS:
        mat = np.stack([np.concatenate([chunk_p[mo][k] for chunk_p in dca_paths_pct]) for mo in range(MONTHS)])
        fan[k] = {q: np.percentile(mat, q, axis=1).round(1).tolist() for q in (5, 25, 50, 75, 95)}
    return out, min_dd, fan


def summarize(out, min_dd, n):
    base = out["DCA mensual"]["final"]
    crisis = min_dd <= -0.30
    res = {}
    for k, o in out.items():
        f = o["final"]; ratio = f / base - 1; irr = irr_monthly(f)
        def part(mask):
            r = ratio[mask]
            return dict(n=int(mask.sum()), beat=float((r > 1e-9).mean()), median=float(np.median(r)),
                        mean=float(r.mean()), p5=float(np.percentile(r, 5)), p95=float(np.percentile(r, 95)),
                        median_final=float(np.median(f[mask])))
        res[k] = dict(pct={q: float(np.percentile(f, q)) for q in (5, 25, 50, 75, 95)},
                      mean=float(f.mean()), irr_median=float(np.median(irr)),
                      irr_p5=float(np.percentile(irr, 5)), irr_p95=float(np.percentile(irr, 95)),
                      vs_dca=part(np.ones(n, bool)), crisis=part(crisis), no_crisis=part(~crisis),
                      cash_frac=float(o["cash_frac"].mean()), buys=float(o["buys"].mean()),
                      level_hits_per_path=(o["level_hits"] / n).round(3).tolist(),
                      by_depth=[dict(label=lab, **part((min_dd > lo) & (min_dd <= hi))) for lab, lo, hi in DEPTHS],
                      hist=np.histogram(np.clip(ratio, -0.2, 0.2), bins=40, range=(-0.2, 0.2))[0].tolist())
    worst = dict(crisis_share=float(crisis.mean()), min_dd_pct={q: float(np.percentile(min_dd, q)) for q in (5, 25, 50, 75, 95)})
    return res, worst


def validate():
    """1 trayectoria = historia real 2006-12 -> 2026-11: el motor vectorizado debe igualar backtest.run."""
    df = prepare().loc["2006-12-01":]
    fom = df["first_of_month"].values.copy(); fom[0] = True
    for k, p in MC_STRATS.items():
        s = VecStrat(p, 1)
        for i in range(len(df)):
            s.step(np.array([df["spy"].iat[i]]), np.array([df["dd"].iat[i]]), np.array([bool(df["ath"].iat[i])]),
                   np.array([df["cash_g"].iat[i]]), bool(fom[i]))
        v = float(s.value(df["spy"].iat[-1])[0]); ref = run(prepare(), p)["final"]
        print(f"validación {k}: vectorizado {v:,.2f}  backtest {ref:,.2f}  dif {v / ref - 1:+.6%}")


if __name__ == "__main__":
    validate()
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    result = {}
    for block in (252, 63, 504):
        out, min_dd, fan = simulate(N if block == 252 else N // 2, block=block)
        res, worst = summarize(out, min_dd, len(min_dd))
        result[str(block)] = dict(stats=res, market=worst, **({"fan": fan} if block == 252 else {}))
        print(f"\n== bloque medio {block} sesiones ==")
        for k, r in res.items():
            print(f"{k:36s} mediana ${r['pct'][50]:>9,.0f}  p5 ${r['pct'][5]:>8,.0f}  p95 ${r['pct'][95]:>9,.0f}  "
                  f"TIR {r['irr_median']:.2%}  gana a DCA {r['vs_dca']['beat']:.0%}  mediana {r['vs_dca']['median']:+.2%}  "
                  f"p5 {r['vs_dca']['p5']:+.2%}  crisis: {r['crisis']['beat']:.0%} {r['crisis']['median']:+.2%}  "
                  f"sin crisis: {r['no_crisis']['beat']:.0%} {r['no_crisis']['median']:+.2%}  efectivo {r['cash_frac']:.1%}  niveles {r['level_hits_per_path']}")
        print("mercado:", worst)
    result["validation_seed"] = 7; result["n"] = N; result["months"] = MONTHS
    json.dump(result, open("output/montecarlo.json", "w"))

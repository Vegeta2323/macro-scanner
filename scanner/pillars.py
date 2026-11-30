"""Cálculo de los seis pilares y la puntuación compuesta (escala −2 a +2).

Cada componente se normaliza con clip(x / escala) a [−1, 1]; el pilar es la media × 2.
Las escalas son puntos de partida razonables, no parámetros optimizados.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from .config import DATA, PILLAR_NAMES, REFUGIOS, SECTORES, WEIGHTS


def clip(x, scale=1.0):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return float(max(-1.0, min(1.0, x / scale)))


def mean(vals):
    v = [x for x in vals if x is not None]
    return float(np.mean(v)) if v else None


def last(s: pd.Series):
    s = s.dropna()
    return (float(s.iloc[-1]), s.index[-1]) if len(s) else (None, None)


def chg(s: pd.Series, days: int, pct=False):
    s = s.dropna()
    if len(s) < 2:
        return None
    now, t = s.iloc[-1], s.index[-1]
    prev = s.asof(t - timedelta(days=days))
    if prev is None or pd.isna(prev) or prev == 0:
        return None
    return float((now / prev - 1) * 100 if pct else now - prev)


def r(x, n=2):
    return None if x is None else round(float(x), n)


# --------------------------------------------------------------------------
def regimen(f: dict, px: pd.DataFrame) -> dict:
    g = {}
    if "ICSA" in f:
        s = f["ICSA"]
        g["Solicitudes desempleo (4s vs 13s)"] = clip(-(s.tail(4).mean() / s.tail(13).mean() - 1) * 100, 10)
    if "GDPNOW" in f:
        g["GDPNow"] = clip(last(f["GDPNOW"])[0] - 2.0, 1.5)
    if "INDPRO" in f:
        g["Producción industrial 3m"] = clip(chg(f["INDPRO"], 92, pct=True) * 4, 3)
    if "RSAFS" in f:
        g["Ventas minoristas 3m"] = clip(chg(f["RSAFS"], 92, pct=True) * 4 - 3, 4)
    if "UMCSENT" in f:
        g["Sentimiento consumidor Δ3m"] = clip(chg(f["UMCSENT"], 92), 5)
    if "SAHMREALTIME" in f:
        g["Regla de Sahm"] = clip(-(last(f["SAHMREALTIME"])[0] - 0.25), 0.25)
    if {"HG=F", "GC=F"} <= set(px.columns):
        cg = (px["HG=F"] / px["GC=F"]).dropna()
        g["Cobre/oro 12s"] = clip(chg(cg, 84, pct=True), 10)

    i = {}
    for sid, name in (("CPILFESL", "CPI subyacente (3m vs 12m)"), ("PCEPILFE", "PCE subyacente (3m vs 12m)")):
        if sid in f:
            s = f[sid].dropna()
            a3 = ((s.iloc[-1] / s.iloc[-4]) ** 4 - 1) * 100
            a12 = (s.iloc[-1] / s.iloc[-13] - 1) * 100
            i[name] = clip(a3 - a12, 0.5)
    if "T10YIE" in f:
        i["Breakeven 10a Δ8s"] = clip(chg(f["T10YIE"], 56), 0.15)
    if "T5YIFR" in f:
        i["5a5a Δ8s"] = clip(chg(f["T5YIFR"], 56), 0.15)
    if "DCOILWTICO" in f:
        i["Petróleo 12s"] = clip(chg(f["DCOILWTICO"], 84, pct=True), 15)

    gs, ins = mean(g.values()), mean(i.values())
    sig = lambda x: 1 / (1 + math.exp(-3 * (x or 0)))  # noqa: E731
    pg, pi = sig(gs), sig(ins)
    probs = {
        "Goldilocks (↑crec ↓infl)": pg * (1 - pi),
        "Sobrecalentamiento (↑crec ↑infl)": pg * pi,
        "Estanflación (↓crec ↑infl)": (1 - pg) * pi,
        "Desaceleración (↓crec ↓infl)": (1 - pg) * (1 - pi),
    }
    tabla = {  # (SPX, NDX) — tendencias históricas, ver skill macro-regime
        "Goldilocks (↑crec ↓infl)": (1.5, 2.0),
        "Sobrecalentamiento (↑crec ↑infl)": (0.5, -0.25),
        "Estanflación (↓crec ↑infl)": (-1.5, -1.75),
        "Desaceleración (↓crec ↓infl)": (-1.0, -0.5),
    }
    spx = sum(p * tabla[k][0] for k, p in probs.items())
    ndx = sum(p * tabla[k][1] for k, p in probs.items())
    orden = sorted(probs.items(), key=lambda kv: -kv[1])
    return {
        "SPX": spx, "NDX": ndx,
        "crecimiento": r(gs), "inflacion": r(ins),
        "cuadrante": orden[0][0], "probabilidades": {k: round(v * 100) for k, v in orden},
        "componentes": {"Crecimiento": {k: r(v) for k, v in g.items()},
                        "Inflación": {k: r(v) for k, v in i.items()}},
    }


# --------------------------------------------------------------------------
def net_liquidity(f: dict) -> pd.Series | None:
    if not {"WALCL", "WTREGEN", "RRPONTSYD"} <= set(f):
        return None
    w = f["WALCL"]
    tga = f["WTREGEN"].reindex(w.index, method="ffill")
    rrp = f["RRPONTSYD"].reindex(w.index, method="ffill").fillna(0) * 1000  # mm$ → millones
    return ((w - tga - rrp) / 1000).dropna()  # en miles de millones


def liquidez(f: dict, px: pd.DataFrame) -> dict:
    c, m = {}, {}
    nl = net_liquidity(f)
    if nl is not None:
        c["Liquidez neta Δ4s"] = clip(chg(nl, 28, pct=True), 2)
        m["Liquidez neta ($bn)"] = r(last(nl)[0], 0)
        m["Liquidez neta Δ4s (%)"] = r(chg(nl, 28, pct=True))
    for sid, name, scale, sign in (("DFII10", "Real 10a Δ4s", 0.25, -1), ("DTWEXBGS", "Dólar Δ4s", 2, -1),
                                   ("BAMLH0A0HYM2", "Spread HY Δ4s", 0.5, -1)):
        if sid in f:
            d = chg(f[sid], 28, pct=(sid == "DTWEXBGS"))
            c[name] = clip(sign * d, scale) if d is not None else None
            m[name] = r(d)
    if "^VIX" in px:
        v = px["^VIX"].dropna()
        c["VIX vs mediana 1a"] = clip(-(v.iloc[-1] - v.tail(252).median()), 5)
        m["VIX"] = r(v.iloc[-1])
    if "^MOVE" in px and px["^MOVE"].notna().any():
        mv = px["^MOVE"].dropna()
        c["MOVE vs mediana 1a"] = clip(-(mv.iloc[-1] - mv.tail(252).median()), 20)
        m["MOVE"] = r(mv.iloc[-1])
    if "NFCI" in f:
        c["NFCI"] = clip(-last(f["NFCI"])[0], 0.5)
        m["NFCI"] = r(last(f["NFCI"])[0])
    for sid in ("DFII10", "DGS10", "BAMLH0A0HYM2", "WRESBAL"):
        if sid in f:
            m[sid] = r(last(f[sid])[0])
    base = mean(c.values())
    ndx_vals = list(c.values()) + [c.get("Real 10a Δ4s")]  # el real pesa doble en NDX
    return {"SPX": None if base is None else base * 2,
            "NDX": None if base is None else mean(ndx_vals) * 2,
            "componentes": {k: r(v) for k, v in c.items()}, "metricas": m,
            "serie_liquidez": [[d.strftime("%Y-%m-%d"), r(v, 0)] for d, v in nl.tail(104).items()] if nl is not None else []}


# --------------------------------------------------------------------------
def _manual(name: str, max_age_days: int):
    p = DATA / "manual" / f"{name}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    try:
        age = (datetime.now() - datetime.fromisoformat(d["fecha"])).days
    except Exception:  # noqa: BLE001
        return None
    return d if age <= max_age_days else None


def politica(f: dict) -> dict:
    c, m = {}, {}
    if "DGS2" in f:
        d2 = chg(f["DGS2"], 28)
        c["Tesoro 2a Δ4s"] = clip(-d2, 0.25) if d2 is not None else None
        m["Tesoro 2a"] = r(last(f["DGS2"])[0])
        m["Tesoro 2a Δ4s (pb)"] = r(d2 * 100 if d2 is not None else None, 0)
    if {"DGS2", "DFF"} <= set(f):
        spread = last(f["DGS2"])[0] - last(f["DFF"])[0]
        c["2a − Fed funds (subidas descontadas)"] = clip(-spread, 0.5)
        m["Fed funds efectivo"] = r(last(f["DFF"])[0])
        m["2a − Fed funds (pb)"] = r(spread * 100, 0)
    tono = _manual("fed_tono", 45)
    if tono:
        c["Tono Fed (lectura Claude)"] = clip(-tono["tono"], 2)
        m["Tono Fed"] = tono
    base = mean(c.values())
    return {"SPX": None if base is None else base * 2 * 0.8, "NDX": None if base is None else base * 2,
            "componentes": {k: r(v) for k, v in c.items()}, "metricas": m}


def noticias() -> dict:
    d = _manual("noticias", 10)
    if not d:
        return {"SPX": None, "NDX": None, "nota": "Sin clasificación reciente: Claude debe clasificar los titulares (skill escaner-noticias)."}
    return {"SPX": d.get("SPX"), "NDX": d.get("NDX"), "narrativas": d.get("narrativas", []),
            "alertas": d.get("alertas", []), "fecha": d["fecha"], "fuentes": d.get("fuentes", [])}


# --------------------------------------------------------------------------
def flow_proxy(px: pd.Series, vol: pd.Series, n=20):
    """Presión compradora: Σ signo(retorno)·volumen$ / Σ volumen$ (últimas n sesiones). NO es flujo real de ETF."""
    ret = px.pct_change()
    dv = (px * vol).fillna(0)
    num = (np.sign(ret) * dv).tail(n).sum()
    den = dv.tail(n).sum()
    return float(num / den) if den else None


def flujos(px: pd.DataFrame, vol: pd.DataFrame, cot: pd.DataFrame) -> dict:
    out = {"componentes": {}, "metricas": {}}
    vix_term = None
    if {"^VIX", "^VIX3M"} <= set(px):
        vt = (px["^VIX"] / px["^VIX3M"]).dropna()
        if len(vt):
            vix_term = float(vt.iloc[-1])
            out["metricas"]["VIX/VIX3M"] = r(vix_term)
    for idx, etf, code in (("SPX", "SPY", "13874A"), ("NDX", "QQQ", "209742")):
        c = {}
        fp = flow_proxy(px[etf], vol[etf])
        c["Presión compradora 20d (proxy)"] = clip(fp, 0.3)
        out["metricas"][f"{etf} presión compradora 20d"] = r(fp)
        if not cot.empty:
            d = cot[cot.cftc_contract_market_code == code].sort_values("fecha")
            d3 = d[d.fecha >= d.fecha.max() - pd.Timedelta(days=3 * 365)]
            if len(d3) > 20:
                lev = d3.lev_net_oi
                pct = float((lev < lev.iloc[-1]).mean())
                extreme = (pct - 0.5) * 2
                c["Hedge funds (contrario)"] = -extreme if (pct > 0.8 or pct < 0.2) else -extreme * 0.3
                am_d = float(d3.am_net_oi.iloc[-1] - d3.am_net_oi.iloc[-5]) if len(d3) > 5 else None
                c["Asset managers Δ4s"] = clip(am_d, 0.02)
                out["metricas"][f"COT {code} fecha"] = d3.fecha.iloc[-1].strftime("%Y-%m-%d")
                out["metricas"][f"COT {etf}: hedge funds neto/OI"] = r(lev.iloc[-1], 3)
                out["metricas"][f"COT {etf}: hedge funds percentil 3a"] = r(pct * 100, 0)
                out["metricas"][f"COT {etf}: asset managers neto/OI"] = r(d3.am_net_oi.iloc[-1], 3)
                out["metricas"][f"COT {etf}: asset managers percentil 3a"] = r((d3.am_net_oi < d3.am_net_oi.iloc[-1]).mean() * 100, 0)
        if vix_term is not None:
            c["Estructura VIX (contrario)"] = 0.5 if vix_term > 1.0 else (-0.25 if vix_term < 0.85 else 0.0)
        base = mean(c.values())
        out[idx] = None if base is None else base * 2
        out["componentes"][idx] = {k: r(v) for k, v in c.items()}
    return out


# --------------------------------------------------------------------------
def rel(px, a, b, days=28):
    s = (px[a] / px[b]).dropna()
    return chg(s, days, pct=True)


def internos(px: pd.DataFrame) -> dict:
    out = {"componentes": {}, "metricas": {}}
    riskon_pairs = [("XLY", "XLP", 1), ("HYG", "IEF", 1), ("IWM", "SPY", 1), ("SMH", "SPY", 1),
                    ("XLU", "SPY", -1), ("GLD", "SPY", -1)]
    ro = {}
    for a, b, sgn in riskon_pairs:
        v = rel(px, a, b)
        ro[f"{a}/{b} 4s"] = v
    riskon = mean([clip(sgn * ro[f"{a}/{b} 4s"], 3) for a, b, sgn in riskon_pairs if ro[f"{a}/{b} 4s"] is not None])
    out["metricas"]["Ratios risk-on/off 4s (%)"] = {k: r(v) for k, v in ro.items()}
    for idx, etf, ew in (("SPX", "SPY", "RSP"), ("NDX", "QQQ", "QQEW")):
        p = px[etf].dropna()
        ma50, ma200 = p.tail(50).mean(), p.tail(200).mean()
        trend = mean([clip((p.iloc[-1] / ma50 - 1) * 100, 3), clip((p.iloc[-1] / ma200 - 1) * 100, 8)])
        breadth = clip(rel(px, ew, etf), 2) if ew in px and px[ew].notna().sum() > 60 else None
        c = {"Tendencia (vs MM50/MM200)": trend, f"Amplitud {ew}/{etf} 4s": breadth, "Risk-on/off": riskon}
        if idx == "NDX":
            c["Liderazgo SMH/QQQ 4s"] = clip(rel(px, "SMH", "QQQ"), 4)
            w = {"Tendencia (vs MM50/MM200)": .35, f"Amplitud {ew}/{etf} 4s": .2, "Risk-on/off": .25, "Liderazgo SMH/QQQ 4s": .2}
        else:
            w = {"Tendencia (vs MM50/MM200)": .35, f"Amplitud {ew}/{etf} 4s": .25, "Risk-on/off": .4}
        tot = sum(w[k] for k in c if c[k] is not None)
        out[idx] = 2 * sum(w[k] * c[k] for k in c if c[k] is not None) / tot if tot else None
        out["componentes"][idx] = {k: r(v) for k, v in c.items()}
        hi52 = p.tail(252).max()
        out["metricas"][etf] = {"precio": r(p.iloc[-1]), "vs MM50 %": r((p.iloc[-1] / ma50 - 1) * 100),
                                "vs MM200 %": r((p.iloc[-1] / ma200 - 1) * 100),
                                "desde máx. 52s %": r((p.iloc[-1] / hi52 - 1) * 100),
                                "ret 1s %": r(chg(p, 7, True)), "ret 4s %": r(chg(p, 28, True)),
                                "ret 12s %": r(chg(p, 84, True))}
    return out


def rotacion(px: pd.DataFrame, vol: pd.DataFrame) -> list[dict]:
    """Ranking de vehículos: fuerza relativa vs SPY (4s y 12s) + presión compradora."""
    rows = []
    names = {**SECTORES, **REFUGIOS, "QQQ": "Nasdaq 100", "RSP": "S&P equiponderado"}
    for t, n in names.items():
        if t not in px or px[t].dropna().empty:
            continue
        rows.append({"ticker": t, "nombre": n, "rel4s": rel(px, t, "SPY", 28), "rel12s": rel(px, t, "SPY", 84),
                     "presion": flow_proxy(px[t], vol[t])})
    df = pd.DataFrame(rows).dropna(subset=["rel4s", "rel12s"])
    z = lambda s: (s - s.mean()) / (s.std() or 1)  # noqa: E731
    df["score"] = 0.5 * z(df.rel4s) + 0.3 * z(df.rel12s) + 0.2 * z(df.presion.fillna(0))
    df = df.sort_values("score", ascending=False)
    return [{k: (r(v) if isinstance(v, float) else v) for k, v in row.items()} for row in df.to_dict("records")]


# --------------------------------------------------------------------------
def compuesto(pilares: dict) -> dict:
    out = {}
    for idx in ("SPX", "NDX"):
        vals = {k: pilares[k][idx] for k in WEIGHTS if pilares[k].get(idx) is not None}
        tot = sum(WEIGHTS[k] for k in vals)
        comp = sum(WEIGHTS[k] * v for k, v in vals.items()) / tot if tot else 0.0
        sign = np.sign(comp)
        conf = sum(1 for v in vals.values() if np.sign(v) == sign and abs(v) >= 0.1)
        sem = "🟢" if comp >= 0.75 else ("🔴" if comp <= -0.75 else "🟡")
        out[idx] = {"compuesta": r(comp), "confluencia": f"{conf}/{len(vals)}", "semaforo": sem,
                    "pilares": {PILLAR_NAMES[k]: r(v) for k, v in vals.items()},
                    "faltantes": [PILLAR_NAMES[k] for k in WEIGHTS if k not in vals]}
    return out

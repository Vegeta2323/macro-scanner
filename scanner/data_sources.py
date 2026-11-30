"""Recolectores de datos: FRED, Yahoo Finance, CFTC, titulares de noticias."""
from __future__ import annotations

import io
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta

import pandas as pd

from .config import CACHE, CFTC_CONTRACTS, CFTC_DATASET, FRED_SERIES, ALL_TICKERS, ROOT

UA = {"User-Agent": "macro-scanner/1.0"}


def _load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def _get(url: str, timeout: int = 40, retries: int = 3) -> bytes:
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"{url.split('?')[0]}: {last}")


# --------------------------------------------------------------------------
# FRED
# --------------------------------------------------------------------------
def fred_series(series_id: str, start: str) -> pd.Series:
    _load_env()
    key = os.environ.get("FRED_API_KEY")
    if key:
        url = ("https://api.stlouisfed.org/fred/series/observations?"
               + urllib.parse.urlencode({"series_id": series_id, "api_key": key,
                                         "file_type": "json", "observation_start": start}))
        obs = json.loads(_get(url))["observations"]
        s = pd.Series({o["date"]: o["value"] for o in obs})
    else:  # respaldo sin clave
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}&cosd={start}"
        df = pd.read_csv(io.BytesIO(_get(url)))
        s = pd.Series(df.iloc[:, 1].values, index=df.iloc[:, 0].values)
    s.index = pd.to_datetime(s.index)
    return pd.to_numeric(s.replace(".", None), errors="coerce").dropna().rename(series_id)


def fred_all(years: int = 5) -> tuple[dict[str, pd.Series], list[str]]:
    start = (date.today() - timedelta(days=365 * years)).isoformat()
    out, errors = {}, []
    for sid in FRED_SERIES:
        try:
            out[sid] = fred_series(sid, start)
        except Exception as e:  # noqa: BLE001
            errors.append(f"FRED {sid}: {e}")
    return out, errors


# --------------------------------------------------------------------------
# Yahoo Finance
# --------------------------------------------------------------------------
def prices(years: int = 3) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    import yfinance as yf
    import logging
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    df = yf.download(ALL_TICKERS, period=f"{years}y", auto_adjust=True,
                     progress=False, group_by="column", threads=True)
    close = df["Close"].dropna(how="all")
    vol = df["Volume"].reindex(close.index)
    missing = [t for t in ALL_TICKERS if t not in close or close[t].dropna().empty]
    # Elimina la última fila si la mayoría está vacía (día festivo o parcial)
    if close.iloc[-1].isna().mean() > 0.5:
        close, vol = close.iloc[:-1], vol.iloc[:-1]
    return close, vol, [f"Yahoo sin datos: {t}" for t in missing]


# --------------------------------------------------------------------------
# CFTC — Traders in Financial Futures
# --------------------------------------------------------------------------
def cftc_tff(years: int = 4) -> tuple[pd.DataFrame, list[str]]:
    since = (date.today() - timedelta(days=365 * years)).isoformat()
    codes = ",".join(f"'{c}'" for c in CFTC_CONTRACTS)
    q = {
        "$select": "cftc_contract_market_code,report_date_as_yyyy_mm_dd,"
                   "lev_money_positions_long,lev_money_positions_short,"
                   "asset_mgr_positions_long,asset_mgr_positions_short,open_interest_all",
        "$where": f"cftc_contract_market_code in({codes}) and report_date_as_yyyy_mm_dd >= '{since}'",
        "$order": "report_date_as_yyyy_mm_dd", "$limit": "5000",
    }
    url = f"https://publicreporting.cftc.gov/resource/{CFTC_DATASET}.json?" + urllib.parse.urlencode(q)
    try:
        rows = json.loads(_get(url))
    except Exception as e:  # noqa: BLE001
        return pd.DataFrame(), [f"CFTC: {e}"]
    df = pd.DataFrame(rows)
    df["fecha"] = pd.to_datetime(df.pop("report_date_as_yyyy_mm_dd"))
    for c in df.columns:
        if c not in ("fecha", "cftc_contract_market_code"):
            df[c] = pd.to_numeric(df[c])
    oi = df["open_interest_all"]
    df["lev_net_oi"] = (df.lev_money_positions_long - df.lev_money_positions_short) / oi
    df["am_net_oi"] = (df.asset_mgr_positions_long - df.asset_mgr_positions_short) / oi
    return df, []


# --------------------------------------------------------------------------
# Titulares (para clasificación por Claude en sesión)
# --------------------------------------------------------------------------
GDELT_QUERIES = {
    "Fed y tipos": '"Federal Reserve" (inflation OR "rate hike" OR "rate cut")',
    "IA y semiconductores": '(Nvidia OR semiconductor OR "AI capex" OR "data center")',
    "Empleo y recesión": '(recession OR layoffs OR "jobless claims")',
    "Comercio y aranceles": '(tariff OR "trade war" OR "export controls")',
    "Petróleo y geopolítica": '("oil price" OR OPEC OR "Strait of Hormuz")',
    "Crédito y estrés": '("private credit" OR "credit spreads" OR "bank stress")',
}


def gdelt(timespan: str = "1week") -> tuple[dict, list[str]]:
    out, errors = {}, []
    base = "https://api.gdeltproject.org/api/v2/doc/doc?"
    try:  # sondeo rápido: si GDELT no responde, no insistir
        _get(base + urllib.parse.urlencode({"query": "economy", "mode": "artlist", "maxrecords": 1,
                                            "timespan": "1d", "format": "json"}), timeout=20, retries=1)
    except Exception as e:  # noqa: BLE001
        return {}, [f"GDELT no disponible, se omite: {e}"]
    for tema, q in GDELT_QUERIES.items():
        item = {}
        for mode in ("timelinevolraw", "timelinetone"):
            try:
                url = base + urllib.parse.urlencode({"query": q + " sourcelang:english", "mode": mode,
                                                     "timespan": "3months", "format": "json"})
                item[mode] = json.loads(_get(url, retries=2))["timeline"][0]["data"]
            except Exception as e:  # noqa: BLE001
                errors.append(f"GDELT {tema} {mode}: {e}")
            time.sleep(6)
        try:
            url = base + urllib.parse.urlencode({"query": q + " sourcelang:english", "mode": "artlist",
                                                 "maxrecords": 25, "sort": "hybridrel",
                                                 "timespan": timespan, "format": "json"})
            item["articulos"] = [{"titulo": a["title"], "url": a["url"], "fuente": a["domain"],
                                  "fecha": a["seendate"]} for a in json.loads(_get(url, retries=2)).get("articles", [])]
        except Exception as e:  # noqa: BLE001
            errors.append(f"GDELT {tema} artlist: {e}")
        time.sleep(6)
        if item:
            out[tema] = item
    return out, errors


def yahoo_news(tickers=("SPY", "QQQ", "NVDA", "MSFT", "AAPL", "TLT", "GLD", "XLE")) -> tuple[list, list[str]]:
    import yfinance as yf
    news, errors, seen = [], [], set()
    for t in tickers:
        try:
            for n in yf.Ticker(t).news or []:
                c = n.get("content", n)
                title = c.get("title")
                if not title or title in seen:
                    continue
                seen.add(title)
                url = (c.get("canonicalUrl") or {}).get("url") or c.get("link")
                news.append({"titulo": title, "fuente": (c.get("provider") or {}).get("displayName", ""),
                             "fecha": c.get("pubDate", ""), "url": url, "ticker": t,
                             "resumen": (c.get("summary") or "")[:300]})
        except Exception as e:  # noqa: BLE001
            errors.append(f"Yahoo news {t}: {e}")
    return news, errors


def fed_press() -> tuple[list, list[str]]:
    import xml.etree.ElementTree as ET
    out = []
    try:
        root = ET.fromstring(_get("https://www.federalreserve.gov/feeds/press_all.xml"))
        for it in root.iter("item"):
            out.append({"titulo": it.findtext("title"), "url": it.findtext("link"),
                        "fecha": it.findtext("pubDate"), "fuente": "Federal Reserve"})
        return out[:20], []
    except Exception as e:  # noqa: BLE001
        return [], [f"Fed RSS: {e}"]

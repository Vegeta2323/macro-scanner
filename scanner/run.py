"""Punto de entrada del escáner.

Uso:
    python -m scanner.run semanal            # descarga datos, informe completo (md + pdf) y tablero
    python -m scanner.run diario             # descarga datos, solo alertas si hay cambios importantes
    python -m scanner.run semanal --cache    # reutiliza los datos descargados (tras clasificar noticias)
    python -m scanner.run semanal --sin-noticias   # omite la descarga de titulares
"""
from __future__ import annotations

import argparse
import json
import pickle
from datetime import date, datetime

import pandas as pd

from . import data_sources as ds
from . import pillars as P
from .config import CACHE, DATA, EVENTOS, REPORTS, ROOT
from .report import write_dashboard, write_markdown, write_pdf


def fetch(news: bool) -> dict:
    errors = []
    print("· FRED…", flush=True)
    fred, e = ds.fred_all(); errors += e
    print("· Yahoo Finance…", flush=True)
    close, vol, e = ds.prices(); errors += e
    print("· CFTC…", flush=True)
    cot, e = ds.cftc_tff(); errors += e
    titulares = {}
    if news:
        print("· Titulares (Fed, Yahoo, GDELT)…", flush=True)
        titulares["fed"], e = ds.fed_press(); errors += e
        titulares["yahoo"], e = ds.yahoo_news(); errors += e
        titulares["gdelt"], e = ds.gdelt(); errors += e
    return {"fred": fred, "close": close, "vol": vol, "cot": cot, "titulares": titulares,
            "errores": errors, "descargado": datetime.now().isoformat(timespec="minutes")}


def analyze(raw: dict) -> dict:
    f, px, vol, cot = raw["fred"], raw["close"], raw["vol"], raw["cot"]
    pil = {
        "regimen": P.regimen(f, px),
        "liquidez": P.liquidez(f, px),
        "politica": P.politica(f),
        "noticias": P.noticias(),
        "flujos": P.flujos(px, vol, cot),
        "internos": P.internos(px),
    }
    res = {
        "fecha": date.today().isoformat(),
        "datos_hasta": {"precios": px.index[-1].strftime("%Y-%m-%d"),
                        "fred": {k: v.index[-1].strftime("%Y-%m-%d") for k, v in f.items() if len(v)}},
        "descargado": raw["descargado"],
        "pilares": pil,
        "compuesto": P.compuesto(pil),
        "rotacion": P.rotacion(px, vol),
        "errores": raw["errores"],
    }
    res["alertas"] = alerts(res)
    res["eventos"] = [{"fecha": d, "evento": e} for d, e in EVENTOS if d >= res["fecha"]][:8]
    res["historia"] = history_series(px)
    return res


def history_series(px: pd.DataFrame) -> dict:
    out = {}
    for t in ("SPY", "QQQ"):
        s = px[t].dropna().tail(260)
        out[t] = [[d.strftime("%Y-%m-%d"), round(float(v), 2)] for d, v in s.items()]
    return out


def previous_scores() -> dict | None:
    p = DATA / "scores.csv"
    if not p.exists():
        return None
    df = pd.read_csv(p)
    df = df[df.fecha < date.today().isoformat()]
    return None if df.empty else df.iloc[-1].to_dict()


def alerts(res: dict) -> list[dict]:
    al = []
    prev = previous_scores()
    for idx in ("SPX", "NDX"):
        c = res["compuesto"][idx]
        if prev:
            if prev.get(f"{idx}_semaforo") != c["semaforo"]:
                al.append({"nivel": "alta", "texto": f"{idx}: el semáforo cambió de {prev.get(f'{idx}_semaforo')} a {c['semaforo']}."})
            d = c["compuesta"] - float(prev.get(f"{idx}_compuesta", 0))
            if abs(d) >= 0.5:
                al.append({"nivel": "alta", "texto": f"{idx}: la puntuación compuesta se movió {d:+.2f} desde {prev['fecha']}."})
        if c["faltantes"]:
            al.append({"nivel": "info", "texto": f"{idx}: pilares sin dato ({', '.join(c['faltantes'])}); el peso se redistribuyó."})
    fm = res["pilares"]["flujos"]["metricas"]
    for etf in ("SPY", "QQQ"):
        for who in ("hedge funds", "asset managers"):
            pct = fm.get(f"COT {etf}: {who} percentil 3a")
            if pct is not None and (pct >= 90 or pct <= 10):
                al.append({"nivel": "media", "texto": f"Posicionamiento extremo en futuros ({etf}): {who} en percentil {pct:.0f} de 3 años."})
    vt = fm.get("VIX/VIX3M")
    if vt and vt > 1:
        al.append({"nivel": "alta", "texto": f"VIX en backwardation (VIX/VIX3M = {vt}): estrés agudo; históricamente cerca de capitulaciones."})
    im = res["pilares"]["internos"]["metricas"]
    lm = res["pilares"]["liquidez"]["metricas"]
    spy = im.get("SPY", {})
    hy = lm.get("Spread HY Δ4s")
    rsp = res["pilares"]["internos"]["componentes"]["SPX"].get("Amplitud RSP/SPY 4s")
    if spy.get("desde máx. 52s %") is not None and spy["desde máx. 52s %"] > -3:
        if hy is not None and hy > 0.25:
            al.append({"nivel": "alta", "texto": f"Divergencia: SPY cerca de máximos pero el spread HY se amplió {hy*100:.0f} pb en 4 semanas."})
        if rsp is not None and rsp <= -0.5:
            al.append({"nivel": "media", "texto": "Divergencia: SPY cerca de máximos con amplitud débil (RSP rezagado frente a SPY)."})
    dr = lm.get("Real 10a Δ4s")
    if dr is not None and dr > 0.25:
        al.append({"nivel": "media", "texto": f"Rendimiento real 10a subió {dr*100:.0f} pb en 4 semanas: viento en contra histórico para NDX."})
    hoy = date.fromisoformat(res["fecha"])
    for d, e in EVENTOS:
        dd = (date.fromisoformat(d) - hoy).days
        if 0 <= dd <= 10:
            al.append({"nivel": "evento", "texto": f"En {dd} días ({d}): {e}."})
    for n in res["pilares"]["noticias"].get("alertas", []):
        al.append({"nivel": "media", "texto": f"Noticias: {n}"})
    return al


def save_scores(res: dict):
    row = {"fecha": res["fecha"]}
    for idx in ("SPX", "NDX"):
        c = res["compuesto"][idx]
        row[f"{idx}_compuesta"] = c["compuesta"]
        row[f"{idx}_semaforo"] = c["semaforo"]
        row[f"{idx}_confluencia"] = c["confluencia"]
        for k in P.WEIGHTS:
            v = res["pilares"][k].get(idx)
            row[f"{idx}_{k}"] = None if v is None else round(v, 2)
    row["cuadrante"] = res["pilares"]["regimen"]["cuadrante"]
    p = DATA / "scores.csv"
    df = pd.read_csv(p) if p.exists() else pd.DataFrame()
    df = df[df.get("fecha", pd.Series(dtype=str)) != res["fecha"]] if not df.empty else df
    pd.concat([df, pd.DataFrame([row])]).to_csv(p, index=False)


def actualizar_oro():
    """Regenera data/oro.json (estado de las estrategias de oro y dólar) antes de escribir el tablero."""
    import subprocess, sys
    r = subprocess.run([sys.executable, "estado_oro.py"], cwd=ROOT / "oro", capture_output=True, text=True)
    print("· Oro:", (r.stdout or r.stderr).strip().splitlines()[-1:] or "sin salida", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["semanal", "diario"], nargs="?", default="semanal")
    ap.add_argument("--cache", action="store_true", help="reutilizar la última descarga")
    ap.add_argument("--sin-noticias", action="store_true")
    a = ap.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    (DATA / "titulares").mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    cache = CACHE / "raw.pkl"
    if a.cache and cache.exists():
        raw = pickle.loads(cache.read_bytes())
    else:
        raw = fetch(news=not a.sin_noticias)
        cache.write_bytes(pickle.dumps(raw))
        if raw["titulares"]:
            (DATA / "titulares" / f"{date.today()}.json").write_text(
                json.dumps(raw["titulares"], ensure_ascii=False, indent=1))
    res = analyze(raw)
    (DATA / "latest.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    if a.modo == "semanal":
        md = write_markdown(res)
        pdf = write_pdf(md)
        save_scores(res)
        actualizar_oro()
        write_dashboard()
        print(f"Informe: {md}\nPDF: {pdf}")
    else:
        importantes = [x for x in res["alertas"] if x["nivel"] in ("alta", "media")]
        if importantes:
            (REPORTS / "alertas").mkdir(exist_ok=True)
            p = REPORTS / "alertas" / f"{res['fecha']}.md"
            p.write_text("# Alertas " + res["fecha"] + "\n\n" + "\n".join(f"- [{x['nivel']}] {x['texto']}" for x in importantes) + "\n")
            print(f"ALERTAS ({len(importantes)}): {p}")
        else:
            print("Sin cambios importantes.")
        actualizar_oro()
        write_dashboard()
    for idx in ("SPX", "NDX"):
        c = res["compuesto"][idx]
        print(f"{idx}: {c['semaforo']} {c['compuesta']:+.2f} (confluencia {c['confluencia']})")
    if res["errores"]:
        print("Avisos de datos:", *res["errores"], sep="\n  ")


if __name__ == "__main__":
    main()

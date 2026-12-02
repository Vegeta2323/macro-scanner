"""Salidas: informe Markdown, PDF y tablero web estático (site/index.html)."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pandas as pd

from .config import DATA, PILLAR_NAMES, REPORTS, ROOT, SITE

DISCLAIMER = "*Información con fines analíticos; no constituye recomendación de inversión. Las decisiones son del usuario.*"


def _fmt(v, suf="", signed=True):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "n/d"
    if isinstance(v, (int, float)):
        if abs(v) >= 100:
            return f"{v:,.0f}{suf}"
        return f"{v:+.2f}{suf}" if signed else f"{v:.2f}{suf}"
    return str(v)


def _comp_table(d: dict, signed=True) -> str:
    return "\n".join(f"| {k} | {_fmt(v, signed=signed)} |" for k, v in d.items())


def write_markdown(res: dict) -> Path:
    c, p = res["compuesto"], res["pilares"]
    rg, lq, po, nw, fl, it = (p[k] for k in ("regimen", "liquidez", "politica", "noticias", "flujos", "internos"))
    L = []
    a = L.append
    a(f"# Escáner Macro S&P 500 / Nasdaq 100: semana del {res['fecha']}\n")
    a(f"Precios al {res['datos_hasta']['precios']} · descargado {res['descargado']}\n")
    a("## Semáforo\n")
    a("| Índice | Señal | Compuesta (−2 a +2) | Confluencia | " + " | ".join(PILLAR_NAMES.values()) + " |")
    a("|---|---|---|---|" + "---|" * len(PILLAR_NAMES))
    for idx, name in (("SPX", "S&P 500 (SPY/VOO)"), ("NDX", "Nasdaq 100 (QQQ)")):
        x = c[idx]
        a(f"| {name} | {x['semaforo']} | {x['compuesta']:+.2f} | {x['confluencia']} | "
          + " | ".join(_fmt(x["pilares"].get(n)) for n in PILLAR_NAMES.values()) + " |")
    a("\nVerde ≥ +0,75 · Amarillo entre −0,75 y +0,75 · Rojo ≤ −0,75. Confluencia = pilares que apuntan en la misma dirección que la compuesta.\n")

    a("## Alertas\n")
    a("\n".join(f"- **[{x['nivel']}]** {x['texto']}" for x in res["alertas"]) or "- Sin alertas.")

    a("\n## 1. Régimen macro\n")
    a(f"**Cuadrante más probable: {rg['cuadrante']}** · crecimiento {_fmt(rg['crecimiento'])} · inflación {_fmt(rg['inflacion'])}\n")
    a("| Régimen | Probabilidad |\n|---|---|")
    a("\n".join(f"| {k} | {v}% |" for k, v in rg["probabilidades"].items()))
    for g, comps in rg["componentes"].items():
        a(f"\n**{g}** (componentes normalizados, −1 a +1)\n\n| Indicador | Valor |\n|---|---|\n{_comp_table(comps)}")

    a("\n## 2. Liquidez y condiciones financieras\n")
    a(f"Puntuación: SPX {_fmt(lq['SPX'])} · NDX {_fmt(lq['NDX'])} (el rendimiento real pesa doble en NDX)\n")
    a("| Métrica | Valor |\n|---|---|\n" + _comp_table(lq["metricas"], signed=False))
    a("\n| Componente | Normalizado |\n|---|---|\n" + _comp_table(lq["componentes"]))

    a("\n## 3. Política monetaria\n")
    a(f"Puntuación: SPX {_fmt(po['SPX'])} · NDX {_fmt(po['NDX'])}\n")
    a("| Métrica | Valor |\n|---|---|\n" + _comp_table({k: v for k, v in po["metricas"].items() if k != "Tono Fed"}, signed=False))
    if "Tono Fed" in po["metricas"]:
        t = po["metricas"]["Tono Fed"]
        a(f"\nTono Fed (lectura cualitativa del {t['fecha']}): {t['tono']:+} — {t.get('resumen', '')}")

    a("\n## 4. Noticias y narrativas\n")
    if nw.get("narrativas"):
        a(f"Clasificación del {nw['fecha']} · SPX {_fmt(nw['SPX'])} · NDX {_fmt(nw['NDX'])}\n")
        for n in nw["narrativas"]:
            a(f"- **{n.get('tema')}**: {n.get('lectura', '')} (impacto SPX {_fmt(n.get('SPX'))}, NDX {_fmt(n.get('NDX'))}; "
              f"novedad: {n.get('novedad', 'n/d')}; confirmado por mercado: {n.get('confirmado', 'n/d')})")
        if nw.get("fuentes"):
            a("\nFuentes: " + " · ".join(nw["fuentes"]))
    else:
        a(nw.get("nota", "Sin datos."))

    a("\n## 5. Flujos y posicionamiento\n")
    a(f"Puntuación: SPX {_fmt(fl['SPX'])} · NDX {_fmt(fl['NDX'])}\n")
    a("| Métrica | Valor |\n|---|---|\n" + _comp_table(fl["metricas"], signed=False))
    a("\n*La presión compradora es un proxy (signo del retorno × volumen en dólares, 20 sesiones), no el flujo real de creaciones y reembolsos del ETF.*")

    a("\n## 6. Internos y rotación\n")
    a(f"Puntuación: SPX {_fmt(it['SPX'])} · NDX {_fmt(it['NDX'])}\n")
    for etf in ("SPY", "QQQ"):
        a(f"**{etf}**: " + " · ".join(f"{k}: {_fmt(v)}" for k, v in it["metricas"][etf].items()))
        a("")
    a("| Ratio (4 semanas, %) | Cambio |\n|---|---|\n" + _comp_table(it["metricas"]["Ratios risk-on/off 4s (%)"]))

    a("\n## 7. Hacia dónde rota el dinero (fuerza relativa frente a SPY)\n")
    a("| # | Vehículo | Ticker | Rel. 4s % | Rel. 12s % | Presión compradora | Puntuación |\n|---|---|---|---|---|---|---|")
    for i, x in enumerate(res["rotacion"], 1):
        a(f"| {i} | {x['nombre']} | {x['ticker']} | {_fmt(x['rel4s'])} | {_fmt(x['rel12s'])} | {_fmt(x['presion'])} | {_fmt(x['score'])} |")

    a("\n## 8. Calendario\n")
    a("\n".join(f"- {e['fecha']}: {e['evento']}" for e in res["eventos"]) or "- Sin eventos cargados.")
    a("\n*Fechas estimadas: verificar con los calendarios oficiales.*")

    if res["errores"]:
        a("\n## Avisos de datos\n")
        a("\n".join(f"- {e}" for e in res["errores"]))
    a("\n## Fuentes\nFRED (St. Louis Fed), Yahoo Finance, CFTC Traders in Financial Futures, Federal Reserve, GDELT. "
      "Metodología: skills en `.claude/skills/` y `docs/investigacion_escaner.md`.\n")
    a("---\n" + DISCLAIMER)
    path = REPORTS / f"{res['fecha']}.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


PDF_CSS = """
body{font-family:'DejaVu Sans',Arial,sans-serif;font-size:9.5pt;line-height:1.45;color:#16202c}
h1{font-size:17pt;color:#123a5c;border-bottom:3px solid #123a5c;padding-bottom:5px;margin-top:0}
h2{font-size:12.5pt;color:#123a5c;margin-top:18px;border-bottom:1px solid #c8d3df;padding-bottom:2px;page-break-after:avoid}
table{border-collapse:collapse;width:100%;margin:6px 0 10px;font-size:8.3pt;page-break-inside:avoid}
th{background:#123a5c;color:#fff;text-align:left;padding:4px 5px}
td{border-bottom:1px solid #dde4ec;padding:3px 5px}
tr:nth-child(even) td{background:#f3f6f9}
em{color:#4a5668}
"""


def write_pdf(md_path: Path) -> Path | None:
    import markdown
    html = markdown.markdown(md_path.read_text(encoding="utf-8"), extensions=["tables"])
    hp = md_path.with_suffix(".html")
    hp.write_text(f"<!doctype html><html lang='es'><head><meta charset='utf-8'><style>{PDF_CSS}</style></head><body>{html}</body></html>",
                  encoding="utf-8")
    pdf = md_path.with_suffix(".pdf")
    js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{hp}');await p.pdf({{path:'{pdf}',format:'A4',printBackground:true,displayHeaderFooter:true,
headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:7px;width:100%;text-align:center;color:#888">Escáner Macro SPX/NDX · pág. <span class=pageNumber></span>/<span class=totalPages></span></div>',
margin:{{top:'14mm',bottom:'14mm',left:'12mm',right:'12mm'}}}});await b.close();}})()"""
    try:
        subprocess.run(["node", "-e", js], check=True, capture_output=True, timeout=120)
    except Exception as e:  # noqa: BLE001
        print("PDF no generado:", e)
        return None
    finally:
        hp.unlink(missing_ok=True)
    return pdf


def write_dashboard() -> Path:
    latest = json.loads((DATA / "latest.json").read_text())
    hist = []
    sp = DATA / "scores.csv"
    if sp.exists():
        df = pd.read_csv(sp)
        hist = df[["fecha", "SPX_compuesta", "NDX_compuesta"]].to_dict("records")
    oro = None
    op = DATA / "oro.json"
    if op.exists():
        oro = json.loads(op.read_text(encoding="utf-8"))
    payload = json.dumps({"r": latest, "hist": hist, "oro": oro}, ensure_ascii=False, default=str).replace("</", "<\\/")
    tpl = (ROOT / "scanner" / "dashboard_template.html").read_text(encoding="utf-8")
    SITE.mkdir(exist_ok=True)
    out = SITE / "index.html"
    out.write_text(tpl.replace("/*__DATA__*/null", payload), encoding="utf-8")
    return out

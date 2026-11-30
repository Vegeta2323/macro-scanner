# Escáner Macro S&P 500 / Nasdaq 100

Escáner de noticias anticipadas, régimen macro, liquidez, política monetaria, flujos y posicionamiento para detectar hacia dónde rota el dinero institucional y cómo afecta a SPY/VOO/QQQ (horizonte swing de 1 a 6 semanas).

*Solo información; no constituye recomendación de inversión.*

## Uso

```bash
pip install -r requirements.txt
```

```bash
python -m scanner.run semanal
```

```bash
python -m scanner.run diario
```

- `semanal`: descarga los datos y genera `reports/AAAA-MM-DD.md`, su PDF, `data/scores.csv` (historial) y el tablero `site/index.html`.
- `diario`: escribe `reports/alertas/AAAA-MM-DD.md` solo si hay alertas importantes, y actualiza el tablero.
- `--cache`: reutiliza la última descarga (por ejemplo, después de clasificar noticias). `--sin-noticias`: omite los titulares.

La clave de FRED se lee de la variable `FRED_API_KEY` (o de un `.env` local, ignorado por git). Sin clave se usa el CSV público de FRED.

## Flujo del informe semanal (con Claude)

1. `python -m scanner.run semanal --sin-noticias` (datos cuantitativos).
2. Claude busca y clasifica las noticias de la semana (skill `escaner-noticias`) y escribe `data/manual/noticias.json`. También lee el tono de la Fed (skill `fed-politica-monetaria`) y escribe `data/manual/fed_tono.json`.
3. `python -m scanner.run semanal --cache` incorpora ambos pilares y regenera el informe, el PDF y el tablero.
4. Commit y push: el workflow `.github/workflows/pages.yml` publica `site/` en GitHub Pages.

## Estructura

| Ruta | Contenido |
|---|---|
| `scanner/config.py` | Series FRED, tickers, pesos y calendario de eventos |
| `scanner/data_sources.py` | Recolectores: FRED, Yahoo Finance, CFTC, Fed RSS, GDELT |
| `scanner/pillars.py` | Puntuación de los 6 pilares (−2 a +2), compuesta, confluencia y rotación |
| `scanner/run.py` | Punto de entrada y alertas |
| `scanner/report.py`, `dashboard_template.html` | Informe Markdown/PDF y tablero web |
| `data/manual/` | Lecturas cualitativas de Claude (noticias y tono de la Fed) |
| `.claude/skills/` | Metodología de análisis macro |
| `docs/` | Investigación base |

## Limitaciones conocidas

- La "presión compradora" es un proxy por volumen, no el flujo real de creaciones y reembolsos de ETF.
- No hay revisiones de beneficios (no existe una fuente gratuita fiable); se revisan a mano en FactSet Earnings Insight.
- Las escalas de normalización son razonables pero no están optimizadas ni probadas con backtest.
- El calendario de eventos en `config.py` es estimado y hay que mantenerlo.
- GDELT corta las conexiones desde el entorno en la nube; los titulares se cubren con la búsqueda web de Claude.

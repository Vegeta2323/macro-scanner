---
name: informe-macro
description: Orquestador del escáner. Genera el informe macro semanal (o bajo demanda) para el S&P 500 y el Nasdaq 100 combinando las skills macro-regime, liquidez-condiciones, fed-politica-monetaria, escaner-noticias, flujos-posicionamiento e internos-mercado en una puntuación de confluencia con alertas. Úsala cuando el usuario pida "el informe", "el escaneo", "cómo está el mercado", "qué dicen las señales" o una visión macro completa.
---

# Informe macro: SPX y NDX (horizonte swing de 1 a 6 semanas)

## Reglas generales
- **Solo información.** No digas "compra" o "vende". Usa frases como "las señales apuntan a…", "históricamente este entorno ha favorecido…". El usuario decide.
- Cada dato lleva **fuente y fecha**. Si falta, se escribe "n/d", nunca se inventa.
- Lo que venga de comentarios o boletines se marca **(por verificar)**.
- Idioma: español.

## Pasos
1. **Datos cuantitativos:** `python -m scanner.run semanal --sin-noticias` (o `diario`). Lee `data/latest.json` y revisa `errores`.
1b. **Pilares cualitativos (los haces tú):**
   - Noticias: busca con WebSearch las noticias de la semana (mercado, Fed, IA y semiconductores, crédito, comercio, petróleo), clasifícalas con la skill `escaner-noticias` y escribe `data/manual/noticias.json` con `fecha`, `SPX`, `NDX` (de −2 a +2), `narrativas` (tema, lectura, SPX, NDX, novedad, confirmado), `alertas` y `fuentes` (URLs).
   - Fed: lee los comunicados, minutas y discursos recientes con la skill `fed-politica-monetaria` y escribe `data/manual/fed_tono.json` con `fecha`, `tono` (−2 paloma a +2 halcón) y `resumen` con fuentes.
   - Después: `python -m scanner.run semanal --cache`.
   - Actualiza `EVENTOS` en `scanner/config.py` si el calendario está desfasado.
2. Ejecuta mentalmente cada skill y obtén su puntuación de −2 a +2 por índice:
   | Pilar | Skill | Peso swing |
   |---|---|---|
   | Régimen macro | macro-regime | 0,15 |
   | Liquidez y condiciones | liquidez-condiciones | 0,20 |
   | Política monetaria | fed-politica-monetaria | 0,15 |
   | Noticias y narrativas | escaner-noticias | 0,15 |
   | Flujos y posicionamiento | flujos-posicionamiento | 0,15 |
   | Internos del mercado | internos-mercado | 0,20 |
3. **Puntuación compuesta** = Σ peso × puntuación (rango −2 a +2).
4. **Confluencia** = número de pilares con el mismo signo que la compuesta.
   - 5-6 de 6: señal de alta convicción.
   - 3-4 de 6: mixta.
   - ≤ 2: sin señal clara. Hay que destacar las divergencias.
5. **Semáforo por índice:** 🟢 ≥ +0,75 | 🟡 entre −0,75 y +0,75 | 🔴 ≤ −0,75.
6. **Alertas** (siempre se listan):
   - Divergencias entre precio y crédito o amplitud.
   - Posicionamiento extremo.
   - Narrativa emergente acelerando.
   - Evento de alto impacto en los próximos 10 días (FOMC, CPI, NFP, resultados de NVDA o de la Mag7, vencimiento trimestral de opciones).
7. **Escenarios:** base, alcista y bajista, cada uno con su probabilidad aproximada y los **disparadores observables** que confirmarían cada uno.

## Plantilla
```
# Escáner Macro SPX / NDX — semana del <fecha>

## Resumen (3 líneas)
## Semáforo
| Índice | Compuesta | Confluencia | Señal | Δ vs semana anterior |
| S&P 500 (SPY/VOO) | | | | |
| Nasdaq 100 (QQQ) | | | | |

## 1. Régimen macro            (salida de macro-regime)
## 2. Liquidez y condiciones   (salida de liquidez-condiciones)
## 3. Política monetaria       (salida de fed-politica-monetaria)
## 4. Narrativas y noticias    (salida de escaner-noticias)
## 5. Flujos y posicionamiento (salida de flujos-posicionamiento)
## 6. Internos y rotación      (salida de internos-mercado)
## 7. Hacia dónde rota el dinero: ranking de vehículos (tecnología, defensivas, energía, bonos cortos/largos, oro, dólar, cash)
## 8. Alertas
## 9. Escenarios y disparadores
## 10. Calendario próximas 2-6 semanas
## Fuentes y fechas de los datos
---
*Información con fines analíticos; no constituye recomendación de inversión.*
```

## Formatos de entrega
- Markdown en `reports/AAAA-MM-DD.md`.
- PDF: convertir con Playwright/Chromium (ver la skill de PDF).
- Tablero web: actualizar los datos del tablero si existe.
- Guardar el histórico de puntuaciones en `data/scores.csv` para calcular el Δ semanal y, más adelante, hacer *backtest*.

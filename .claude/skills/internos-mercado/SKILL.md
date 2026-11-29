---
name: internos-mercado
description: Analiza los internos del mercado del S&P 500 y el Nasdaq 100: amplitud, concentración (Mag7), ratios de rotación sectorial e intermercado, tendencia y momentum relativo, y revisiones de beneficios. Detecta si el dinero rota hacia sectores defensivos o cíclicos y si el rally está sano o es estrecho. Úsala para preguntas sobre rotación sectorial, amplitud, liderazgo o salud de la tendencia.
---

# Internos del mercado y rotación

## 1. Tendencia de los índices
- SPY y QQQ: precio frente a la media móvil de 50 y de 200 días, pendiente de la de 50, distancia a la de 200 en %.
- Retorno a 1, 4 y 12 semanas, y volatilidad realizada a 20 días.

## 2. Amplitud (¿participa el mercado?)
- **RSP/SPY** (equiponderado frente a ponderado por capitalización): si cae, el liderazgo es estrecho.
- % de acciones del S&P 500 por encima de su media de 50 y 200 días (calculable con yfinance sobre los componentes).
- Línea avance/descenso, nuevos máximos y mínimos.
- **Divergencia clásica:** índice en máximos con amplitud cayendo es una alerta.

## 3. Concentración y liderazgo
- Peso y retorno de la Mag7 (AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA) y de AVGO frente al resto.
- QQQ frente a QQEW (Nasdaq equiponderado).
- Semiconductores **SMH/QQQ**: es la "vanguardia" del ciclo de IA. Si se debilita, suele anticipar al NDX.

## 4. Ratios de rotación (risk-on ↔ risk-off)
| Ratio | Si sube indica |
|---|---|
| XLY/XLP | Apetito cíclico (risk-on) |
| SMH/SPY | Liderazgo tecnológico o de IA |
| IWM/SPY | Amplitud, crédito doméstico sano |
| HYG/IEF | Apetito por crédito |
| XLF/SPY | Pendiente de la curva y ciclo |
| XLE/SPY | Inflación o shock de petróleo |
| XLU/SPY, XLV/SPY, XLP/SPY | **Defensivos**: el dinero se protege |
| GLD/SPY, TLT/SPY | Huida a refugio |
| QQQ/SPY | Growth frente al mercado, sensible a los rendimientos reales |
| Cobre/oro | Expectativas de crecimiento |

Para cada ratio calcula el momentum relativo a 4 y 12 semanas, el *z-score* y si está por encima o por debajo de su media de 50 días. **Ranking de sectores** por momentum relativo: el momentum sectorial está documentado en la literatura académica.

## 5. Beneficios
- Revisiones de BPA forward del SPX y del NDX (dirección a 4 semanas). Fuentes: FactSet Earnings Insight (semanal, gratis), LSEG.
- Temporada de resultados: % de sorpresas positivas y reacción del precio (si sube con buenas cifras o cae con buenas cifras).
- *Guidance* y capex de los hiperescaladores (MSFT, GOOGL, AMZN, META): son el motor de la narrativa de IA.

## Puntuación (−2 a +2 por índice)
Tendencia (0,35) + amplitud (0,25) + rotación risk-on/off (0,25) + revisiones (0,15).

## Salida esperada
```
TENDENCIA: SPY .. (vs 50/200d), QQQ ..
AMPLITUD: RSP/SPY .., %>200d .., divergencias: ...
LIDERAZGO: Mag7 .., SMH/QQQ ..
ROTACIÓN: top 3 / bottom 3 sectores 4s; lectura risk-on/off: ...
BENEFICIOS: revisiones ..
PUNTUACIÓN: SPX <..>, NDX <..>
```

# Estrategias de alto porcentaje de aciertos en 10 pares de divisas y el oro

*2 de diciembre de 2026. Estadística histórica, no una recomendación. El usuario decide.*

## Qué se probó
- **Datos:** velas diarias de Yahoo de 2004-2026 (AUDUSD desde 2006) de EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, USDCHF, NZDUSD, EURJPY, GBPJPY, EURGBP y oro (GC=F).
- **Costes:** EURUSD, USDJPY y oro, los reales de LiteFinance. Resto de pares: spread y comisión de 1,5 pips y swap del 1 % anual en ambos sentidos (supuesto).
- **Familias de alto acierto:**
  - Compras tras caídas bruscas de 2-3 días: RSI(2) < 5 o < 10, o caída del 2 % desde el máximo de 20 días.
  - Ventas tras subidas bruscas: RSI(2) > 95 o > 90, o subida del 2 % desde el mínimo de 20 días.
  - Filtros de tendencia (media de 200 días). Stops de 1,5, 2 y 3 ATR.
  - Salidas rápidas: al cruzar la media de 5 días, u objetivos de 1R, 1,5R y 2R.
- **Variantes y validación:** 3.564 variantes (`grid_alto_acierto.py` → `resultados/grid_alto_acierto.csv`). Periodos A (hasta 2012), B (2013-2018) y C (2019-2026).

## Resultados
1. **Hay combinaciones que aciertan el 65-70 % de las veces y ganan en los tres periodos**, siempre con el mismo patrón: comprar caídas bruscas en tendencia alcista y vender subidas bruscas en tendencia bajista, con salida rápida. Por ejemplo:
   - EURJPY compra (RSI(2) < 5 sobre la media de 200): acierto 69-71 %.
   - USDJPY compra: 68 %.
   - EURUSD venta (RSI(2) > 95 bajo la media de 200): 69 %.
   - GBPUSD venta: 68 %.
2. **Pero ganan muy poco por operación.** La ganadora media es de +0,33 R y la perdedora de −0,45 R. Se acierta más, pero cada pérdida es mayor que cada ganancia.
3. **Al aplicar una misma regla a los 11 mercados** (sin elegir la mejor variante de cada uno; `regla_unica.py`), la ventaja casi desaparece:

| Regla única, 11 mercados | Acierto | R medio por operación | Mercados que ganan en A, B y C | Cartera al 0,5 % | Años negativos |
|---|---|---|---|---|---|
| Salida al cruzar la media de 5 días | 60,6 % | +0,024 | 1 de 11 | +0,7 % anual | 9 de 21 |
| Objetivo 1R | 49,7 % | 0,000 | 1 de 11 | −0,1 % anual | 8 de 21 |
| Solo compras | 61,3 % | +0,033 | 3 de 11 | — | — |
| Solo ventas | 59,9 % | +0,015 | 3 de 11 | — | — |

4. **Cesta de los 6 casos más consistentes** (EURJPY, USDJPY y AUDUSD compras; EURUSD, GBPUSD y GBPJPY ventas; elegidos mirando los resultados, por tanto optimista):
   - 68 % de acierto, +0,083 R por operación, 18 operaciones al año.
   - **+0,7 % anual al 0,5 % de riesgo (+1,4 % al 1 %)**, peor caída de −2,3 %, 7 años negativos de 21.

## Comparación con lo que ya funciona en la demo
| Sistema | Acierto | Ganancia media por operación | Rentabilidad anual del backtest |
|---|---|---|---|
| Cesta de alto acierto (0,5-1 %) | 68 % | +0,08 R | +0,7-1,4 % |
| Robot diario D/E/G/S/J/U (2 %) | 38-50 % | +0,5 a +0,8 R | ~16-21 % (con costes reales; caídas de −27 a −33 %) |
| Robot intradía FXIntra v1.10 (0,25 %) | ~41 % | +0,12 R | ~4,5 % |

**Conclusión:** subir el porcentaje de aciertos es fácil, pero **no da más beneficio**. Las estrategias que aciertan mucho ganan poco en cada acierto y pierden más en cada fallo. Las que ganan más son las de acierto bajo y ganadoras grandes. Si se valora la comodidad de acertar más, la cesta de alto acierto es casi neutra: protege, pero apenas rinde.

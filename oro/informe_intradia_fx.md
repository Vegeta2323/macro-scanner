# Intradía y scalping en EURUSD y USDJPY (compras y ventas en corto, objetivo ≥ 1:3)

*1 de diciembre de 2026. Información y estadística histórica, no una recomendación de inversión. El usuario decide.*

## Datos y supuestos
- **Velas de 1 hora** de Yahoo Finance (EURUSD=X, USDJPY=X), de feb-2024 a dic-2026 (~17.000 por par). Se eligió con feb-2024 a jul-2025 y se comprobó con **ago-2025 a dic-2026**, fuera de muestra.
- **Velas de 15 y 5 minutos:** solo 60 días (sep-dic 2026), porque Yahoo no da más y Dukascopy, HistData y Stooq están bloqueados desde este entorno. Sirven solo como comprobación.
- **Costes:** 0,7 pips por operación completa (spread ECN de ~0-0,2 pips más comisión de unos 5 $ por lote; la del oro se midió en 0,05 $ por 0,01 lote). Estrés: 1,5 pips. Swap real de LiteFinance si la operación pasa la noche.
- **Reglas comunes:** señal al cierre de la vela y entrada en la apertura de la siguiente. Stop de k·ATR(14). **Objetivo de 3R, 4R o 5R** (mínimo 1:3, lo que pide el usuario). Si stop y objetivo caben en la misma vela, se supone el stop. Modo "día": cierra todo a las 20:00 UTC, sin swap.
- **Rejilla:** 7.776 variantes (`grid_scalp.py` → `resultados/grid_scalp_1h.csv`). Seis familias (rupturas de 20 y 55 velas, RSI(2), rango de apertura de Londres, bandas de Bollinger, rebote a la EMA20), compra, venta o ambas, filtros de tendencia y de horario (07-16 UTC), tres stops, tres objetivos, tres plazos y dos modos.

## Qué funciona y qué no (porcentaje de variantes positivas dentro y fuera de muestra)
| Familia | EURUSD | USDJPY |
|---|---|---|
| **Venta en corto de rebotes a la EMA20 en tendencia bajista** | **100 %** | 0 % |
| Compra de rebotes en tendencia alcista | 0 % | 0-52 % |
| **Compra de rupturas de máximos (20 y 55 velas)** | 0-72 % | **48-91 %** |
| Venta en corto de rupturas de mínimos | 0 % | 0-6 % |
| **Compra en la ruptura de la apertura de Londres** | 11-41 % | **48-76 %** |
| RSI(2), compra o venta | 0-52 % | 0-13 % |
| Bandas de Bollinger | 0 % | 0-2 % |

- **En EURUSD la ventaja está en vender en corto** dentro de tendencias bajistas.
- **En USDJPY la ventaja está en comprar.** Vender en corto el USDJPY perdió casi siempre: el dólar se ha fortalecido frente al yen en estos años, así que es una ventaja que depende de ese régimen.
- **El scalping de 5 minutos no funciona:** las tres estrategias quedan en +0,11, −0,01 y −0,02 R por operación (60 días). Con stops de 2-3 pips, los 0,7 pips de coste se comen la ventaja. En **15 minutos** salen +0,38, +0,15 y +0,28 R, pero con solo 40-68 operaciones.

## Estrategias elegidas (centro de la zona estable, velas de 1 hora, cierre el mismo día)
| | EV · EURUSD VENTA | JC · USDJPY COMPRA | JO · USDJPY COMPRA |
|---|---|---|---|
| Entrada | Tendencia bajista (EMA50 < EMA200 y precio bajo la EMA200 bajista), la vela toca la EMA20 y cierra por debajo, bajista, entre 07 y 16 UTC | Cierre por encima del máximo de las 55 velas anteriores, entre 07 y 16 UTC | Cierre por encima del máximo de 07-08 UTC, entre 08 y 11 UTC |
| Stop / objetivo | 1,5 ATR / **4R** | 1,5 ATR / **4R** | 2 ATR / **4R** |
| Salida | Stop, objetivo o 20:00 UTC | Igual | Igual |
| Operaciones al año | 98 | 67 | 128 |
| Acierto | 45 % | 49 % | 50 % |
| Llega al objetivo 4R | 8 % | 5 % | 2 % |
| Ganadora / perdedora media | +1,69 R / −0,97 R | +1,32 R / −0,83 R | +1,11 R / −0,79 R |
| **R medio** (dentro / fuera de muestra) | **+0,23** (0,20 / 0,26) | **+0,23** (0,17 / 0,28) | **+0,17** (0,14 / 0,20) |
| R medio con costes ×2 | +0,17 | +0,19 | +0,15 |
| R al año | 22 | 15 | 22 |
| Peor racha de pérdidas | 5 | 6 | 8 |
| Trimestres negativos (de 12) | 1 | 3 | 2 |

**Importante sobre el 1:4:** el objetivo de 4R se alcanza pocas veces (2-8 %). La mayoría de las operaciones ganadoras se cierran a las 20:00 UTC con +1 a +2 R. La relación media real entre ganancia y pérdida es de 1,4:1 a 1,7:1, con un 45-50 % de acierto. El objetivo de 4R sirve para no cortar los días de mucho recorrido.

## Monte Carlo (10.000 años simulados remuestreando meses completos, que conservan las rachas reales)
| Cartera | Riesgo por operación | Rentabilidad anual (mediana) | Peor 5 % de los años | Prob. de perder en un año | Peor caída (mediana / peor 5 %) | Prob. de caída > 10 % |
|---|---|---|---|---|---|---|
| EV | 0,5 % | 11,8 % | +2,5 % | 1,6 % | −3,9 % / −6,1 % | 0 % |
| EV + JC | 0,5 % | 19,1 % | +4,0 % | 1,4 % | −4,5 % / −7,3 % | 0,5 % |
| **EV + JC + JO** | **0,25 %** | **15,1 %** | **+4,0 %** | **0,9 %** | **−3,2 % / −5,0 %** | **0 %** |
| EV + JC + JO | 0,5 % | 32,4 % | +7,8 % | 1,0 % | −6,2 % / −9,8 % | 4,3 % |
| EV + JC + JO | 1 % | 71,5 % | +14,2 % | 1,2 % | −12,2 % / −19,0 % | 76 % |

Los meses negativos son entre el 27 % y el 35 %.

## Lotes (con el ATR de 1 hora de las últimas semanas)
| | Stop | Riesgo con 0,01 lote | En una cuenta de 500 USD | Lote en 10.000 USD al 0,5 % |
|---|---|---|---|---|
| EURUSD (EV) | ~15 pips | ~1,5 $ | 0,30 % | 0,34 |
| USDJPY (JC) | ~23 pips | ~1,5 $ | 0,29 % | 0,34 |
| USDJPY (JO) | ~31 pips | ~1,9 $ | 0,39 % | 0,26 |

→ A diferencia del oro, **estas estrategias sí caben en una cuenta de 500 USD** con el lote mínimo, arriesgando un 0,3-0,4 % por operación.

## Advertencias
1. **Solo 2,8 años de datos de 1 hora**, y de Yahoo, no de LiteFinance. Hay que validarlo con el historial de MT4 (probador de estrategias) y en demo.
2. Se eligieron entre 7.776 variantes. Las familias elegidas son robustas (la mayoría de sus variantes gana en ambos periodos), pero lo esperable en real es **menos**: como referencia prudente, la mitad de lo simulado.
3. JC y JO dependen de que el dólar siga fuerte frente al yen. Si el régimen cambia (por ejemplo, si el Banco de Japón sube tipos con fuerza), pueden dejar de funcionar.
4. JC y JO se solapan: son compras de USDJPY en momentos parecidos.
5. Hora: las entradas son de 07 a 16 UTC (de 02:00 a 11:00 en Bogotá) y el cierre a las 20:00 UTC (15:00 en Bogotá). En MT4 (UTC+2) son las 09:00-18:00 y el cierre a las 22:00. El robot lo haría solo.

Archivos: `scalp.py` (motor), `grid_scalp.py`, `scalp_candidatos.py`, `scalp_mc_bloques.py`; resultados en `resultados/grid_scalp_1h.csv`, `montecarlo_scalp.csv`, `montecarlo_scalp_bloques.csv`, `operaciones_scalp_*.csv`.

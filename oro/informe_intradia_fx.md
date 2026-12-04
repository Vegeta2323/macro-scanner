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


---
## ACTUALIZACIÓN (1-12-2026): validación con 22 años de datos de MT4 — las conclusiones anteriores quedan corregidas
Datos: velas de 1 hora de EURUSD y USDJPY exportadas desde el MT4 de LiteFinance (historial de MetaQuotes, 2005-2026), hora del servidor UTC+2/+3 convertida a UTC y validada frente a Yahoo (error de 3 bps en EURUSD y 0,4 bps en USDJPY). Periodos: A 2005-2012, B 2013-2018, C 2019-2026. Una variante solo cuenta como robusta si gana en los tres. Rejilla de 7.776 variantes (`grid_scalp2.py`, `analiza_scalp2.py`, `scalp_final.py`).

**1. La estrategia EV (venta en corto de EURUSD en rebotes a la EMA20) queda descartada.** Con 2,8 años parecía la más robusta (100 % de variantes positivas); con 22 años rinde −0,03 R por operación y 0 de sus variantes ganan en los tres periodos. Su resultado venía del descenso del euro en 2024-2026. Se retira.
**2. El scalping de 5 y 15 minutos no aguanta:** en 15 minutos (8 años) las candidatas dan entre −0,08 y +0,09 R por operación.
**3. Lo que sobrevive es poco y modesto:** compras de USDJPY en rupturas de 1 hora (y la venta en corto de EURUSD en la ruptura de la apertura de Londres, que se debilita con los años: A +0,10, B +0,05, C +0,02).

| 22 años, 1 hora, coste 0,7 pips | JO · compra USDJPY, ruptura de la apertura de Londres | JD · compra USDJPY, máx. 20 velas | JM · compra USDJPY, máx. 55 velas, 07-16 UTC | EO · venta EURUSD, ruptura de la apertura de Londres |
|---|---|---|---|---|
| Operaciones al año | 114 | 135 | 54 | 109 |
| Acierto | 36 % | 34 % | 30 % | 37 % |
| Llega al objetivo 4R | 9 % | 10 % | 16 % | 7 % |
| R medio (A / B / C) | +0,07 / +0,13 / +0,08 | −0,02 / +0,10 / +0,13 | +0,01 / +0,14 / +0,19 | +0,10 / +0,05 / +0,02 |
| R medio total | +0,105 | +0,095 | **+0,183** | +0,076 |
| Con el doble de coste | +0,066 | +0,058 | +0,145 | +0,045 |
| Años positivos | 15/22 | 14/22 | 16/22 | 14/22 |
| Peor caída histórica (en R) | −55 | −52 | −53 | −48 |
| Peor racha de pérdidas | 18 | 18 | 17 | 14 |
| En 15 min (8 años) | +0,04 | −0,08 | +0,09 | −0,07 |
| % de variantes vecinas positivas en A, B y C | 85 % | 44 % | 52 % | 78 % |

**Monte Carlo (10.000 años simulados con meses reales de 22 años):**
| Cartera | Riesgo | Ganancia anual (mediana) | Peor 5 % | Prob. de perder en un año | Peor caída (mediana / peor 5 %) |
|---|---|---|---|---|---|
| JO | 0,25 % | +2,8 % | −4,6 % | 27 % | −2,9 % / −6,6 % |
| JO + JM + EO | 0,25 % | +7,3 % | −6,3 % | 20 % | −4,6 % / −10,6 % |
| JO + JM + EO | 0,5 % | +14,4 % | −13,4 % | 21 % | −9,2 % / −20,7 % |
| JO + JD + JM | 0,5 % | +15,4 % | −17,7 % | 25 % | −11,6 % / −25,2 % |

**Lectura:**
- La cifra anterior (15 % al año al 0,25 %, caída −3 %) **estaba sobrestimada**: salía de solo 2,8 años y de un régimen favorable (dólar fuerte, euro bajista).
- Hay una ventaja pequeña y persistente en comprar rupturas del USDJPY (R medio +0,1 a +0,18 por operación), pero con un 30-37 % de acierto, rachas de 14-18 pérdidas, caídas históricas de unos 50 R y 45 % de meses negativos.
- Con riesgo del 0,25 %, perder un año completo tiene un 20-27 % de probabilidad.
- El objetivo 1:4 solo se alcanza el 7-16 % de las veces; la mayoría de las ganadoras se cierran por tiempo con +1 a +2 R.
- En 2005-2012 (dólar débil frente al yen) la ventaja de JD y JM era nula: depende del régimen.
- **No se recomienda añadir estas estrategias al robot con dinero real.** Si se quisiera, solo como experimento en demo con riesgo del 0,25 %.


---
## Revisión tras la primera pérdida en demo (2-12-2026)
**Qué pasó:** a las 08:00 UTC el USDJPY cerró en 161,041, por encima del máximo de la vela de las 07:00 (160,863) y de los máximos de 20 y 55 velas (160,896). **JO, JD y JM dieron señal en la misma vela** y abrieron tres compras de 0,18 lotes a 161,046 (09:00 UTC), cada una con stop en 160,826 (1,5 ATR). El precio subió hasta 161,478 (+2 R) y a las 13:00 UTC cayó en minutos hasta 160,800, saltando los tres stops (−25 $ cada una, −0,76 % de la cuenta), y volvió a 161,2. Las entradas siguieron exactamente las reglas del backtest.
**Contexto (2-12-2026, fuentes de prensa, por verificar):** el USDJPY está en "zona de intervención". La ministra de Finanzas, Katayama, dijo estar lista para "acciones audaces"; ING ve más riesgo de intervención si sube rápido a 162; Citi espera intervención cerca de 162, con posible caída a 155. Las intervenciones de julio y septiembre bajaron el par más de un 4 %.

**Pruebas con 22 años (`analiza_perdida.py`, `analiza_filtro_max.py`):**
| Cambio | R medio (A / B / C) | R al año | Peor caída | Prob. perder un año (0,25 %) |
|---|---|---|---|---|
| Como estaba (hasta 3 compras a la vez, 1,5 ATR) | +0,11 (0,05 / 0,16 / 0,14) | 34,6 | −117 R | — |
| Una sola compra a la vez, 1,5 ATR | +0,12 (0,06 / 0,13 / 0,15) | 20,3 | −64 R | 22 % |
| **Una sola compra a la vez, 2 ATR (elegido)** | **+0,12 (0,08 / 0,13 / 0,16)** | 19,0 | **−47 R** | **18 %** |
| + solo si el USDJPY está a ≤1 % de su máximo de 1 año | +0,26 (0,29 / 0,17 / 0,29) | 6,4 | −18 R | 24 % |

- Que entren 2 o 3 estrategias a la vez **no es peor por operación** (+0,17 y +0,13 R), pero triplica el riesgo en una sola idea: la caída máxima se duplica. Por eso se limita a una compra a la vez.
- El stop de 2 ATR mejora la relación beneficio/caída en los tres periodos (acierto del 34 % al 41 %, años positivos de 15 a 17 de 22).
- Comprar rupturas **cerca del máximo de 1 año es lo que mejor funciona** (+0,39 R en los tres periodos), justo lo contrario de lo que sugiere la intuición. Pero opera tan poco (16-25 veces al año) que el beneficio total no mejora; no se usa como filtro obligatorio.
- Monte Carlo de la versión elegida al 0,25 %: +4,5 % anual de mediana, peor 5 % de los años −3,4 %, caída mediana −2,6 % (peor 5 %: −6,1 %).
- Riesgo de intervención: en el histórico, las rupturas en máximos siguieron funcionando incluso en 2022 y 2024 (años con intervenciones), pero una intervención puede saltar el stop con hueco y perder más de 1 R. El EA tiene ahora `TopeCompraUSDJPY` (desactivado por defecto) por si el usuario quiere evitar compras en esa zona.

---
## Revisión del 4-12-2026: dos pérdidas más de USDJPY y prueba de reformulaciones (`reformula_usdjpy.py`)
**Qué pasó (hora UTC; gráfico en `resultados/usdjpy_perdidas_4dic.png`):**
- 2-12, 09:00: tres compras a 161,046 (JO+JD+JM en la misma vela). Stop saltado a las 13:13 por una caída de 60 pips tras datos de EE. UU. (ya corregido en la v1.10: una sola compra a la vez).
- 4-12, 02:00: compra JD a 161,078 sobre un máximo de 1 h en plena sesión asiática; el precio se dio la vuelta de inmediato y saltó el stop (160,743) a las 05:30.
- 4-12, 09:00: compra JO a 161,094 (cierre 161,095 sobre el máximo de las 07 UTC); cuatro horas de rango bajo 161,1 y, a las 13:30, el informe de empleo (NFP) llevó el par de 161,02 a 160,49 en 15 minutos: stop en 160,800. La venta de EURUSD (EO), abierta a las 12:00 UTC con stop de 9 pips, cayó en la misma vela (−10,92 $). Nota: las horas del registro de Expertos son las del reloj de Windows (Bogotá), no las del servidor..
- Las cinco entradas se hicieron en el mismo techo (161,05-161,10), por debajo del máximo del 2-12 (161,48) y en la zona de riesgo de intervención.
- Las tres órdenes manuales de oro (venta en 3.735,19 de una señal de un canal de Telegram) saltaron el stop: −90 $. No eran del robot.

**Pruebas con 22 años (≈35 variantes, todas con compras de USDJPY, una a la vez, stop 2 ATR, 3 periodos A/B/C). Referencia v1.10: +0,122 R por operación (A +0,08 / B +0,13 / C +0,16), 155 operaciones al año, acierto 41 %, caída −47 R, racha de 15 pérdidas.**
| Cambio | R medio (A / B / C) | Caída | Lectura |
|---|---|---|---|
| Esperar 12 / 24 / 48 / 96 h tras un stop | +0,16 / +0,13 / +0,12 / +0,19 | −36 / −44 / −44 / −18 R | **Ruido**: el resultado salta de un valor a otro sin tendencia; no se adopta |
| No comprar picos (vela > 1,2-2 ATR, precio > 2-4 ATR sobre la EMA50, subida > 3-5 ATR en 24 velas) | +0,08 a +0,12 | −32 a −54 R | Nada supera a la referencia |
| Cerrar todo a las 12:00-13:00 UTC | +0,04 | −39 R | Destruye la ventaja |
| No abrir entre 11 y 14 UTC | +0,105 | −39 R | Peor |
| **Cerrar y no abrir antes del NFP** | +0,118 | −44 R | Igual que sin filtro. Las 100 operaciones que estaban abiertas en un NFP rindieron **+0,85 R de media** (A +0,99 / B +1,07 / C +0,64) frente a +0,10 el resto: el NFP, de media, ayuda a esta estrategia; el 4-12 fue el lado malo del azar |
| Objetivo 1,5R / 2R / 3R | +0,07 / +0,09 / +0,11 | −33 a −48 R | Peor que 4R |
| Stop móvil 2 / 3 / 4 ATR | +0,05 / +0,11 / +0,15 | −54 / −53 / −66 R | Más caída; 4 ATR rinde algo más por operación pero con peor racha |
| Stop a cero al llegar a +1R / +1,5R | +0,116 / +0,119 | −42 R | Igual |
| Solo a ≤1 % del máximo de 1 año | +0,256 (+0,27 / +0,12 / +0,32) | −22 R | La mejor por operación, pero solo 31 operaciones al año y 11/17 años positivos |

**Conclusión:** ninguna reformulación mejora de forma robusta la v1.10. Con ~35 variantes probadas, elegir la "mejor" sería sobreajustar. La ventaja de esta estrategia es pequeña (+0,12 R por operación, ≈ +4,7 % anual al 0,25 % de riesgo) y con muchas pérdidas seguidas: cinco stops en tres días caben en lo normal (racha histórica de 15). No se cambia el EA. Lo único defendible es una decisión de riesgo, no de beneficio: mientras el par esté en la zona de intervención (160-162), poner `TopeCompraUSDJPY` (p. ej. 160,90) para no comprar en el techo; el histórico no lo respalda (comprar cerca de máximos fue lo mejor), pero evita el riesgo de un hueco por intervención.

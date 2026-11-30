# Backtest: comprar el oro tras caídas (CFD XAUUSD, solo compras)

*30 de noviembre de 2026. Información y estadística histórica, no una recomendación. El usuario decide.*

## Supuestos
- **Datos:** futuro continuo del oro en Yahoo (GC=F) como sustituto de XAUUSD. Velas diarias de 2006 a hoy; velas de 60 minutos de jul-2024 a hoy (Yahoo no da más). Rendimiento real a 10 años (DFII10) y dólar amplio (DTWEXBGS) de FRED, con un día de retraso.
- **Ejecución:** la señal se calcula al cierre y se entra en la **apertura siguiente**, porque el usuario ejecuta a mano tras la alerta. Si el stop y el objetivo caben en la misma vela, se asume que salta primero el stop.
- **Costes:** spread de 0,30 $/oz y swap de compra de −6 % anual por noche. Son supuestos genéricos hasta tener los datos del bróker de MT4.
- **Riesgo:** 1 % del capital por operación. En la escalera, 0,5 % por tramo.
- **Unidad R:** una operación de +1 R gana lo mismo que se arriesgaba hasta el stop (1 % del capital).
- **Validación:** se eligieron los parámetros en 2006-2018 (dentro de muestra) y se comprobaron en 2019-2026 (fuera de muestra). Se probaron 930 variantes swing y 72 intradía (`resultados/grid_*.csv`).

## Resultado 1: el umbral importa más que todo lo demás

R medio por operación (mediana de todas las variantes de stop, objetivo y plazo):

| Entrada | Sin filtro | Con filtro de tendencia | Fuera de muestra (sin filtro) |
|---|---|---|---|
| **Caída del 5 %** | **+0,12** | **+0,12** | +0,20 |
| Caída del 7,5 % | −0,21 | −0,18 | −0,17 |
| Caída del 10 % | −0,11 | −0,07 | +0,22 |
| Caída del 15 % | −0,02 | −0,10 | −0,24 |
| Escalera 5 % + 10 % | +0,09 | +0,10 | +0,17 |
| RSI(2) < 10 (con tendencia y macro) | +0,15 (con filtro) | | +0,18 |

- **Comprar a −5 %** da R positivo en las 27 combinaciones de stop, objetivo y plazo con filtro de tendencia. Es robusto.
- **Comprar una sola vez a −10 %** tiene resultados mixtos y pierde en los mercados bajistas. Coincide con el estudio de caídas: cuando la caída llega al 10-15 %, aumenta la probabilidad de que sea un cambio de régimen y no una corrección.
- Las mejores salidas fueron **sin objetivo fijo y con salida por tiempo a 30 sesiones**: dejar correr la ganancia funcionó mejor que recoger pronto.

## Resultado 2: estrategias candidatas (2006-2026, con costes)

| Estrategia | Operaciones (al año) | Acierto | Factor de beneficio | R medio | Máxima caída de capital | 2011-15 bajista | 2026 bajista |
|---|---|---|---|---|---|---|---|
| **A · Caída del 5 % + tendencia** (stop 3 ATR, salida a 30 sesiones) | 44 (2,1) | 52 % | 2,04 | **+0,42** | −5,3 % | −1,3 R | +0,2 R |
| **B · RSI(2) < 10 + tendencia + macro** (stop 2 ATR, sale al cerrar por encima de la media de 5 días, máximo 5 sesiones) | 57 (2,7) | **75 %** | **3,23** | +0,28 | **−2,2 %** | +0,5 R | +1,0 R |
| C · Escalera 5 % + 10 % + tendencia | 43 (2,1) | 63 % | 2,31 | +0,35 | −3,4 % | −1,1 R | +0,2 R |
| Referencia: caída del 10 % sin filtro | 40 (1,9) | 33 % | 0,52 | **−0,27** | −14,7 % | **−11,2 R** | −0,0 R |
| Referencia: caída del 5 % sin filtro | 48 (2,3) | 48 % | 1,46 | +0,21 | −5,6 % | −2,3 R | +0,2 R |
| **A + B a la vez** | 101 (4,8) | 65 % | 2,39 | +0,34 | −5,1 % | −0,8 R | +1,2 R |

- **Filtros usados.** Tendencia: la media de 200 días está subiendo frente a hace 20 sesiones. Macro: el rendimiento real a 10 años y el dólar no suben en 20 días.
- **Los filtros protegen sobre todo en los mercados bajistas.** Sin filtro, comprar cada caída del 10 % perdió −11,2 R en 2011-2015. Con filtro, casi no se opera en esos periodos.
- **Escalera frente a entrada única:** la escalera sube el acierto (63 % frente a 52 %) y reduce la máxima caída, pero rinde menos por operación (+0,35 R frente a +0,42 R). La mayor parte de su ventaja viene del primer tramo a −5 %.
- **Costes:** el swing aguanta costes más altos. Con 0,80 $ de spread y −10 % de swap, A queda en +0,30 R y B en +0,24 R.

### Lo que hay que saber (expectativas realistas)
- Con 1 % de riesgo y unas 5 operaciones al año, **A + B rindió +36,7 % en 21 años: un 1,5 % anual, con una máxima caída de capital de −5,1 %**. Con 2 % de riesgo: 2,8 % anual y −9,2 %. El sistema tiene ventaja estadística, pero la ventaja es **pequeña en dinero** porque opera poco y arriesga poco. Mantener oro sin más rindió mucho más en los años alcistas, pero con caídas de −44 %.
- 44 y 57 operaciones son una muestra **pequeña**. La correlación entre los resultados dentro y fuera de muestra fue de 0,32: hay señal, pero también ruido.

## Resultado 3: swing frente a intradía
- **Intradía** (comprar cuando la vela de 60 minutos cae k·ATR bajo la apertura de la sesión y cerrar antes de las 17:00 de Nueva York, sin swap): de 72 variantes, la mayoría pierde. El R medio mediano va de −0,18 a +0,05. Las pocas positivas tienen menos de 20 operaciones y no se sostienen al cambiar ligeramente los parámetros. **Sin ventaja demostrable.**
- **Swing en la misma ventana de 2 años:** A dio +0,90 R por operación (5 operaciones) y B +0,27 R (8 operaciones).
- **Conclusión:** los datos favorecen el **swing**. El intradía solo se podría volver a evaluar con más historial de 5 a 60 minutos (por ejemplo, exportado desde MT4).

## Estado actual de las señales (cierre del 30-11-2026)
- Oro en 3.680 $, un 30,8 % por debajo del máximo de 1 año. La media de 200 días (4.409 $) **está bajando**. El filtro de tendencia está apagado desde el 08-10-2026.
- Rendimiento real a 10 años: +0,10 puntos en 20 días. Dólar: +1,5 %. El **filtro macro también está apagado**.
- **Ninguna de las estrategias A, B o C daría hoy una alerta de compra.** Históricamente, este es el entorno en el que comprar caídas sin filtro ha perdido dinero (2013-2015).

## Resultado 4: filtro de posicionamiento COT (añadido el 30-11-2026)
- **Datos:** CFTC Disaggregated, oro COMEX (código 088691), 1.067 informes de jun-2006 a 17-nov-2026. La medida es la posición neta de los gestores especulativos ("Managed Money") dividida por el interés abierto, expresada como percentil de los últimos 3 años. Se usa desde el lunes siguiente a la publicación del viernes. La prueba empieza en jul-2007. Rejilla: `grid_cot.py` → `resultados/grid_cot.csv`.
- **Filtros probados:** "COT bajo" (percentil ≤ 25, especuladores poco cargados), "COT no alto" (< 75), combinaciones con los filtros de tendencia y macro, y el COT como señal propia (percentil < 10 o < 20).

R medio por operación (mediana de las variantes de stop y plazo):

| Entrada | Sin filtro | COT bajo | COT no alto | Tendencia | Tendencia + COT bajo | Operaciones con COT bajo |
|---|---|---|---|---|---|---|
| Caída del 5 % | +0,28 | +0,60 | +0,16 | +0,51 | +0,60 | **solo 7** |
| Caída del 10 % | −0,22 | −0,12 | −0,24 | −0,08 | +0,15 | **4-12** |
| Escalera 5 % + 10 % | +0,29 | +0,40 | +0,34 | +0,33 | +0,40 | 7 |
| RSI(2) < 10 | +0,01 | +0,05 | −0,02 | +0,00 | −0,06 | 30-74 |
| COT como señal propia (percentil < 10) | −0,48 | | | −0,37 | | 21 |

**Lectura:**
- **El lado "poco cargado" parece mejorar el resultado por operación, pero con 4-12 operaciones en 19 años no es estadísticamente fiable.** Con los parámetros concretos de la estrategia A, las 5 operaciones con COT bajo dieron −0,19 R de media.
- **Evitar el posicionamiento saturado ("COT no alto") empeora** las compras tras caídas: en el oro, los especuladores muy cargados acompañan a las tendencias alcistas. En esta muestra no se confirma el principio de "extremo = contrario" en el lado alto.
- **El COT como señal propia falla en los mercados bajistas.** La capitulación de los especuladores no marcó suelos en 2011-2015 (−11,7 R).
- **Decisión propuesta:** **no** añadir el COT como filtro obligatorio, porque reduce mucho las señales sin una mejora robusta. Se mostrará en cada alerta como **contexto** ("posicionamiento: bajo, medio o alto").
- **Hoy:** la posición neta de Managed Money es el 25,2 % del interés abierto (17-11-2026), cerca de su media histórica (22 %). Está en el percentil 25 de 3 años solo porque 2024-2025 tuvo posicionamientos muy altos. **No hay capitulación de los especuladores** pese a la caída del 31 %.

## Resultado 5: estrategias con objetivo mínimo 1:3 (añadido el 30-11-2026)
El usuario pide más beneficio y una relación riesgo:beneficio de 1:3 como mínimo. Al motor se le añadieron objetivos de 3R, 4R y 5R (R = distancia al stop) y caídas medidas desde máximos de 20, 60 y 252 sesiones. Rejilla de 2.835 variantes (`grid_r3.py` → `resultados/grid_r3.csv`). 714 variantes fueron positivas tanto dentro como fuera de muestra.

**Corrección del motor:** ahora el lote se calcula con el precio de la alerta (el cierre de la señal), como lo haría el usuario, y no con la apertura del día siguiente. Antes, un hueco de apertura cerca del stop inflaba artificialmente el R con stops ajustados. Las cifras de A, B y C bajan un poco: A pasa de +0,42 a +0,36 R y B de +0,28 a +0,25 R.

**La familia más robusta es RSI(2) < 10:** su R por año es positivo con **todos** los filtros, stops, objetivos y plazos probados. Las caídas de un solo tramo del 7,5-10 % siguen siendo negativas.

| Estrategia (`cartera_r.py`) | Operaciones al año | Acierto | Llega al objetivo | Toca el stop | R medio | R al año | Máx. caída de la cuenta (1 %) | Racha de pérdidas | 2011-15 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|
| **D · RSI(2) < 10 + rendimiento real sin subir en 20 sesiones** (stop 1,5 ATR, objetivo 4R, máx. 30 sesiones) | 5,7 | 47 % | 26 % | 49 % | **+0,67** (dentro de muestra 0,69, fuera 0,64) | **3,9** | −8 % | 5 | +0,8 R | −3,3 R |
| D2 · como D + tendencia | 4,0 | 49 % | 27 % | 48 % | +0,78 | 3,1 | −8 % | 6 | −5,3 R | −1,4 R |
| **E · Caída del 5 % (máx. 252) + tendencia** (stop 2 ATR, objetivo 5R, máx. 120 sesiones) | 1,9 | 38 % | 33 % | 59 % | +0,81 | 1,5 | −12 % | 9 | −3,4 R | −1,3 R |
| F · Caída del 3 % (máx. 60) + tendencia (stop 2 ATR, 4R, 60 sesiones) | 2,9 | 38 % | 23 % | 58 % | +0,33 | 1,0 | −13 % | 5 | −4,1 R | −2,4 R |

**Cartera (cada estrategia con su riesgo por operación; pueden coincidir posiciones abiertas):**

| Cartera | Riesgo por operación | Rentabilidad anual media | Máx. caída | Mejor año | Peor año | Años negativos |
|---|---|---|---|---|---|---|
| D + E | 1 % | **4,5 %** | −11,2 % | +17,7 % | −5,0 % | 6 de 20 |
| D + E | 2 % | **8,3 %** | −17,5 % | +36,2 % | −8,6 % | 6 de 20 |
| D + E + F | 1 % | 4,9 % | −14,7 % | +19,8 % | −6,2 % | 6 de 20 |
| D + E + F | 2 % | 8,7 % | −21,4 % | +38,8 % | −9,9 % | 7 de 20 |
| Antes: A + B | 1 % | 1,5 % | −5,2 % | +7,6 % | −1,3 % | 4 de 20 |

**Lectura:**
- **"1:3 como mínimo" se refiere al objetivo, no al resultado de cada operación.** En D solo el 26 % de las operaciones llega al objetivo de 4R, el 49 % toca el stop (−1R) y el resto sale por tiempo con resultados intermedios. La ventaja viene de que las ganadoras grandes compensan muchas pérdidas pequeñas. Hay que aguantar **rachas de 5-9 pérdidas seguidas**.
- El beneficio se triplica frente a A + B, pero la caída máxima de la cuenta pasa de −5 % a −11 % (con 1 % de riesgo).
- **D en 2026 va en −3,3 R**: en este mercado bajista la estrategia pierde. Gran parte del beneficio histórico se concentra en los años alcistas del oro (2006-2011, 2019-2020 y 2025).
- **Estado al 30-11-2026:** RSI(2) = 80 y el rendimiento real a 10 años subió +0,10 en 20 sesiones. No hay señal de D ni de E.
- Scripts de TradingView actualizados con D y E (`tradingview/`).

## Resultado 6: añadir ventas en corto y compras por ruptura (añadido el 30-11-2026, riesgo del 2 %)
El usuario pide más beneficio y abre la puerta a operar en corto. El nuevo motor `motor_ls.py` opera en ambas direcciones; reproduce exactamente la estrategia D. Swap supuesto en cortos: −2 % anual. Rejilla de 3.675 variantes (`grid_ls.py` → `resultados/grid_ls.csv`).

**Cortos:** solo 59 de 3.255 variantes ganan tanto dentro como fuera de muestra. Vender rebotes, RSI(2) > 90 o rupturas de mínimos **pierde** en el oro, por su fuerte tendencia alcista de fondo. Hay una excepción coherente con lo visto antes:
- **S:** vender en corto cuando el oro cruza −10 % bajo su máximo de 1 año y el rendimiento real a 10 años sube. Es el reverso de "comprar a −10 % pierde".
- Muestra pequeña: 34 operaciones. R medio de +0,76 dentro de muestra, pero solo +0,26 fuera: es la estrategia **menos fiable** del sistema.

**Compras por ruptura (seguimiento de tendencia): las 420 variantes ganan dentro y fuera de muestra.** Es la familia más robusta de todas las probadas.

| Estrategia (`cartera_ls.py`, 2 % de riesgo) | Op. al año | Acierto | Llega al objetivo | R medio | R al año | Máx. caída | Racha de pérdidas | 2011-15 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| D · Compra RSI(2) < 10 + rend. real sin subir (1,5 ATR, 4R, 30 ses.) | 5,7 | 47 % | 26 % | +0,67 | 3,9 | −15 % | 5 | +0,8 R | −3,3 R |
| E · Compra caída 5 % + tendencia (2 ATR, 5R, 120 ses.) | 1,9 | 38 % | 33 % | +0,81 | 1,5 | −23 % | 9 | −3,4 R | −1,3 R |
| **G · Compra ruptura del máximo de 55 + tendencia** (1,5 ATR, 3R, 60 ses.) | 4,9 | 47 % | 46 % | +0,65 | 3,2 | −16 % | 7 | −2,3 R | **+2,7 R** |
| **S · CORTO caída 10 % + rend. real subiendo** (1,5 ATR, 3R, 60 ses.) | 1,6 | 41 % | 41 % | +0,58 | 0,9 | −10 % | 4 | **+13,0 R** | **+2,1 R** |

Correlación mensual de S con las compras: entre −0,13 y −0,02. **S gana justo cuando las compras pierden.**

**Carteras (2 % de riesgo por operación en cada estrategia; `resultados/carteras_ls.csv`):**

| Cartera | Rentabilidad anual media | Máx. caída | Peor año | Mejor año | Años negativos | 2011-15 | 2026 |
|---|---|---|---|---|---|---|---|
| **D + E + G + S** | **10,6 %** | −14,0 % | −3,4 % | +28,3 % | **3 de 20** | +2,4 % | +2,5 % |
| D + G + S | 10,1 % | **−13,2 %** | −3,0 % | +28,9 % | 4 de 20 | +6,3 % | +1,7 % |
| D + E + G | 10,3 % | −14,7 % | −5,3 % | +32,6 % | 6 de 20 | −6,0 % | +1,9 % |
| D + E (sistema anterior) | 8,3 % | −17,5 % | −8,6 % | +36,2 % | 6 de 20 | −4,8 % | −4,1 % |

Rentabilidad por año de D+E+G+S: 2007 +28 %, 2008 +19 %, 2009 +28 %, 2010 +3 %, 2011 +22 %, 2012 +1 %, 2013 +5 %, 2014 −3 %, 2015 +1 %, 2016 +5 %, 2017 +5 %, 2018 −3 %, 2019 +18 %, 2020 +27 %, 2021 +1 %, 2022 +5 %, 2023 −2 %, 2024 +8 %, 2025 +27 %, 2026 +2 %.

**Lectura:**
- Añadir **G** (comprar rupturas) sube la rentabilidad. Añadir **S** (corto) apenas la sube, pero **reduce los años negativos de 6 a 3** y convierte en positivos los mercados bajistas de 2011-2015 y 2026.
- Posiciones simultáneas: el 30 % de los días no hay ninguna abierta, el 51 % hay 1, el 17 % hay 2 y el 2,5 % hay 3. Nunca hubo 4. Riesgo total máximo: 6 %.
- Riesgo de sobreajuste: se eligió entre miles de variantes. G y D son robustas en sus familias. S no lo es; tiene lógica económica, pero su resultado fuera de muestra es débil.
- **Estado al 30-11-2026:** no hay señal. RSI(2) = 80, la tendencia es bajista, el cierre (3.680 $) está lejos del máximo de 55 sesiones (4.425 $) y S ya operó y salió en objetivo (+2,9 R, abr-jun 2026).

## Resultado 7: cuánto arriesgar en cada estrategia (frontera de beneficio, añadido el 30-11-2026)
Se probaron todas las combinaciones de riesgo de 0 a 4 % por operación en D, E, G y S: 625 carteras (`optimo.py` → `resultados/optimo_riesgos.csv`).

**Máxima rentabilidad para cada caída máxima tolerada (2006-2026):**

| Caída máxima tolerada | D | E | G | S | Rentabilidad anual | Caída máxima | 2006-18 | 2019-26 |
|---|---|---|---|---|---|---|---|---|
| ≤ 10 % | 1 % | 1 % | 1 % | 1 % | 6,4 % | −8,5 % | 6,2 % | 6,7 % |
| ≤ 15 % | 2 % | 0 | 3 % | 1 % | 11,6 % | −14,8 % | 11,3 % | 12,0 % |
| ≤ 20 % | 3 % | 4 % | 4 % | 2 % | 15,5 % | −19,7 % | 15,2 % | 16,2 % |
| ≤ 25 % | 4 % | 4 % | 4 % | 4 % | 17,4 % | −22,5 % | 18,5 % | 15,7 % |

**Validación:** se eligieron los riesgos solo con 2006-2018 (caída ≤ 20 %) y salió **D 3 %, E 1 %, G 4 %, S 3 %**. En 2019-2026, años que no se usaron para elegir, rindió un **14,7 % anual** con una caída máxima de −12,8 %. La elección no está sobreajustada.

**Simulación de 5.000 escenarios de 10 años** (bloques de 6 meses remuestreados de la historia; `montecarlo.py` → `resultados/montecarlo.csv`):

| Perfil | Rentabilidad anual (mediana) | Rentabilidad anual (peor 5 %) | Peor caída (mediana) | Peor caída (peor 5 %) | Prob. de caída > 25 % | 10.000 $ en 10 años (mediana) |
|---|---|---|---|---|---|---|
| Conservador (1 % cada una) | 6,1 % | 2,7 % | −6,6 % | −11,0 % | 0 % | 18.153 $ |
| Actual (2 % cada una) | 9,8 % | 4,3 % | −11,4 % | −18,0 % | 0 % | 25.405 $ |
| **Equilibrado (D 3, E 1, G 4, S 3)** | **14,1 %** | 5,8 % | −14,7 % | −23,2 % | 3 % | 37.419 $ |
| Agresivo (4 % cada una) | 16,1 % | 6,1 % | −19,2 % | −30,8 % | 18 % | 44.380 $ |

**Lectura:**
- Más allá del perfil "equilibrado", el beneficio extra es pequeño (+2 puntos al año) y el riesgo de una caída fuerte se multiplica por seis (de 3 % a 18 % de probabilidad de una caída mayor del 25 %).
- **Con los datos, el perfil equilibrado es el que más beneficio da por unidad de riesgo.** Riesgo simultáneo máximo: G 4 + D 3 + S 3 = 10 % si coinciden 3 posiciones (2,5 % de los días).
- Advertencias: la simulación remuestrea la misma historia sobre la que se eligieron las estrategias, así que es optimista; lo esperable en real es algo menos. S pesa un 3 % siendo la estrategia menos fiable fuera de muestra; si se quiere prudencia, se puede bajar a 1-2 %.

## Próximos pasos propuestos
1. Costes reales del bróker de MT4 (spread y swap de XAUUSD) para recalcular.
2. Pasar A y B a **Pine Script** para comprobarlas en TradingView con tu XAUUSD y crear las alertas push. El COT se incluye como contexto informativo.
3. Añadir la sección del oro al tablero web y a las alertas diarias del escáner.

## Archivos
`motor.py` (motor), `grid_swing.py`, `grid_cot.py`, `grid_r3.py`, `cartera_r.py`, `motor_ls.py`, `grid_ls.py`, `cartera_ls.py`, `optimo.py`, `montecarlo.py`, `candidatos.py`, `intradia.py`; resultados en `resultados/` (`candidatos.csv`, `operaciones_*.csv`, `curvas_capital.csv`, `grid_swing.csv`, `grid_intradia.csv`).

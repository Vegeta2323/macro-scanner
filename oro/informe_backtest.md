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

## Próximos pasos propuestos
1. Costes reales del bróker de MT4 (spread y swap de XAUUSD) para recalcular.
2. Pasar A y B a **Pine Script** para comprobarlas en TradingView con tu XAUUSD y crear las alertas push. El COT se incluye como contexto informativo.
3. Añadir la sección del oro al tablero web y a las alertas diarias del escáner.

## Archivos
`motor.py` (motor), `grid_swing.py`, `grid_cot.py`, `candidatos.py`, `intradia.py`; resultados en `resultados/` (`candidatos.csv`, `operaciones_*.csv`, `curvas_capital.csv`, `grid_swing.csv`, `grid_intradia.csv`).

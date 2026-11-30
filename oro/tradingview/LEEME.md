# Oro en TradingView: cómo usar los scripts

*Plan TradingView Basic, gráfico **OANDA:XAUUSD** en velas **diarias (1D)**. Solo información y señales: tú decides y ejecutas en MT4.*

## 1. Backtest: `oro_estrategia_backtest.pine`
1. En la versión web o de escritorio de TradingView (el editor de Pine es más cómodo que en el móvil), abre el gráfico **OANDA:XAUUSD** y pon la temporalidad **1D**.
2. Abajo, abre el **Editor de Pine**, borra el contenido, pega el archivo completo y pulsa **Guardar** y luego **Añadir al gráfico**.
3. Abre el **Probador de estrategias**. En los ajustes del script (⚙) elige **"A · Caída 5 % + tendencia"** o **"B · RSI(2) + tendencia + macro"**.
4. Mándame una captura de **Resumen de rendimiento** y de **Lista de operaciones** para cada una (A y B).

Referencia de Python (GC=F, 2006-2026, con swap incluido) para comparar:

| | Operaciones | Acierto | Factor de beneficio |
|---|---|---|---|
| A | 44 | 52 % | 2,04 |
| B | 57 | 75 % | 3,23 |

Diferencias esperables:
- TradingView **no cobra el swap**, así que A saldrá algo mejor.
- OANDA cotiza el contado, unos 40 $ por debajo del futuro. Los umbrales son porcentuales, así que apenas afecta.
- El plan Basic carga un número limitado de velas, así que el backtest puede empezar después de 2006.

## 2. Alertas: `oro_alertas.pine`
1. Pégalo igual (Editor de Pine → Añadir al gráfico).
2. En los ajustes (⚙) pon el **tamaño de tu cuenta** y las **onzas por lote** de tu MT4. Suele ser 100, pero compruébalo en MT4: clic derecho en XAUUSD → Especificación → tamaño del contrato.
3. Crea **una sola alerta**: botón ⏰ → Condición: **"Oro · Alertas A/B"** → **"Cualquier llamada a la función alert()"** → Caducidad: sin límite si el plan lo permite (si no, renuévala cuando caduque) → Notificaciones: **Notificar en la app** (push al móvil).
4. Recibirás estos avisos:
   - **SEÑAL A** o **SEÑAL B**, con el precio de cierre, la entrada en la apertura siguiente, el stop y el tamaño en onzas y lotes para un riesgo del 1 %.
   - **SALIDA A** o **SALIDA B**: stop alcanzado, salida por tiempo o cierre sobre la media de 5 sesiones.
5. La tabla arriba a la derecha muestra el estado diario: caída frente al máximo, tendencia, filtro macro, RSI(2) y posiciones simuladas.

## Notas
- El filtro macro usa los datos de FRED dentro de TradingView (`FRED:DFII10`, rendimiento real a 10 años, y `FRED:DTWEXBGS`, dólar amplio). Si la tabla dice **"sin datos FRED"**, la estrategia B no dará señales. Avísame y lo cambio por `TVC:DXY` y el rendimiento a 10 años.
- El indicador **simula** las posiciones. Si no ejecutas una señal, el indicador seguirá avisando de su salida igualmente.
- El posicionamiento COT no se incluye como filtro porque no resultó robusto en el backtest. Se mostrará como contexto en el informe semanal.

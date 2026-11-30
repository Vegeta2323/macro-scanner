# Oro en TradingView: sistema D/E/G/S (compras y ventas en corto)

*Plan TradingView Basic, gráfico **OANDA:XAUUSD** en velas **diarias (1D)**. Riesgo por defecto: **2 % por operación**. Solo información y señales: tú decides y ejecutas en MT4.*

| Estrategia | Dirección | Entrada (al cierre diario) | Stop | Objetivo | Máximo |
|---|---|---|---|---|---|
| **D** | Compra | RSI(2) < 10 y el rendimiento real a 10 años no subió en 20 sesiones | 1,5 ATR | 4R (1:4) | 30 sesiones |
| **E** | Compra | Cierre cruza −5 % bajo el máximo de 252 sesiones y la media de 200 sube | 2 ATR | 5R (1:5) | 120 sesiones |
| **G** | Compra | Cierre rompe el máximo de las 55 sesiones previas y la media de 200 sube | 1,5 ATR | 3R (1:3) | 60 sesiones |
| **S** | **Venta en corto** | Cierre cruza −10 % bajo el máximo de 252 y el rendimiento real subió en 20 sesiones | 1,5 ATR por encima | 3R por debajo (1:3) | 60 sesiones |

## 1. Backtest: `oro_estrategia_backtest.pine`
1. En la versión web o de escritorio de TradingView, abre **OANDA:XAUUSD** en **1D**.
2. Abre el **Editor de Pine**, pega el archivo completo y pulsa **Guardar** y luego **Añadir al gráfico**.
3. Abre el **Probador de estrategias** y, en los ajustes (⚙), elige D, E, G o S, una cada vez.
4. Mándame una captura de **Resumen de rendimiento** y de **Lista de operaciones** de cada una.

Referencia de Python (GC=F, 2006-2026, 2 % de riesgo, con swap) para comparar:

| | Operaciones | Acierto | Factor de beneficio | R medio |
|---|---|---|---|---|
| D | 120 | 47 % | 1,97 | +0,67 |
| E | 39 | 38 % | 2,10 | +0,81 |
| G | 103 | 47 % | 1,97 | +0,65 |
| S | 34 | 41 % | 1,84 | +0,58 |

Diferencias esperables:
- TradingView no cobra el swap.
- OANDA cotiza el contado, unos 40 $ por debajo del futuro.
- El plan Basic carga un número limitado de velas, así que el backtest puede empezar después de 2006.

## 2. Alertas: `oro_alertas.pine`
1. Pégalo igual (Editor de Pine → Añadir al gráfico).
2. En los ajustes (⚙) pon el **tamaño de tu cuenta**, el **riesgo** (2 %) y las **onzas por lote** de tu MT4. Para verlas: clic derecho en XAUUSD → Especificación → tamaño del contrato.
3. Crea **una sola alerta**: ⏰ → Condición: **"Oro · Alertas D/E/G/S"** → **"Cualquier llamada a la función alert()"** → Notificaciones: **Notificar en la app**.
4. Avisos que recibirás:
   - **SEÑAL D, E o G (compra)** o **SEÑAL S (venta en corto)**: entrada en la apertura siguiente, **stop**, **objetivo** y tamaño en onzas y lotes. En MT4 pon el stop y el take profit en la misma orden. En la S, la orden es **Sell**: el stop queda por encima y el take profit por debajo.
   - **SALIDA D, E, G o S**: stop alcanzado, objetivo alcanzado o salida por tiempo (en ese caso, ciérrala tú).
5. La tabla arriba a la derecha muestra el estado de los filtros y de las 4 posiciones simuladas.

## Notas
- Puede haber hasta 3 posiciones abiertas a la vez (ocurrió el 2,5 % de los días). Con 2 % de riesgo cada una, el riesgo total puede llegar al 6 %.
- En MT4 hay que permitir posiciones de compra y de venta a la vez. Si tu cuenta es *netting* y no *hedging*, avísame.
- Si la tabla dice **"sin datos FRED"**, D y S no darán señales. Avísame y lo cambio por otra fuente.
- El indicador **simula** las posiciones: si no ejecutas una señal, seguirá avisando de su salida igualmente.

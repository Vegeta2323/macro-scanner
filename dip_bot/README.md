# Robot simulado de compra en caídas del S&P 500

Simulación diaria de la estrategia **Escalera 3 niveles híbrida 50/50** definida por el usuario. No hay broker ni
dinero real: las órdenes se simulan al cierre de SPY. *No constituye recomendación de inversión.*

## Reglas (`config.json`)
1. Cada mes entran $100 simulados; el 50% compra SPY el primer día hábil del mes.
2. El otro 50% queda como reserva y rinde la tasa de los T-Bills (^IRX).
3. Cada sesión se mide la caída del ^GSPC desde su máximo histórico.
4. Al cruzar por primera vez −10%, −20% y −30% en una caída se invierte el 20%, 30% y 50% de la reserva
   (peso del nivel / pesos pendientes) al cierre de la sesión siguiente. Pasado −30%, los aportes se invierten.
5. Si la reserva lleva 12 meses sin usarse, se invierte completa.
6. Nunca vende. Los niveles se reinician en cada máximo histórico. Dividendos reinvertidos.

## Alertas
La tarea diaria envía una **notificación push solo cuando el S&P 500 cruza un nivel de caída** (−10%, −20% o −30%
desde su máximo). El aviso dice qué nivel se cruzó, la caída exacta y qué parte de la reserva indica la regla, en
dólares del plan de $100 al mes. El usuario decide y ejecuta la inversión en su propio bróker; el robot no envía
órdenes y sigue llevando el libro simulado como referencia. El aporte mensual y el límite de 12 meses no generan
aviso.

## Modo sin estado
La tarea diaria puede no tener permiso para subir cambios a GitHub. Por eso las alertas **no dependen del estado
guardado**: cada ejecución reconstruye el libro desde `state_inicial.json` (el estado del 27-nov-2026) y reproduce
todas las sesiones con la misma regla. Solo avisa de los cruces de nivel de la sesión de **hoy** (hora de Nueva York),
así que un cruce avisa una sola vez y no se repite al día siguiente ni en un día sin sesión. `state.json`,
`estado.md` y los CSV se vuelven a escribir completos en cada ejecución; guardarlos en GitHub es opcional.
`python dip_bot/bot.py --hoy AAAA-MM-DD` fija la fecha de «hoy» para pruebas.

## Archivos
| Archivo | Contenido |
|---|---|
| `bot.py` | Descarga datos (Yahoo), procesa sesiones nuevas, guarda estado y registros |
| `engine.py` | Regla de un día (idéntica al backtest) |
| `state_inicial.json` | Punto de partida fijo (27-nov-2026): máximo histórico y niveles ya usados en la caída en curso |
| `state.json` | Estado reconstruido en la última ejecución: efectivo, acciones, máximo, niveles usados, orden pendiente, cartera DCA de referencia |
| `estado.md` | Resumen legible tras cada ejecución |
| `operaciones.csv`, `eventos.csv` | Historial de compras y de eventos (cruces de nivel, órdenes) |
| `investigacion/` | Scripts del análisis de caídas, backtest y Monte Carlo, con sus resultados |

## Uso
```bash
pip install pandas yfinance
```
```bash
python dip_bot/bot.py
```
```bash
python dip_bot/bot.py --replay 2006-12-01 2026-11-27
```
La última línea de la salida (`RESULTADO_JSON`) lista los avisos `COMPRA` y `NIVEL` de la ejecución.

Reporte de investigación: https://claude.ai/artifact/H4taAg15kt3NqJUoFjYCvo

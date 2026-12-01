# Robot (EA) para MetaTrader 4: `OroDolar_EA.mq4`

*Opera D, E, G y S en el oro y J y U en el dólar (USDJPY y EURUSD), con las reglas del backtest. Información y automatización, no una recomendación de inversión. **Empieza siempre en cuenta demo.***

> **Estado:** escrito en MQL4 pero **no compilado ni probado en MT4** desde este entorno. El primer paso es compilarlo en MetaEditor (F7). Si hay errores, copia el texto y los corrijo.

## Configuración elegida
- Riesgo por operación: **1 %** del equity (`RiesgoPct`).
- Freno: si el equity cae un **15 %** desde su máximo, no abre operaciones nuevas y te avisa (`FrenoCaidaPct`). Las ya abiertas conservan su stop y su objetivo.
- Primero en **demo**, después real. Funcionando en un **VPS**.

## 1. Instalación (cuenta demo de LiteFinance)
1. Abre una **cuenta demo** en LiteFinance con MT4 (y la misma plataforma en tu VPS).
2. En MT4: **Archivo → Abrir carpeta de datos → MQL4 → Experts**. Copia ahí `OroDolar_EA.mq4`.
3. Abre **MetaEditor** (F4), abre el archivo y pulsa **Compilar (F7)**. No debe haber errores.
4. En MT4: **Herramientas → Opciones → Asesores Expertos**:
   - Marca **Permitir trading automático**.
   - Marca **Permitir WebRequest para las URL listadas** y añade `https://fred.stlouisfed.org`. Sirve para descargar el rendimiento real a 10 años, que usan D y S.
5. **Notificaciones push:** en la app de MT4 del móvil, **Ajustes → Mensajes** y copia tu **MetaQuotes ID**. En el MT4 del PC: **Herramientas → Opciones → Notificaciones**, activa y pega el ID. Pulsa **Probar**.
6. Abre un gráfico **XAUUSD en D1** (diario) y arrastra el EA encima. En **Común**, marca **Permitir trading automático**. **Un solo gráfico**: el robot opera los 3 símbolos desde ahí.
7. Comprueba el panel de arriba a la izquierda del gráfico:
   - Los nombres de los símbolos de las 6 estrategias deben ser los reales de LiteFinance. Si el oro se llama `XAUUSDm` o `XAUUSD.` y el gráfico abierto es ese, el sufijo se detecta solo. Si no, rellena `SimboloOro`, `SimboloUSDJPY` y `SimboloEURUSD` con el nombre completo.
   - "Rend. real 20 ses." debe mostrar un número. Si dice "SIN DATOS", revisa el paso 4 y la pestaña **Expertos** (abajo).
8. Abre en **Observación del mercado** XAUUSD, EURUSD y USDJPY y descarga el historial diario (Herramientas → Centro de historial, F2, selecciona el símbolo, D1, **Descargar**). El robot necesita unas 320 velas diarias de cada uno.

### Rendimiento real (D y S) en el servidor de Clouding: archivo actualizado desde GitHub
El servidor de Clouding **no llega a FRED** (WebRequest 5203 y PowerShell agotan el tiempo), pero sí a GitHub. Por eso:
1. Un flujo de GitHub Actions (`.github/workflows/dfii10.yml`) descarga `DFII10` de FRED cada día laborable y actualiza `oro/mt4/DFII10.csv` en el repositorio (solo funciona cuando el flujo está en la rama `main`).
2. En el servidor, una tarea programada ejecuta `actualizar_ry.ps1`, que descarga ese archivo de GitHub a `%APPDATA%\MetaQuotes\Terminal\Common\Files\DFII10.csv`.
3. El robot lee ese archivo al arrancar y cada 12 horas (antes intenta 3 veces FRED, unos 80 s). Si el archivo tiene más de 7 días de retraso, D y S dejan de operar (protección).

Comandos (PowerShell del servidor):
- Instalar el script y probarlo: `New-Item -ItemType Directory -Force C:\scripts | Out-Null; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest "https://raw.githubusercontent.com/Vegeta2323/macro-scanner/ccr-57f62d56-wqq1bt/oro/mt4/actualizar_ry.ps1" -OutFile C:\scripts\actualizar_ry.ps1 -UseBasicParsing; powershell -ExecutionPolicy Bypass -File C:\scripts\actualizar_ry.ps1`
- Programarlo cada día (se ejecuta aunque no haya sesión abierta): `schtasks /create /tn "ActualizarRY" /sc daily /st 12:00 /ru SYSTEM /rl HIGHEST /tr "powershell -ExecutionPolicy Bypass -File C:\scripts\actualizar_ry.ps1 -Dest C:\Users\Administrator\AppData\Roaming\MetaQuotes\Terminal\Common\Files"`

## 2. Qué hace cada día
- Al abrir la vela diaria, calcula las señales con la vela cerrada. Si hay señal, abre la orden de mercado con **stop y objetivo** y el lote para el riesgo elegido.
- No abre nada si la vela diaria ya lleva más de `VentanaHoras` (6 h), por ejemplo tras reiniciar el MT4.
- Cierra por tiempo cuando se cumple el máximo de sesiones y te avisa por push de cada apertura, cierre y freno.
- Si el lote calculado es menor al mínimo del bróker, **no abre** (por defecto); `UsarLoteMinimo=true` lo abre con el mínimo, arriesgando más del 1 %.

## 3. Comprobaciones antes de usar dinero real (4-8 semanas en demo)
1. **Prueba en el probador de estrategias de MT4** (Ver → Probador de estrategias): Experto `OroDolar_EA`, símbolo XAUUSD, período D1, "Todos los ticks", desde 2006 si tiene historia. Copia `DFII10.csv` (de esta carpeta) a la carpeta **Common\Files** (`%APPDATA%\MetaQuotes\Terminal\Common\Files`), para que D y S funcionen. El probador solo opera el símbolo que se prueba: para J y U repítelo en USDJPY y EURUSD con las demás estrategias desactivadas.
2. Compara las operaciones con `senales_referencia_python.csv` (373 operaciones: estrategia, símbolo, fecha de apertura, precio de referencia, salida y R). Deben coincidir las fechas de apertura y la dirección. Pequeñas diferencias de precio son normales.
3. En demo, durante 4-8 semanas, comprueba que cada orden tiene el stop y el objetivo correctos y que el lote corresponde al 1 % de riesgo. Mándame el registro de **Expertos** y capturas.
4. Cuando todo cuadre, repite el proceso en real con el riesgo en 0,5-1 %.

## 4. Diferencias respecto al backtest (mira las capturas con esto en mente)
- Las velas diarias de LiteFinance cierran a su hora de servidor, y las de Yahoo y OANDA a las 17:00 de Nueva York. Si hay velas de domingo, los números pueden variar un poco.
- En el backtest del oro usé el futuro (GC=F), unos 40 $ por encima del contado. Las reglas son porcentuales y de ATR, así que el efecto es pequeño.
- Costes reales de LiteFinance (spread y swap): se verán en la demo. Si son muy altos, el rendimiento baja.
- El RSI(2) de MT4 puede diferir un poco del de Python en las primeras velas.

## 5. Parámetros
| Parámetro | Valor por defecto | Para qué sirve |
|---|---|---|
| `RiesgoPct` | 1,0 | Riesgo por operación (% del equity) |
| `ActD`…`ActU` | true | Activar o desactivar cada estrategia |
| `FrenoCaidaPct` | 15 | Freno por caída del equity desde su máximo (0 = sin freno) |
| `ReiniciarPico` | false | Pon true una vez para reanudar tras un freno; después vuelve a false |
| `SoloAlertas` | false | true = solo avisa, no opera |
| `OperarAlAdjuntar` | false | false = no opera la vela diaria en curso al adjuntar el EA |
| `UsarLoteMinimo` | false | Qué hacer si el lote calculado es menor al mínimo |
| `VentanaHoras` | 6 | Máximo de horas desde la apertura diaria para abrir |
| `MagicBase` | 261130 | Número mágico; cada estrategia suma 1 a 6 |
| `Simbolo*`, `Sufijo` | vacío | Nombres de símbolos si no se detectan solos |

## 6. VPS y seguridad
- Un VPS con MT4 abierto 24 h es lo más fiable. Muchos brókers lo dan gratis con un depósito mínimo, o se contrata aparte. En el VPS repite los pasos 2 a 6 (y el WebRequest).
- El robot ejecuta el sistema tal cual, en las rachas buenas y en las malas. El backtest mostró caídas de la cuenta de hasta −29 % con 2 % de riesgo; con 1 % las caídas son aproximadamente la mitad.
- Para apagarlo: quita el EA del gráfico o desactiva **Trading automático** (botón de arriba). Las posiciones abiertas conservan su stop y su objetivo en el servidor.
- Tras un freno, revisa por qué cayó la cuenta antes de reanudar.

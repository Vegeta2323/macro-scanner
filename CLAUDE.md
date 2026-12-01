# Memoria del proyecto: Escáner Macro S&P 500 / Nasdaq 100

## Quién es el usuario y qué quiere
- Inversor que decide **por sí mismo** dónde invertir. Claude **solo facilita información, señales y contexto**. Nunca da recomendaciones de compra o venta ni dice "invierte en X". Se presenta en términos de "las señales apuntan a…", "históricamente este régimen favorece…".
- Idioma: **español**.
- Activos objetivo: **S&P 500 y Nasdaq 100**, operados mediante **ETFs (SPY, VOO, QQQ)**.
- Horizonte de decisión: **swing, de 1 a 6 semanas**. El régimen macro, con horizonte de meses, se usa como contexto de fondo.
- Salida deseada: **ambas**, un tablero web y un informe periódico (PDF o markdown).

## Objetivo del escáner
Detectar **por anticipado** hacia dónde rota el dinero institucional y si el entorno favorece o perjudica a SPX y NDX. Para eso combina:
1. Noticias y texto (bancos centrales, macro, resultados), medidas como *sorpresa frente a lo esperado*.
2. Régimen macro: crecimiento × inflación.
3. Liquidez y condiciones financieras.
4. Flujos y posicionamiento (ETF flows, COT, sentimiento).
5. Internos del mercado (amplitud, concentración, ratios de rotación).

## Principios de análisis (no negociables)
- **El mercado se mueve con la sorpresa, no con la noticia.** Siempre hay que preguntar: ¿cambia las expectativas? ¿ya está descontado?
- **Confluencia:** una señal es fuerte solo si coinciden la narrativa, el dato macro, el precio y el flujo. Las divergencias se reportan explícitamente.
- **Segunda derivada:** importa más la aceleración o desaceleración que el nivel.
- **Extremos de posicionamiento = contrarios.** Las zonas intermedias no dan señal.
- **Horizontes separados:** el texto y los flujos actúan en días o semanas, el régimen en meses y el 13F en trimestres.
- **Honestidad:** se cita la fuente y la fecha de cada dato. Si un dato no se pudo obtener, se dice, no se inventa. Las afirmaciones de boletines o comentarios se marcan como "por verificar".

## Skills del proyecto (`.claude/skills/`)
| Skill | Uso |
|---|---|
| `macro-regime` | Clasificar el régimen crecimiento × inflación y su implicación para SPX/NDX |
| `liquidez-condiciones` | Liquidez neta de la Fed, rendimientos reales, dólar, crédito, condiciones financieras |
| `fed-politica-monetaria` | Puntuar el tono halcón/paloma, calendario de eventos, precio implícito de tipos |
| `escaner-noticias` | Clasificar noticias por canal macro, medir novedad, detectar narrativas emergentes |
| `flujos-posicionamiento` | Flujos de ETFs, COT (ES/NQ), VIX, put/call, encuestas de sentimiento |
| `internos-mercado` | Amplitud, concentración Mag7, ratios de rotación sectorial, revisiones de beneficios |
| `informe-macro` | Orquestador: genera el informe semanal combinando todo con puntuación de confluencia |

## Documentos
- `docs/investigacion_escaner.md`: investigación base (marcos de Bridgewater, Merrill y Fidelity, literatura de NLP, fuentes de datos).
- `docs/Informe_Escaner_Macro.pdf`: la misma investigación en PDF.

## Decisiones de configuración (2026-11-29)
- **FRED:** el usuario crea su clave gratuita. FRED la recibe como parámetro en la URL (`api_key=`), no en una cabecera, así que se lee de la **variable de entorno `FRED_API_KEY`**. Nunca se escribe en el código ni en el chat. Si no está definida, se usa como respaldo el CSV público `fredgraph.csv?id=SERIE`.
- **Noticias:** las clasifica **Claude en cada sesión** con la skill `escaner-noticias` (sin API de pago). El código solo recolecta titulares y métricas de GDELT y RSS.
- **Frecuencia:** **informe semanal** (domingo, antes de la apertura) y **alertas diarias** solo si una señal cambia de forma importante: cambio de semáforo, extremo de posicionamiento o divergencia nueva.
- **Tablero:** **página web pública**. Plan: sitio estático (HTML + JSON de datos) publicado en GitHub Pages desde este repositorio, que se actualiza en cada informe. Sin datos personales del usuario en la página.

## Estado y decisiones (actualizar en cada sesión)
- 2026-11-29: investigación completada y skills creadas. Pendiente: conectar GitHub (https://claude.ai/connect-github) y subir el repositorio.
- Red del entorno (Default): se permiten api.stlouisfed.org, fred.stlouisfed.org, query1/query2.finance.yahoo.com, publicreporting.cftc.gov, api.gdeltproject.org, www.federalreserve.gov y www.cboe.com.
- Clave de FRED verificada y funcionando el 29-11-2026. Está en `.env` (ignorado por git), que se pierde con el contenedor; para que dure, debe estar como variable `FRED_API_KEY` en la configuración del entorno.
- 2026-11-30: escáner implementado (`scanner/`). Primer informe: `reports/2026-11-30.md` y su PDF. SPX 🟡 −0,50 (confluencia 4/6), NDX 🟡 −0,69 (5/6). Régimen Goldilocks 45%; liquidez y crédito restrictivos (HY 3,77%, máximo desde mayo de 2025); Fed halcón; semiconductores liderando a la baja; dinero hacia comunicaciones, consumo básico, dólar y bonos.
- Fuentes que funcionan desde la nube: FRED, Yahoo (precios), CFTC, Fed RSS. **No funcionan**: GDELT (corta la conexión) y las noticias de Yahoo (dominios bloqueados), así que las noticias se cubren con WebSearch de Claude.
- Repositorio público: https://github.com/Vegeta2323/macro-scanner. Tablero: https://vegeta2323.github.io/macro-scanner/ (requiere Settings → Pages → Source: GitHub Actions).
- Zona horaria del usuario: America/Bogota. Avisos: notificación push.
- Tareas programadas (sesión nueva en cada ejecución): informe semanal los domingos a las 16:43 (trig_01MejZ4ejpXD2UchdNSHrUvd) y alertas de lunes a viernes a las 07:47 (trig_01CaXUXGqXXsWvqXRqPNcz56). No guardan conectores; si una ejecución no logra acceder al repositorio, hay que recrearlas desde la interfaz de rutinas de claude.ai con el repositorio seleccionado.
- Pendiente: que el usuario guarde `FRED_API_KEY` en la configuración del entorno (sin ella se usa el CSV público de FRED) y mantener `EVENTOS` en `config.py`.
- Contexto de noviembre de 2026 (fuentes secundarias, **por verificar**): Fed subiendo tipos (3,75-4,00 % y probable subida el 9 de diciembre), bono a 10 años de EE. UU. cerca de 4,9 %, BCE también subiendo, entradas en fondos de acciones, preferencia por bonos cortos y RRP prácticamente en cero.

## Proyecto oro (XAUUSD), iniciado el 2026-11-30 (carpeta `oro/`)
- Instrumento: **CFD XAUUSD en MetaTrader 4**. Dirección: al principio solo compras en caídas; el 30-11-2026 el usuario aceptó también **ventas en corto** y otras estrategias si ganan más. El robot **solo genera alertas**: ejecuta el usuario.
- Riesgo: el usuario eligió **2 % por operación** en cada estrategia (es el valor por defecto del indicador). El perfil "equilibrado" (D 3, E 1, G 4, S 3) se retiró el 30-11-2026: con el método de cuenta única su caída es de −30 %. Entradas: comparar escalonada (−5 % y −10 %) frente a entrada única. Estilos: comparar **swing (días a semanas)** frente a **intradía** en el backtest.
- Alertas: notificación push y una sección en el tablero web.
- Costes que se asumen mientras no conozcamos el bróker: spread de unos 0,30 $/oz y swap de compra de unos −6 % anual.
- Hecho el 30-11-2026: análisis de caídas de 20 años (`oro/caidas.py`, `oro/entrada_umbral.py`, `oro/resultados/`). De 76 caídas de pico a suelo, el 57 % fueron de 5-10 % y ninguna llegó al 30 %. Mercado bajista actual: −33,9 % desde 5.318 $ (29-01-2026) hasta 3.515 $ (20-11-2026).
- 30-11-2026: backtest hecho (`oro/informe_backtest.md`). Candidatas: A, caída del 5 % con filtro de tendencia (stop 3 ATR, salida a 30 sesiones, +0,42 R por operación); B, RSI(2)<10 con filtros de tendencia y macro (+0,28 R, 75 % de acierto). Entrar a −10 % sin filtro pierde. El intradía no muestra ventaja. A y B juntas: unos 1,5 % al año con 1 % de riesgo y máxima caída de −5 %. Hoy los filtros están apagados, así que no hay señal.
- 30-11-2026: probado el filtro COT (CFTC 088691, Managed Money neto / interés abierto, percentil de 3 años). No es robusto: "COT bajo" mejora el R por operación pero con 4-12 operaciones; "COT no alto" empeora; el COT como señal propia pierde en mercados bajistas. Decisión propuesta: mostrarlo solo como contexto en las alertas. Hoy Managed Money está en 25 % del interés abierto: no hay capitulación.
- TradingView: plan Basic, símbolo OANDA:XAUUSD. Scripts en `oro/tradingview/`: `oro_estrategia_backtest.pine` (backtest de A/B) y `oro_alertas.pine` (una sola alerta con alert() para entradas y salidas, con stop y lotes). Instrucciones en `LEEME.md`. Pine no compilado desde aquí: hay que esperar el resultado del usuario.
- 30-11-2026: el usuario quiere más beneficio y una relación 1:3 como mínimo. Se añadieron objetivos de 3-5R y caídas desde máximos de 20 y 60 sesiones; el lote se calcula ahora con el precio de la alerta (A pasa a +0,36 R). La mejor estrategia es D: RSI(2)<10 con rendimiento real sin subir en 20 sesiones, stop 1,5 ATR, objetivo 4R y máximo de 30 sesiones (5,7 operaciones al año, +0,67 R, 3,9 R al año, −3,3 R en 2026). E: caída del 5 % con tendencia, stop 2 ATR, objetivo 5R, 120 sesiones. Cartera D+E: 4,5 % al año con 1 % de riesgo (máxima caída −11 %) y 8,3 % con 2 % (−17,5 %). Los scripts de Pine pasan a D y E.
- 30-11-2026: sistema de compras y ventas en corto (`motor_ls.py`, `grid_ls.py`, `cartera_ls.py`). Los cortos casi nunca ganan en el oro (59 de 3.255 variantes). La excepción es S: corto al cruzar −10 % del máximo de 1 año con el rendimiento real subiendo (stop 1,5 ATR, 3R, 60 sesiones); poco fiable fuera de muestra (+0,26 R), pero gana en 2011-2015 y 2026. G: comprar la ruptura del máximo de 55 sesiones con tendencia (1,5 ATR, 3R, 60 sesiones); las 420 variantes de su familia ganan. Cartera **D+E+G+S** al 2 %: 10,6 % al año, máxima caída −14 %, 3 años negativos de 20. Scripts de Pine actualizados a D/E/G/S, con cortos (`tipo Pos` en el indicador).
- 30-11-2026: frontera de riesgos (625 carteras) y simulación de 5.000 escenarios. Equilibrado (D 3 %, E 1 %, G 4 %, S 3 %): 15,2 % anual histórico (14,7 % en 2019-2026 sin haberse usado para elegirlo), caída máxima −19 %; simulado: 14,1 % de mediana y caída del peor 5 % de −23 %. El indicador de alertas tiene ahora un riesgo por estrategia.
- 30-11-2026 (corrección): las carteras se combinan ahora como **cuenta única** (`motor_ls.combinar`, suma de rendimientos diarios); el método anterior de subcuentas infravaloraba. Solo oro al 2 %: 19,0 % anual, caída −22,5 %.
- 30-11-2026: oro + dólar. Correlación semanal oro-DXY −0,45, negativa los 21 años; pero "el oro baja, compro dólar" no sirve como señal directa (el DXY sube solo el 53 % de las veces durante las operaciones S). Estrategias del dólar (`grid_fx.py`): **J**, comprar USDJPY en la ruptura del máximo de 55 con tendencia (2 ATR, 4R, 60 sesiones; +18,5 R en 2011-15); **U**, comprar EURUSD tras caer un 5 % desde su máximo de 1 año (1,5 ATR, 4R, 30 sesiones). Cartera de las 6 al 2 %: 23,7 % anual, caída −29 % (simulada −18,6 %, igual que solo oro), 1 año negativo de 20. El indicador de Pine cubre las 6 con una sola alerta (`request.security` para EURUSD y USDJPY).
- 30-11-2026: el usuario pasó de "solo alertas" a un **robot (EA) en MT4 de LiteFinance**: empezar en **demo** (4-8 semanas), **VPS**, riesgo inicial **1 %**, freno al caer **15 %** desde el máximo del equity. EA en `oro/mt4/OroDolar_EA.mq4` (MQL4, **no compilado ni probado**), guía `oro/mt4/LEEME_MT4.md`, `DFII10.csv` para el probador y `senales_referencia_python.csv` (373 operaciones) para validar. El rendimiento real (D y S) se descarga de FRED con WebRequest (hay que permitir la URL en MT4).
- 30-11-2026: cuenta demo MT4 de LiteFinance **1006333737** (servidor LiteFinanceVC-Demo, 10.000 USD, 1:200) para probar el EA completo, y otra **1006333733** (500 USD) para ver qué haría con su saldo real. MT4 instalado en un servidor Windows Server 2019 de Clouding.io (2 vCores, 4 GB; el otro servidor, Ubuntu `broker-mqtt-edificio`, no se toca). Oro = `XAUUSD` sin sufijo, grupo Commodities. Especificación del oro: contrato 100 oz, lote mínimo y paso 0,01, stops level 0, swap largo −89,136 pt (~−9 % anual) y corto +3,45 pt. Con los swaps reales, solo oro al 2 %: 16,8 % anual, caída −26,7 %; oro + dólar al 2 %: 21,5 %, −33,3 %. Con 500 USD el oro no cabe (el lote mínimo arriesga ~185 $) y J y U necesitarían ≥2,2 % de riesgo.
- 30-11-2026: especificación de EURUSD en LiteFinance: contrato 100.000, lote mínimo y paso 0,01, swap largo −10,84 pt (~−3,6 % anual) y corto +0,254 pt; U pasa de +0,56 a +0,50 R por operación con ese swap. USDJPY: contrato 100.000, lote mínimo y paso 0,01, swap largo +3,424 pt (a favor, ~+0,8 % anual) y corto −30,428 pt. Con los tres swaps reales, las 6 al 2 %: 21,6 % anual, caída −33,3 %. Spread del oro medido: ~0,22 $/oz. Prueba real en demo (0,01 lote vendido a 3628,90 y cerrado a 3627,96; saldo +0,89 $ sobre +0,94 brutos): comisión ECN ≈ 0,05 $ por 0,01 lote (~5 $/lote). Coste total del oro ≈ 0,27 $/oz frente a 0,30 supuesto: el backtest sigue válido. Spread de EURUSD y USDJPY ≈ 0 puntos (ECN, con comisión).
- 30-11-2026: el EA compiló sin errores (0 errors, 0 warnings) en el MT4 del servidor y se adjuntó al gráfico XAUUSD diario de la demo 1006333737. Las notificaciones push llegan. La descarga de FRED por WebRequest falla con error 5203 (URL permitida; conexión cortada o lenta): el EA ahora usa 30 s de espera, 3 reintentos y, si falla, lee `DFII10.csv` de `Common\Files`; se añadió `oro/mt4/actualizar_ry.ps1` (con tarea programada diaria) como alternativa. Mientras no haya datos, D y S no operan.
- 1-12-2026 (hora del servidor MT4, 30-11 en Windows): FRED no es alcanzable desde el servidor de Clouding (WebRequest 5203 y PowerShell Invoke-WebRequest con timeout), pero GitHub sí. Se guardó `DFII10.csv` (datos hasta 25-11-2026) en `Common\Files` desde `raw.githubusercontent.com` y el EA lo lee: `Rendimiento real cargado: 5479 datos`. Las 6 estrategias están activas en la demo 1006333737 (riesgo 1 %, freno 15 %). Primer análisis de señales: apertura diaria del 2-12 (00:00 del servidor MT4, 17:00 del reloj de Windows del 1-12). El archivo caduca a los 7 días de retraso (~4-12-2026): hace falta automatizar su actualización desde GitHub.
- 1-12-2026: el usuario eligió mantener `DFII10.csv` **automático vía GitHub**: flujo `.github/workflows/dfii10.yml` (cron 13:17 UTC lun-vie; solo corre desde `main`; `main` aún no tiene la carpeta `oro/`, hace falta llevar esta rama a `main`) y tarea de Windows en el servidor con `oro/mt4/actualizar_ry.ps1` (`schtasks`, SYSTEM, 12:00 hora de Windows). Hasta que el flujo esté en `main`, el script descarga de la rama `ccr-57f62d56-wqq1bt`. FRED publicó datos hasta el 27-11-2026 (2,79).
- 1-12-2026: intradía/scalping en EURUSD y USDJPY (`oro/informe_intradia_fx.md`, `oro/scalp.py`). Con 7.776 variantes en velas de 1 h (feb-2024 a dic-2026; fuera de muestra desde ago-2025) y costes de 0,7 pips: el scalping de 5 min no funciona (costes). Robustas: **EV** venta en corto de EURUSD en rebotes a la EMA20 en tendencia bajista (100 % de variantes positivas; +0,23 R, 98 ops/año), **JC** compra de USDJPY en ruptura del máximo de 55 velas en horario 07-16 UTC (+0,23 R) y **JO** compra de USDJPY en ruptura de la apertura de Londres (+0,17 R); stop 1,5-2 ATR, objetivo 4R (se alcanza solo el 2-8 %; casi todas cierran a las 20:00 UTC). Vender USDJPY en corto pierde. Monte Carlo por bloques mensuales: EV+JC+JO al 0,25 %: 15 % anual de mediana, peor caída −3 / −5 %. Caben en 500 USD (0,01 lote ≈ 1,5 $ de riesgo). Pendiente: validar con datos de LiteFinance y decidir si se añaden al robot.
- 1-12-2026: el usuario eligió **validar EV/JC/JO con datos de MT4** antes de tocar el robot y, si se añaden, **riesgo 0,5 %** por operación. Script `oro/mt4/ExportarHistorial.mq4` (exporta H1 y M15 de EURUSD y USDJPY a `Common\Files`); el usuario debe mandar los CSV adjuntos en el chat.
- Siguiente: que el usuario compile el EA y mande los errores o el registro de la demo; nombres de símbolos de LiteFinance, spread, swaps y tamaños de lote; capturas de TradingView (D, E, G, S, J y U), costes reales de MT4 (spread, swap de compra y de venta, onzas por lote, también de EURUSD y USDJPY) y si la cuenta de MT4 es hedging o netting.

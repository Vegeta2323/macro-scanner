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
- 2026-11-30: robot simulado de compra en caídas en `dip_bot/` (rama `dip-bot`). Estrategia definida por el usuario: escalera −10/−20/−30% con 20/30/50% de la reserva, híbrida 50% DCA, máx. 12 meses de espera. Solo simula órdenes (sin broker). Tarea programada trig_018dGWwMFqMv6zJibjUxgLLp, lunes a viernes 16:47 hora de Nueva York (sesión nueva, aviso push solo en cruces de NIVEL); hace commit del estado en la rama `dip-bot`. Desde el 30-11-2026 el usuario invierte por su cuenta (sin Alpaca ni bróker conectado) y solo quiere un aviso push cuando el S&P 500 cruza −10%, −20% o −30%, con el monto que indica su regla (plan de $100 al mes); sin avisos del aporte mensual ni del límite de 12 meses. Investigación, backtest y Monte Carlo en `dip_bot/investigacion/`; reporte en https://claude.ai/artifact/H4taAg15kt3NqJUoFjYCvo. Monte Carlo (5.000 futuros de 20 años): la escalera pura gana a DCA el 22% de las veces (mediana −2,9%), la híbrida mediana −1,5%.
- 2026-12-01: la tarea del robot de caídas corrió el 30-nov pero su `git push` falló con 403 (el repositorio no está autorizado en la sesión de la rutina). El robot ahora funciona sin estado: reconstruye el libro desde `dip_bot/state_inicial.json` en cada ejecución y avisa solo de los cruces de nivel de la sesión de hoy, así que no necesita guardar nada. Guardar en GitHub es opcional y requiere recrear la rutina desde claude.ai con el repositorio y acceso push. El primer aporte real del usuario (primer día hábil, 1-dic-2026): $50 en SPY.

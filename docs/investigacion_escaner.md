# Investigación: Escáner de noticias anticipadas y flujos institucionales

*Fecha: 29-nov-2026. Propósito: base metodológica para construir el escáner. Solo da información; las decisiones de inversión son del usuario.*

---

## 0. La idea central: el mercado se mueve con la sorpresa, no con la noticia

Lo que dicen los analistas macro de alto nivel, y lo que respalda la literatura académica, es esto: **una noticia mueve precios solo en la medida en que contradice lo que ya estaba descontado.** Bridgewater define sus regímenes como crecimiento/inflación *por encima o por debajo de lo esperado*. Los índices de sorpresa económica miden *dato real menos consenso*. Los estudios sobre la Fed encuentran que los rendimientos reaccionan sobre todo al *componente sorpresa* de los comunicados.

**Consecuencia de diseño:** el escáner no debe preguntar "¿esta noticia es buena o mala?". Debe preguntar **"¿esto cambia las expectativas de crecimiento, inflación, política monetaria o liquidez, en qué dirección, y el mercado ya lo descontó?"**

---

## 1. Los cinco pilares que usan los grandes analistas macro

### Pilar A. Régimen macro: crecimiento × inflación

Es el marco más usado. Tiene tres variantes principales:

| Marco | Fuente | Idea |
|---|---|---|
| **All Weather / 4 cuadrantes** | Bridgewater (Ray Dalio) | Los dos motores de los activos son el crecimiento y la inflación, medidos contra lo esperado. |
| **Investment Clock** | Merrill Lynch (2004, backtest de más de 30 años) | Cuatro fases según si el crecimiento y la inflación aceleran o desaceleran. |
| **Business Cycle Approach** | Fidelity AART | Cuatro fases (inicio, mitad, final del ciclo, recesión) identificadas de forma probabilística, con rotación sectorial por fase. |

**Mapa de régimen a vehículos (tendencias históricas, no reglas):**

| Régimen | Tiende a favorecer | Tiende a perjudicar |
|---|---|---|
| ↑ Crecimiento, ↓ Inflación (*Goldilocks* / recuperación) | Acciones, tecnología, consumo discrecional, small caps, crédito HY | Dólar, bonos largos (relativo) |
| ↑ Crecimiento, ↑ Inflación (sobrecalentamiento) | Energía, materiales, commodities, industriales, financieras, TIPS | Bonos nominales largos, growth de duración larga |
| ↓ Crecimiento, ↑ Inflación (estanflación) | Oro, commodities, efectivo/T-bills, *utilities*, salud | **Acciones** (según Bridgewater, el peor activo aquí), bonos largos |
| ↓ Crecimiento, ↓ Inflación (desaceleración/recesión) | Bonos del Tesoro largos, dólar, consumo básico, salud, *utilities*, oro | Cíclicas, small caps, crédito HY, petróleo |

**Indicadores adelantados para clasificar el régimen:**
- **Crecimiento:** PMI manufacturero y de servicios (sobre todo *nuevos pedidos menos inventarios*), solicitudes de desempleo, GDPNow (Atlanta Fed), índice de sorpresa económica de Citi, fletes y exportaciones (por ejemplo las de Corea), revisiones de beneficios.
- **Inflación:** *breakevens* a 5 años (5y5y), componentes de precios pagados del ISM, petróleo, salarios, *Cleveland Fed Nowcast*.
- **Amplitud global:** cuando aumenta la proporción de grandes economías que entran en aceleración, eso suele preceder una rotación duradera hacia el riesgo. Cuando la amplitud se estrecha, avisa de reducción de riesgo (CFA Institute).

### Pilar B. Liquidez y condiciones financieras

Es la "marea" que mueve todos los activos.
- **Liquidez neta de la Fed = Activos totales (WALCL) − Cuenta del Tesoro (TGA, WTREGEN) − Repo inverso (RRPONTSYD).** Es una convención de mercado, no una serie oficial. Se popularizó en 2021-22 porque el S&P 500 la seguía mejor que el balance bruto de la Fed. El miércoles es el único día en que se observan las tres series.
- **Rendimientos reales** (TIPS a 10 años, DFII10): cuando suben presionan al oro, al growth y a los mercados emergentes.
- **Dólar amplio** (DXY o *Broad Dollar Index*): un dólar fuerte endurece las condiciones globales y perjudica a emergentes y commodities.
- **Spreads de crédito** (HY OAS, BAMLH0A0HYM2): suelen girar antes que las acciones.
- **Volatilidad:** VIX (acciones) y MOVE (bonos).
- **Índices compuestos:** Chicago Fed NFCI y St. Louis Fed FSI.

### Pilar C. Señales "anticipadas" que da el propio mercado (cross-asset)

Los precios de algunos activos descuentan el ciclo antes que los datos oficiales:
- **Pendiente de la curva** 10a−2a y 10a−3m: si se empina por el lado corto, es señal de recortes y desaceleración; si se empina por el lado largo, apunta a inflación o prima de plazo.
- **Ratio cobre/oro**: sigue las expectativas de crecimiento y se correlaciona con el rendimiento a 10 años.
- **Ratios de rotación** (dinero "risk-on" frente a "risk-off"):
  - XLY/XLP (discrecional/básico): apetito por el ciclo.
  - IWM/SPY (small/large): amplitud y crédito doméstico.
  - HYG/IEF (crédito/Tesoro): apetito por el riesgo crediticio.
  - XLE/SPY, XLU/SPY, SMH/SPY, EEM/SPY, GLD/SPY, TLT/SPY.
- **Momentum relativo sectorial**: la literatura confirma que el momentum funciona a nivel de industria y que las variables macro ayudan a elegir entre sectores cíclicos y defensivos.

### Pilar D. Flujos y posicionamiento: hacia dónde va el dinero institucional

| Fuente | Qué mide | Frecuencia / retraso | Uso |
|---|---|---|---|
| **Flujos de ETFs** (creaciones y reembolsos, variación de acciones en circulación × NAV) | Dinero que entra o sale por sector, país y activo | Diario, T+1 | Señal de dirección. Ojo: hay ruido administrativo de liquidación. |
| **CFTC Commitments of Traders (COT)** | Posicionamiento en futuros (*Leveraged Funds* = hedge funds, *Asset Managers* = institucionales) | Semanal: datos del martes publicados el viernes | Los **extremos** se leen como señal contraria. |
| **13F (SEC)** | Tenencias de gestores con más de 100 millones de dólares | Trimestral, hasta 45 días de retraso | Confirma tendencias lentas. No sirve para *timing*. |
| **EPFR** (de pago) | Flujos de fondos globales (más de 34 billones de dólares) | Diario/semanal | Es el estándar institucional. Un estudio de NBER muestra que los flujos sectoriales anticipan cambios macro hasta con 3 meses. |
| **BofA Global Fund Manager Survey** | Asignación y "operación más concurrida" | Mensual | Sentimiento y posicionamiento extremo. |
| **Treasury TIC** | Flujos extranjeros hacia activos de EE. UU. | Mensual | Demanda de bonos y dólar. |

**Advertencia:** un flujo es más fiable como señal cuando **confirma** el régimen y el precio. EPFR reporta que su factor de flujos sectoriales en Europa dio rendimientos negativos de forma consistente. Ninguna señal de flujos es universal.

### Pilar E. Texto y noticias: lo "anticipado"

Este es el núcleo del escáner. Lo que respalda la investigación:

1. **Lenguaje de bancos centrales (señal muy potente):**
   - Hay que clasificar el tono como halcón o paloma, no como positivo o negativo. Una frase con "aumento" puede ser cualquiera de los dos. Por eso los modelos genéricos de sentimiento fallan (*Trillion Dollar Words*, 2023).
   - El lenguaje halcón sobre la inflación *futura* en las minutas de la FOMC sube los rendimientos a 2, 5 y 10 años (Warwick, 2026).
   - Los LLM superan a los métodos clásicos de NLP para cuantificar el lenguaje de la FOMC (arXiv 2407.19110).
   - Fuentes: comunicados, minutas, discursos de los miembros, conferencias de prensa. Lo mismo vale para el BCE, el BoJ y Banxico.
2. **Novedad de las noticias más que sentimiento:** Glasserman, Mamaysky y Qin encuentran que el *cambio en la distribución del texto* (entropía o novedad) predice retornos negativos y supera al índice EPU fuera de muestra. **Implicación:** detectar *temas nuevos que aceleran* vale más que medir si el tono es positivo o negativo.
3. **Índices de incertidumbre:** EPU de Baker, Bloom y Davis (también hay de comercio, geopolítica GPR y monetaria). Cuando sube la incertidumbre de política, sube la volatilidad y bajan la inversión y el empleo.
4. **GDELT:** el tono, la polaridad y la densidad de actividad tienen relación significativa con los retornos (estudio sobre Europa). Combinado con FinBERT y XGBoost predice la dirección de pares de divisas. También es útil para *nowcasting* macro.
5. **Conferencias de resultados (earnings calls):** las menciones de "demanda", "pedidos", "precios", "aranceles", "capex IA" o "despidos" agregadas por sector anticipan los PMI y las revisiones de beneficios.
6. **Modelos de rendimiento por texto:** SESTM (Ke, Kelly y Xiu) supera a RavenPack con un modelo supervisado sencillo.

---

## 2. Cómo lo combinan los profesionales (arquitectura propuesta)

```
 NOTICIAS / TEXTO                DATOS MACRO              MERCADO                  FLUJOS
 (GDELT, RSS, Fed,               (FRED: PMI, claims,      (yfinance: ratios,       (ETF flows, COT,
  earnings calls)                 breakevens, liquidez)    curva, cobre/oro)        13F, TIC)
        │                               │                        │                        │
        ▼                               ▼                        ▼                        ▼
 [LLM clasifica cada noticia]   [Puntuación de sorpresa]  [Momentum / z-scores]   [Flujos normalizados
  - tema (macro, sector)         dato − consenso           de ratios               z-score 4/13 semanas]
  - canal: crecimiento /                │                        │                        │
    inflación / política /              │                        │                        │
    liquidez / riesgo                   │                        │                        │
  - dirección e intensidad              │                        │                        │
  - ¿novedad? ¿descontada?              │                        │                        │
        └───────────────┬───────────────┴────────────┬───────────┴────────────────────────┘
                        ▼                            ▼
             RÉGIMEN ACTUAL Y PROBABLE        CONFIRMACIÓN / DIVERGENCIA
             (cuadrante + probabilidad)       (¿precio y flujos siguen la narrativa?)
                        └──────────────┬─────────────┘
                                       ▼
                 TABLERO: por vehículo (energía, defensivas, bonos largos/cortos,
                 tecnología, dólar, oro, emergentes, crédito…)
                 - Puntuación narrativa | Puntuación macro | Precio | Flujos
                 - Alertas: "tema nuevo acelerando", "divergencia", "posicionamiento extremo"
```

**Reglas que usan los analistas y que conviene incorporar:**
- **Confluencia:** una señal es fuerte cuando coinciden la narrativa, el dato macro, el precio y el flujo. Una noticia sin precio ni flujo detrás es ruido o una oportunidad todavía temprana, y el tablero debe distinguir ambos casos.
- **Segunda derivada:** importa más el *cambio* de la tendencia (aceleración o desaceleración) que el nivel.
- **Divergencias:** narrativa muy optimista con flujos saliendo o spreads de crédito ampliándose es una alerta clásica.
- **Extremos contrarios:** posicionamiento COT o FMS en percentiles por encima de 90 o por debajo de 10.
- **Horizonte:** el texto y los flujos son de días a semanas, el régimen macro de meses y el 13F de trimestres. No hay que mezclarlos sin ponderar.

---

## 3. Fuentes de datos gratuitas o baratas para construirlo

| Necesidad | Fuente | Acceso |
|---|---|---|
| Noticias globales con tono | **GDELT DOC 2.0 API** | Gratis, sin clave, ventana de 3 meses (`pip install gdeltdoc`) |
| Macro EE. UU. y global | **FRED API** | Gratis con clave (`fredapi`, `pystlouisfed`) |
| Precios, ETFs y ratios | Yahoo Finance (`yfinance`), Stooq | Gratis, no oficial |
| Posicionamiento en futuros | CFTC COT (publicreporting.cftc.gov, Socrata) | Gratis |
| 13F | SEC EDGAR | Gratis |
| Comunicados de la Fed y discursos | federalreserve.gov (RSS) | Gratis |
| Incertidumbre | policyuncertainty.com (EPU), matteoiacoviello.com (GPR) | Gratis |
| GDPNow y nowcasts de inflación | Atlanta Fed, Cleveland Fed | Gratis |
| Flujos de ETFs | etf.com fund flows, cálculo propio (acciones en circulación × NAV) | Gratis o parcial |
| Clasificación de noticias | LLM (API de Claude) | De pago, bajo costo por noticia |
| Premium (opcional) | EPFR, RavenPack, Bloomberg | De pago, caro |

---

## 4. Contexto actual (noviembre de 2026) según fuentes recientes, por verificar

*Estas afirmaciones vienen de boletines y comentarios de mercado. Hay que verificarlas con fuentes primarias antes de usarlas.*
- Según los reportes, la Fed estaría en **ciclo de subidas**: rango de 3,75-4,00 % tras una subida en septiembre, y los futuros asignarían alrededor de 97 % de probabilidad a otra de 25 pb el 8-9 de diciembre. El BCE también habría subido, con la tasa de depósito en 2,50 %. El bono a 10 años de EE. UU. estaría cerca de 4,9 %.
- **Flujos:** en la semana al 11 de noviembre, unos 51 000 millones de dólares entraron en fondos de acciones y los fondos de bonos tuvieron su primera salida en 8 semanas. El BCE reporta preferencia por bonos de **corto plazo** sobre largo plazo en 2026. Los ETFs spot de Bitcoin registran salidas récord en noviembre.
- **Liquidez neta:** un tracker la sitúa en unos 5,87 billones de dólares al 14 de octubre de 2026 (RRP prácticamente en cero, lo que significa que ya no queda ese colchón de liquidez).
- **Visiones divergentes:** BlackRock está neutral en acciones de EE. UU., sobreponderado en acciones emergentes y en Tesoro de corto plazo. Otros boletines ven un régimen *risk-off* para los próximos 6 meses.
- **Lectura del marco:** inflación persistente con bancos centrales endureciendo apunta al cuadrante de ↑ inflación. Falta confirmar si el crecimiento acelera (sobrecalentamiento) o se frena (estanflación). **Esa es justamente la pregunta que el escáner debe responder con datos.**

---

## 5. Limitaciones honestas

- Ningún sistema predice de forma fiable. Las relaciones históricas entre régimen y activo fallan: en 2025 muchos indicadores clásicos de crecimiento dieron señales falsas de desaceleración, según Lombard Odier.
- Las noticias que el público ve ya suelen estar descontadas. La ventaja está en la **agregación, la velocidad, la novedad y la confirmación cruzada**, no en una noticia sola.
- El 13F llega tarde y los flujos de ETF tienen ruido. El COT sirve en los extremos, no en zonas intermedias.
- Hay riesgo de sobreajuste si se optimizan los pesos con historia corta.

---

## 6. Fuentes

- NBER, flujos sectoriales y macro: https://www.nber.org/papers/w16534.pdf
- CFA Institute, *Mind the Cycle*: https://blogs.cfainstitute.org/investor/2025/11/19/mind-the-cycle-from-macro-shifts-to-portfolio-plays
- IHS Markit, *Sector Rotation Model*: https://cdn.ihsmarkit.com/www/pdf/0421/Europe_Sector_Rotation_Model.pdf
- EPFR / ISI Markets: https://isimarkets.com/?p=4100 · https://financialintelligence.informa.com/epfr
- Bridgewater, *All Weather* (SSGA): https://www.ssga.com/us/en/institutional/insights/the-all-weather-portfolio-built-for-any-forecast
- Bridgewater, estanflación: https://bridgewater.com/research-and-insights/investors-need-to-prepare-for-stagflation
- Monevator, *Investment Clocks*: https://monevator.com/investment-clocks/
- Fidelity, *Business Cycle Approach*: https://www.fidelity.com/learning-center/trading-investing/markets-sectors/business-cycle
- Fed, índices de sorpresa: https://www.federalreserve.gov/econresdata/feds/2015/files/2015046r1pap.pdf
- Caruso, *Surprise Indexes meet Nowcasting*: https://ideas.repec.org/a/eee/intfor/v35y2019i4p1725-1734.html
- Haver, *The Power of Surprises*: https://haver.com/articles/archive-economy-the-power-of-surprises
- Lombard Odier 2025: https://am.lombardodier.com/insights/2025/june/us-economy-peak-uncertainty-as-growth-indicators-misfire.html
- Noticias, emociones y narrativa (GDELT): https://arxiv.org/pdf/2009.14281
- GDELT + FinBERT: https://arxiv.org/pdf/2505.16136v1
- Trillion Dollar Words: https://ar5iv.labs.arxiv.org/html/2305.07972
- Warwick 2026, minutas de la FOMC: https://warwick.ac.uk/fac/soc/economics/research/workingpapers/2026/twerp_1619-guerrieri-damati.pdf
- Kansas City Fed, sorpresas de texto: https://www.kansascityfed.org/documents/5642/rwp20-14dohsongyang.pdf
- GPT y la FOMC: https://www.arxiv.org/pdf/2407.19110
- CFA Institute, ML y FOMC: https://blogs.cfainstitute.org/investor/2023/01/18/machine-learning-and-fomc-statements-whats-the-sentiment
- Liquidez neta: https://www.tftc.io/us-liquidity/methodology · https://www.bny.com/content/dam/bnymellon/documents/pdf/institute/fed-balance-liquidity-equation.pdf
- GDELT DOC 2.0: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/ · https://pypi.org/project/gdeltdoc/
- FRED en Python: https://github.com/TomasKoutek/pystlouisfed
- Contexto de noviembre de 2026: https://www.fxcm.com/markets/insights/global-macro-and-markets-briefing-16-november-2026/ · https://www.ecb.europa.eu/press/financial-stability-publications/fsr/pdf/ecb.fsr202611~e03b919d36.en.pdf · https://www.blackrock.com/us/individual/insights/blackrock-investment-institute/weekly-commentary · https://logicmacroregime.substack.com/p/monthly-macro-map-november-2026

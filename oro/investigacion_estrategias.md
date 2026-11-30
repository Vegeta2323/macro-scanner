# Investigación: estrategias para comprar el oro tras caídas (XAUUSD)

*30 de noviembre de 2026. Solo información y contexto. No es una recomendación de inversión. El usuario decide.*

## 1. Familias de estrategias que existen para esta metodología

| # | Estrategia | Regla típica | Horizonte | Evidencia y comentarios |
|---|---|---|---|---|
| A | **Compra por umbral de caída** | Comprar cuando el precio cae un X % (5, 10 o 15 %) desde el máximo de N días | Semanas o meses | Es la idea del usuario. Funciona en tendencia alcista y falla en mercados bajistas largos (2012-2015 y 2026). En nuestros datos, comprar a −10 % del máximo de 1 año dio +13,5 % a 12 meses de media, pero con caídas adicionales de hasta −26 %. |
| B | **Caída con filtro de tendencia** | La misma regla A, pero solo si el precio está por encima de la media de 200 días (o el máximo de 252 días es reciente) | Semanas | En el estudio de SentimenTrader, las caídas con el oro cerca de su máximo de 252 días tuvieron más acierto. Es el filtro más citado para no "comprar un cuchillo que cae". |
| C | **Reversión a la media de corto plazo** (RSI(2), Connors) | RSI(2) < 10 o 3 cierres bajistas seguidos, con salida al cerrar por encima de la media de 5 días | 2 a 10 días | Muy estudiada en índices y menos en oro. Kitco (2023) documenta fallos en las caídas grandes. Necesita filtro de tendencia. |
| D | **Bandas de volatilidad** (Bollinger y Keltner a −2σ, z-score) | Comprar cuando el precio cierra por debajo de la banda de −2σ y vuelve a entrar | Días | Es la versión "normalizada por volatilidad" de A: un −5 % en un oro volátil (2026) no equivale a un −5 % en 2017. |
| E | **Escalonar la entrada (escalera)** | Comprar un tramo a −5 %, otro a −10 % y otro a −15 %, con un stop común | Semanas | Mejora el precio medio en caídas medianas y aumenta la exposición en las caídas grandes. Hay que limitar el riesgo total. |
| F | **Intradía (caída de sesión)** | Comprar tras una caída de más de 1,5-2 ATR en la sesión de Londres o Nueva York y cerrar al final del día | Horas | Hay efectos documentados en torno al fixing de Londres y la apertura de Nueva York. El spread del CFD pesa mucho. Yahoo solo ofrece 60 minutos de los últimos 2 años. |
| G | **Filtros macro** (régimen) | Solo comprar si los rendimientos reales (TIPS a 10 años) bajan o se estabilizan, el dólar (DXY) no está en máximos y la Fed no está en un ciclo de subidas | Meses | Erb y Harvey (2013): el oro tiene una relación inversa con los rendimientos reales. Ese canal es justo el que explica la caída de 2026. Ya tenemos estos datos en el escáner (FRED). |
| H | **Posicionamiento contrario** (COT y flujos de ETFs) | Comprar cuando los gestores (Managed Money en el COT del oro) están en mínimos de posicionamiento neto y los ETFs han tenido salidas fuertes | Semanas | Aplica el principio del proyecto: "los extremos son contrarios". Los datos del COT del CFTC ya funcionan desde la nube. |

**Conclusión de la literatura:** las caídas por sí solas no son una ventaja suficiente. Lo que mejora los resultados de forma consistente es:
1. un **filtro de régimen o tendencia** (B o G);
2. un **stop basado en la volatilidad** (ATR) en lugar de un porcentaje fijo;
3. **salidas por tiempo** (máximo N días) o por recuperación parcial del máximo;
4. incluir costes reales: spread y swap del CFD.

## 2. Lo que dicen nuestros datos (GC=F, 2006-2026)
- 76 caídas de pico a suelo (zigzag de 5 %). El **57 % son de 5-10 %**, el 29 % de 10-15 %, el 11 % de 15-20 % y el 4 % de 20-30 %. Ningún tramo único llegó al 30 %.
- Los mercados bajistas desde máximo histórico (20 % o más) se componen de varios tramos: −21,9 % (2006), −29,7 % (2008), −44,4 % (2011-2015, tardó 9 años en recuperarse), −21,2 % (2020-2022) y **−33,9 % en 2026, aún en curso**.
- Las caídas de 5-10 % recuperaron siempre el pico anterior (mediana de 39 días). En las de 15-20 %, solo el 63 % lo recuperó, con una mediana de 917 días. **Cuanto más profunda es la caída, más probable es que sea un cambio de régimen y no una corrección.**
- Archivos: `resultados/episodios_caidas.csv`, `resultados/resumen_por_rango.csv` y `resultados/entrada_por_umbral.csv`.

## 3. Contexto actual (noviembre de 2026, fuentes secundarias, **por verificar**)
- Según la prensa, el oro cae más de un 30 % desde su máximo de enero de 2026 (unos 5.595 $ en contado intradía; en nuestro cierre del futuro, 5.318 $). Tocó unos 3.513 $ el 20 de noviembre.
- Causas citadas: la Fed vuelve a subir tipos (3,75-4,00 % y alta probabilidad de subida en diciembre), suben los rendimientos reales (el TIPS a 10 años pasó de 2,66 % a 2,88 % entre el 9 y el 18 de noviembre), el DXY está cerca de 103 (máximo de unos 19 meses), el petróleo sube y aviva la inflación, y hay salidas de ETFs de oro (−20,4 t en la semana del 20 de noviembre).
- Soporte citado: las compras de los bancos centrales.
- **Lectura:** es el tipo de régimen (G negativo) en el que las estrategias de compra tras caídas sin filtro históricamente sufren (comparable a 2013). Por eso el backtest debe medir cuánto se pierde si se compran caídas sin filtro en estos regímenes.

## 4. Plan de backtest (siguiente paso)
1. **Swing (diario)**, desde 2006, sobre GC=F como sustituto de XAUUSD:
   - A: entrada única a −5 %, −10 % y −15 % del máximo de 1 año.
   - E: escalera a −5 % y −10 %.
   - Variantes con filtro: B (tendencia), D (z-score y ATR) y G (rendimiento real y DXY), y H (COT) si da tiempo.
   - Salidas a comparar: stop de 2 o 3 ATR, objetivo de recuperar el 50 % o el 100 % de la caída, y un máximo de 30 días hábiles (horizonte de 1-6 semanas).
2. **Intradía** (60 minutos, últimos ~2 años, limitado por los datos de Yahoo): caída de sesión de más de 1,5 ATR y cierre al final del día.
3. **Costes:** spread de 0,30 $/oz por operación y swap de compra de −6 % anual prorrateado por noche.
4. **Tamaño:** 1 % de riesgo por operación según la distancia al stop.
5. **Métricas:** CAGR, máxima caída, % de aciertos, factor de beneficio, número de operaciones, exposición y resultado por subperiodos (2006-2011 alcista, 2012-2015 bajista, 2016-2025 alcista, 2026 bajista). Validación fuera de muestra: optimizar hasta 2018 y probar desde 2019.

## Fuentes
- SentimenTrader, "Should we buy the dip in gold": https://sentimentrader.com/blog/should-we-buy-the-dip-in-gold
- Kitco (2023), RSI en el oro: https://www.kitco.com/opinion/2023-12-14/who-needs-anything-else-trading-gold-when-theres-rsi
- Algomatic, reversión a la media en un CFD de oro: https://algomatictrading.substack.com/p/strategy-7-a-mean-reversion-gold
- Arthur Hill (StockCharts, 2018), "The dip is your friend": https://c.stockcharts.com/articles/arthurhill/2018/01/systemtrader---the-dip-is-your-friend.html
- Erb, C. y Harvey, C. (2013), "The Golden Dilemma", *Financial Analysts Journal* (relación con los rendimientos reales).
- Connors, L. y Alvarez, C. (2009), *Short Term Trading Strategies That Work* (RSI(2)).
- CNBC (19-11-2026), "Gold's bad year is getting worse": https://www.cnbc.com/2026/11/19/gold-prices-fall-fed-rates-dollar.html
- GoldSilver, perspectivas de noviembre de 2026: https://goldsilver.com/industry-news/article/gold-price-outlook-november-2026/
- Matrix News, caída de más del 34 %: https://web.matrixnews.in/news/ibcaz2axqdtyo/gold-falls-more-than-34-percent-from-january-record-as-recovery-faces-hurdles
- Datos de precios: Yahoo Finance GC=F y GLD, descargados el 30-11-2026.

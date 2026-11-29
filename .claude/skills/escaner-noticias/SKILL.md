---
name: escaner-noticias
description: Escanea y clasifica noticias (GDELT, RSS, comunicados, resultados) para detectar de forma anticipada narrativas y temas emergentes que puedan mover al S&P 500 y al Nasdaq 100 o rotar el dinero institucional. Clasifica cada noticia por canal macro (crecimiento, inflación, política, liquidez, riesgo, sector), dirección, intensidad, novedad y si ya está descontada. Úsala para cualquier escaneo de noticias, detección de narrativas o análisis de titulares.
---

# Escáner de noticias anticipadas

## Principio
La ventaja **no** está en una noticia suelta: esa ya la vio todo el mercado. Está en:
1. **Agregación:** muchas señales débiles que apuntan en la misma dirección.
2. **Novedad:** temas que *aceleran* en volumen de cobertura. Glasserman, Mamaysky y Qin muestran que la novedad o entropía del texto predice retornos mejor que el sentimiento y que el índice EPU.
3. **Validación:** si una narrativa no se refleja en precio ni en flujos, es temprana o es ruido. Si ya está en el precio, probablemente está descontada.

## Esquema de clasificación (por noticia)
Devuelve un JSON por noticia:
```json
{
  "titulo": "...", "fuente": "...", "fecha": "YYYY-MM-DD",
  "canal": "crecimiento|inflacion|politica_monetaria|liquidez|riesgo_geopolitico|politica_fiscal_comercial|tecnologia_IA|energia|credito|resultados",
  "direccion_crecimiento": -2..2, "direccion_inflacion": -2..2, "direccion_tipos": -2..2,
  "impacto_SPX": -2..2, "impacto_NDX": -2..2,
  "sectores_afectados": ["XLK","SMH","XLE",...],
  "es_dato_oficial": true|false,
  "sorpresa_vs_consenso": "arriba|abajo|en_linea|n/a",
  "novedad": "nuevo|acelerando|conocido",
  "probablemente_descontado": true|false,
  "confianza": 0..1,
  "razonamiento": "1-2 frases"
}
```
Reglas:
- La **dirección** se mide contra las expectativas, no en términos absolutos.
- Las opiniones y columnas tienen menos peso que los datos oficiales, la política o los resultados.
- Fuentes de baja calidad o rumores: confianza ≤ 0,3.
- No dupliques la misma historia de varios medios: agrúpala y cuenta su **amplitud de cobertura**.

## Agregación semanal
1. Agrupa por **tema o narrativa** (por ejemplo "aranceles a semiconductores", "capex de IA", "estrés en crédito privado", "precio del petróleo por Oriente Medio").
2. Para cada tema calcula:
   - Volumen: artículos de esta semana frente a la media de 4 semanas (**aceleración**).
   - Tono medio y su cambio.
   - Impacto neto ponderado sobre SPX y NDX.
3. **Alertas:**
   - 🟡 Tema emergente: volumen ×2 frente a la media y tono que cambia de signo.
   - 🔴 Narrativa de riesgo acelerando con confirmación en el mercado (crédito, VIX o sector).
   - 🔵 Divergencia: narrativa fuerte sin reacción del precio, o al revés.

## Fuentes y consultas
- **GDELT DOC 2.0** (gratis, sin clave, ventana de 3 meses): `pip install gdeltdoc`. Modos útiles: `timelinevolraw` (volumen) y `timelinetone` (tono). Consultas de ejemplo:
  - `"Federal Reserve" (inflation OR "rate hike" OR "rate cut")`
  - `(Nvidia OR semiconductor OR "AI capex" OR "data center")`
  - `(recession OR layoffs OR "jobless claims")`
  - `(tariff OR "trade war" OR "export controls")`
  - `("oil price" OR OPEC OR "Strait of Hormuz")`
  - `("private credit" OR "credit spread" OR default OR "bank stress")`
- RSS: Fed, Tesoro, BLS, BEA, Reuters o AP de negocios, notas de prensa de resultados de la Mag7.
- Índices de incertidumbre: EPU (policyuncertainty.com) y riesgo geopolítico GPR (matteoiacoviello.com/gpr.htm).
- Resultados: lenguaje en las conferencias de las Mag7 y de los semiconductores ("demanda", "guidance", "capex", "pedidos", "precios").

## Salida esperada
```
NARRATIVAS (semana): 
1. <tema> — volumen x<a>, tono <Δ>, impacto SPX <..> NDX <..>, novedad <..>, ¿confirmado por mercado? <sí/no/parcial>
...
ALERTAS: ...
PUNTUACIÓN NARRATIVA NETA: SPX <−2..+2>, NDX <−2..+2>
```

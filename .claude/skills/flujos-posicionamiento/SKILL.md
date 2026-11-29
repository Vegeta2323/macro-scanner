---
name: flujos-posicionamiento
description: Mide hacia dónde va el dinero institucional y cuán posicionado está el mercado en el S&P 500 y el Nasdaq 100. Cubre flujos de ETFs (SPY, VOO, QQQ, sectoriales, bonos, oro), CFTC COT (futuros E-mini S&P y Nasdaq), estructura de plazos del VIX, put/call y encuestas de sentimiento (AAII, NAAIM, BofA FMS). Úsala cuando se pregunte por flujos, posicionamiento, sentimiento, extremos o rotación del dinero.
---

# Flujos y posicionamiento

## Principio
- Los **flujos** dicen la dirección del dinero: hay que seguirlos cuando confirman el régimen y el precio.
- El **posicionamiento** dice cuánto combustible queda: en **extremos** se lee como señal contraria, en zonas intermedias no da señal.

## 1. Flujos de ETFs (diario, T+1)
- Flujo ≈ Δ acciones en circulación × NAV. Fuentes: etf.com fund flows, emisores, o cálculo propio.
- Universo de seguimiento:
  - Índices: SPY, VOO, IVV, QQQ, RSP (S&P equiponderado).
  - Sectores: XLK, SMH, XLC, XLY, XLF, XLE, XLI, XLV, XLP, XLU, XLRE, XLB.
  - Refugios: TLT, IEF, SHY/BIL/SGOV (cash), GLD, UUP.
  - Riesgo: HYG/JNK, EEM, IWM.
- Señal: flujo acumulado de 4 semanas como % de los activos y *z-score* a 1 año. **Rotación** = el ranking relativo entre sectores y refugios.
- Cuidado: hay ruido por creaciones y reembolsos ligados a operaciones institucionales puntuales y por los cierres de mes o trimestre. Exige persistencia de al menos 2-3 semanas.

## 2. CFTC Commitments of Traders: Traders in Financial Futures (semanal: datos del martes, publicados el viernes)
- Contratos: **E-mini S&P 500** y **E-mini Nasdaq-100** (CME).
- Categorías:
  - **Asset Managers:** dinero real o institucional, de tendencia lenta.
  - **Leveraged Funds:** hedge funds y CTAs. Rápidos; sus extremos son contrarios.
  - Dealers: el lado contrario.
- Métrica: posición neta / interés abierto, percentil a 3 años. Por encima del percentil 90 o por debajo del 10 es extremo.
- Acceso: API Socrata en `publicreporting.cftc.gov` (conjunto TFF futures-only; verifica el ID del dataset y el código de contrato al implementarlo).

## 3. Volatilidad y opciones (diario)
- Estructura de plazos del VIX: `^VIX9D`, `^VIX`, `^VIX3M`. Un VIX/VIX3M > 1 (*backwardation*) indica estrés agudo, y suele marcar capitulación cerca de los mínimos.
- VVIX, SKEW `^SKEW`.
- Put/call de equity (CBOE): extremos altos tienden a ser contrarios alcistas, extremos bajos señal de complacencia.
- Concepto de exposición gamma de los dealers: con gamma negativa los movimientos se amplifican. Solo como contexto si hay datos disponibles.
- Fondos de control de volatilidad y CTAs: cuando la volatilidad realizada sube, reducen exposición de forma mecánica. Es flujo forzado.

## 4. Encuestas de sentimiento
- **AAII** (semanal, minoristas): spread alcistas − bajistas, extremos contrarios.
- **NAAIM Exposure Index** (semanal, gestores activos).
- **BofA Global Fund Manager Survey** (mensual): nivel de cash (> 5 % se ha leído históricamente como contrario alcista y < 4 % como señal de venta), "operación más concurrida" y riesgo de cola.
- Fear & Greed de CNN, solo como referencia secundaria.

## 5. 13F (trimestral, hasta 45 días de retraso)
- Solo para confirmar tendencias lentas (por ejemplo, si los institucionales aumentan o reducen la Mag7). No sirve para *timing*.

## Puntuación (−2 a +2 por índice)
- Flujos (dirección, peso 0,5) + posicionamiento contrario (peso 0,5).
- Ejemplo: entradas fuertes en QQQ (+) con Leveraged Funds en el percentil 95 largo en NQ (−) → "flujos a favor, pero posicionamiento saturado: riesgo de reversión".

## Salida esperada
```
FLUJOS (4s): SPY .., QQQ .., RSP .., sectores top/bottom: ..., refugios: ...
COT ES/NQ: AssetMgr pct .., LevFunds pct .. (Δ semana)
VIX: .. | VIX/VIX3M .. | put/call ..
Sentimiento: AAII .., NAAIM .., FMS cash ..
PUNTUACIÓN: SPX <..>, NDX <..> — lectura: ...
```

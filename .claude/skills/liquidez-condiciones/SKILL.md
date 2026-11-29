---
name: liquidez-condiciones
description: Evalúa la liquidez del sistema y las condiciones financieras (liquidez neta de la Fed, rendimientos reales, dólar, spreads de crédito, volatilidad de bonos, índices de condiciones financieras) y su impacto en el S&P 500 y el Nasdaq 100. Úsala cuando se pregunte por la "marea" de liquidez, el balance de la Fed, la TGA, el repo inverso, QT/QE, el crédito o el estrés financiero.
---

# Liquidez y condiciones financieras

La liquidez es la "marea" que levanta o hunde a todos los activos. En el horizonte swing, los **cambios** de liquidez y de condiciones financieras suelen anticipar los movimientos de la renta variable.

## Componentes y series

### 1. Liquidez neta de la Fed
`Liquidez neta = WALCL − WTREGEN − RRPONTSYD` (en miles de millones; ojo con las unidades: WALCL y WTREGEN vienen en millones, RRPONTSYD en miles de millones).
- Usa los **miércoles**, que es cuando se observan las tres series.
- Señal: cambio a 4 y 13 semanas, y la dirección.
- Es una convención de mercado, no una serie oficial. Omite otros pasivos.
- **Contexto 2026:** con el RRP prácticamente en cero ya no hay colchón. Las subidas de la TGA (emisión del Tesoro, fechas de impuestos) drenan **reservas** directamente. Vigila las reservas bancarias `WRESBAL`.
- Calendario relevante: anuncios trimestrales de refinanciación del Tesoro (QRA), fechas de impuestos (abril, junio, septiembre, enero), cambios en el ritmo de QT.

### 2. Rendimientos reales y nominales
- Real a 10 años `DFII10`: es el factor de valoración nº 1 para NDX.
- Nominal a 10 años `DGS10` y a 2 años `DGS2`. Pendiente `T10Y2Y` y `T10Y3M`.
- Descomposición: ¿sube el rendimiento por crecimiento (rendimiento real ↑ con breakevens estables), por inflación (breakevens ↑) o por prima de plazo? Un 10 años que sube por prima de plazo o real es negativo para la renta variable.
- Subastas del Tesoro: una subasta con *tail* (demanda débil) es señal de estrés de duración.

### 3. Dólar
- Índice amplio `DTWEXBGS`, DXY (`DX-Y.NYB`). Un dólar fuerte endurece las condiciones globales.

### 4. Crédito
- HY OAS `BAMLH0A0HYM2` e IG OAS `BAMLC0A0CM`.
- Señal: cambio a 4 semanas y percentil a 3 años. El crédito suele girar **antes** que la renta variable. Si el SPX marca máximos mientras el HY se amplía, hay **divergencia de alerta**.
- Ratio HYG/IEF en yfinance como versión diaria.

### 5. Volatilidad y estrés
- VIX `^VIX` (o `VIXCLS`), MOVE `^MOVE` (volatilidad de bonos: un MOVE alto suele contagiar al equity).
- Chicago Fed NFCI `NFCI` (> 0 = más restrictivo que el promedio) y St. Louis FSI `STLFSI4`.

## Puntuación de liquidez (−2 a +2)
Suma de componentes, cada uno de −1 a +1 según dirección y percentil:
- Liquidez neta a 4 semanas ↑ → +, ↓ → −
- Real a 10 años, 4 semanas: ↓ → +, ↑ rápido → −
- Dólar a 4 semanas: ↓ → +, ↑ → −
- HY OAS a 4 semanas: comprimiendo → +, ampliando → −
- MOVE/VIX: bajando y bajo → +, subiendo por encima del percentil 80 → −

Normaliza el resultado al rango [−2, +2] y explica qué componente lo domina.

## Salida esperada
```
LIQUIDEZ / CONDICIONES: <puntuación> (<expansiva | neutral | restrictiva>, tendencia <mejorando | empeorando>)
- Liquidez neta: $X bn (Δ4s: ...) — motor: TGA/QT/RRP
- Real a 10 años: X% (Δ4s: ... pb) → impacto NDX
- HY OAS: X pb (Δ4s, percentil)
- Dólar, VIX, MOVE, NFCI: ...
Divergencias: ...
```

---
name: macro-regime
description: Clasifica el régimen macroeconómico (crecimiento × inflación, medidos contra lo esperado) y traduce qué implica para el S&P 500 y el Nasdaq 100 y hacia qué vehículos tiende a rotar el dinero. Úsala cuando haya que determinar en qué fase del ciclo estamos, interpretar datos macro (PMI, empleo, CPI, GDPNow) o evaluar si el entorno favorece a la renta variable.
---

# Régimen macro: crecimiento × inflación

Combina tres marcos: los 4 cuadrantes del All Weather de Bridgewater, el Investment Clock de Merrill Lynch y el Business Cycle Approach de Fidelity. Todos parten de la misma idea: **los activos responden a cambios en el crecimiento y la inflación *relativos a lo esperado***.

## Procedimiento

1. **Mide el impulso del crecimiento.** Para cada indicador calcula el nivel, el cambio a 3 meses y el *z-score* a 3 años. Pondera más la **dirección** (la segunda derivada).
2. **Mide el impulso de la inflación** con el mismo método.
3. **Mide la sorpresa:** dato publicado menos consenso. Si no hay consenso disponible, usa el cambio frente a la tendencia de 3 meses como aproximación y dilo.
4. **Asigna el cuadrante con una probabilidad.** No basta con decir "estamos en X": por ejemplo, "60 % sobrecalentamiento, 30 % estanflación".
5. **Identifica la transición más probable** en las próximas 4-12 semanas y qué dato la confirmaría o la invalidaría.
6. **Traduce a SPX y NDX** con `references/playbook.md`.

## Indicadores (IDs de FRED cuando existen)

**Crecimiento (adelantados primero):**
- Solicitudes de desempleo iniciales `ICSA` (semanal, el más rápido) y continuas `CCSA`. Que la media de 4 semanas suba más de 15 % desde su mínimo es una alerta.
- GDPNow, Atlanta Fed `GDPNOW`.
- PMI e ISM: manufacturero y servicios, *nuevos pedidos menos inventarios*. El ISM ya no está en FRED: usar la nota de prensa del ISM o el PMI de S&P Global.
- Permisos de construcción `PERMIT`, ventas minoristas `RSAFS`, producción industrial `INDPRO`.
- Regla de Sahm en tiempo real `SAHMREALTIME` (≥ 0,5 = señal de recesión).
- Sentimiento del consumidor de Michigan `UMCSENT`.
- Mercado: ratio cobre/oro (`HG=F` / `GC=F`), pendiente 10a−3m `T10Y3M`, 10a−2a `T10Y2Y`.

**Inflación:**
- CPI `CPIAUCSL`, CPI subyacente `CPILFESL`, PCE subyacente `PCEPILFE`. Usar la variación anualizada a 3 meses y a 6 meses, no solo la interanual.
- Expectativas: breakeven a 10 años `T10YIE`, forward 5a5a `T5YIFR`, expectativas de Michigan `MICH`.
- Precios pagados del ISM, petróleo WTI `DCOILWTICO`, salarios (Atlanta Fed Wage Tracker).
- Nowcast de inflación de la Cleveland Fed.

## Reglas de clasificación (punto de partida, ajustable)
- Puntuación de crecimiento = media de los *z-scores* de la dirección de los indicadores de crecimiento.
- Puntuación de inflación = lo mismo con los indicadores de inflación.
- Crecimiento > 0 e inflación < 0 → **Recuperación / Goldilocks**
- Crecimiento > 0 e inflación > 0 → **Sobrecalentamiento**
- Crecimiento < 0 e inflación > 0 → **Estanflación**
- Crecimiento < 0 e inflación < 0 → **Desaceleración / Reflación pendiente**
- Si |puntuación| < 0,25 en un eje, ese eje se considera **neutral o en transición**. Hay que decirlo así, sin forzar el cuadrante.

## Salida esperada
```
RÉGIMEN: <cuadrante> (prob. ~X%) | Transición probable: <cuadrante> (prob. ~Y%)
Crecimiento: <puntuación> <↑/↓> — impulsores: ...
Inflación: <puntuación> <↑/↓> — impulsores: ...
Qué lo confirmaría / invalidaría en las próximas semanas: <datos y fechas>
Implicación histórica para SPX / NDX: ... (información, no recomendación)
```

## Errores comunes que debes evitar
- Confundir un nivel alto con una dirección: un CPI alto pero desacelerando es "inflación ↓".
- Ignorar las revisiones de datos.
- Dar por hecho que el régimen dura. Los regímenes se *anticipan*: el mercado se mueve antes de que el dato confirme.
- En 2025 muchos indicadores clásicos de desaceleración dieron falsas alarmas. Exige confluencia con el mercado y el crédito.

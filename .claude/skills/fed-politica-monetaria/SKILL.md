---
name: fed-politica-monetaria
description: Analiza la comunicación y las expectativas de política monetaria (Fed y, secundariamente, BCE/BoJ). Puntúa el tono halcón/paloma de comunicados, minutas, discursos y conferencias, lo compara con lo que descuentan los futuros y estima el impacto sobre los rendimientos, el NDX y el SPX. Úsala ante la FOMC, discursos de miembros de la Fed, datos de CPI/PCE/empleo o preguntas sobre tipos.
---

# Política monetaria: lectura halcón/paloma frente a lo descontado

## Por qué importa
- La investigación muestra que el **tono halcón sobre la inflación futura** en las minutas sube los rendimientos a 2, 5 y 10 años (Warwick, 2026). Lo que mueve el precio es el **componente sorpresa** frente a lo esperado (Kansas City Fed).
- El sentimiento genérico (positivo/negativo) **no sirve**: "el desempleo bajó" es una frase negativa léxicamente pero halcón en sustancia. Hay que clasificar en **halcón ↔ paloma** (*Trillion Dollar Words*). Los LLM lo hacen mejor que los diccionarios.

## Procedimiento para cada comunicación
1. **Fuente y peso:** comunicado o conferencia de la FOMC (máximo) > minutas > presidente > vicepresidente y presidente de la Fed de NY > gobernadores > presidentes regionales con voto > sin voto.
2. **Clasifica frase por frase** en una escala de −2 (muy paloma) a +2 (muy halcón), con su tema (inflación, empleo, crecimiento, estabilidad financiera, balance) y su **tiempo verbal** (sobre el futuro pesa más que sobre el pasado).
3. **Puntuación agregada** = media ponderada. Compárala con la comunicación anterior del mismo emisor (el **cambio** es la señal).
4. **Contrasta con lo descontado:**
   - Probabilidades de CME FedWatch o futuros de fondos federales para las próximas 2-3 reuniones.
   - Rendimiento a 2 años `DGS2` frente al tipo de fondos federales `DFF`. Si el 2 años está por encima de los fondos, el mercado espera subidas.
   - Puntos del *dot plot* (SEP) frente a la curva de futuros.
   - Sorpresa = tono observado frente a tono implícito en el precio. Un comunicado halcón cuando ya se descontaban subidas puede ser neutral para el mercado.
5. **Reacción del mercado** (ventana de 30-60 minutos y del día): 2 años, 10 años, real, dólar, QQQ y SPY. Si la reacción contradice el tono, lo que manda es el precio.

## Calendario que se vigila siempre
- Reuniones de la FOMC (la de diciembre trae SEP y dots), minutas (3 semanas después), Jackson Hole, testimonio semestral ante el Congreso.
- Datos que mueven a la Fed: CPI, PCE, empleo (NFP), JOLTS, ECI, solicitudes semanales.
- Periodo de silencio (*blackout*): 2 sábados antes de la FOMC hasta el día después. En ese periodo el texto relevante es el de la prensa ("Fed whisperers", por ejemplo Nick Timiraos en el WSJ).

## Fuentes
- federalreserve.gov: comunicados, minutas, discursos (RSS: `https://www.federalreserve.gov/feeds/`).
- CME FedWatch (probabilidades), FRED (`DFF`, `DGS2`, `SOFR`).

## Salida esperada
```
POLÍTICA MONETARIA: tono <+X halcón | −X paloma> (Δ frente al anterior: ...)
Descontado: próxima FOMC <fecha> — P(subida)=..%, P(mantener)=..%, P(recorte)=..%
Sorpresa estimada: <halcón | paloma | en línea>
Reacción: 2a ..pb, real 10a ..pb, DXY ..%, QQQ ..%, SPY ..%
Eventos próximos 2-6 semanas: ...
Implicación histórica: una sorpresa halcón suele pesar más en NDX (duración larga) que en SPX.
```

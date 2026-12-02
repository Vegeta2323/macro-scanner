# Robot intradía de experimento: `FXIntra_EA.mq4`

*Segundo robot, separado de `OroDolarEA`, para **comparar resultados en demo**. Opera velas de 1 hora de USDJPY y EURUSD. No es una recomendación: con 22 años de datos su ventaja es pequeña (ver `oro/informe_intradia_fx.md`). Solo demo.*

> **Estado:** escrito en MQL4, **no compilado ni probado**. Hay que compilarlo en MetaEditor (F7).

## Estrategias (todas con la vela de 1 hora cerrada, orden de mercado a la apertura siguiente, sin cierre al final del día)
| | Dirección | Entrada | Stop | Objetivo | Tiempo máx. |
|---|---|---|---|---|---|
| **JO** | Compra USDJPY | Cierre rompe el máximo de la vela de las 07:00 UTC (entre 08 y 11 UTC) | 2 ATR | 4R | 24 velas |
| **JD** | Compra USDJPY | Cierre rompe el máximo de las 20 velas anteriores | 2 ATR | 4R | 24 velas |
| **JM** | Compra USDJPY | Cierre rompe el máximo de las 55 velas anteriores, entre 07 y 16 UTC | 2 ATR | 4R | 48 velas |

**v1.10 (2-12-2026):** solo **una compra de USDJPY abierta a la vez** entre JO, JD y JM (si coinciden, entra JM, luego JO, luego JD) y stop de **2 ATR**. Input opcional `TopeCompraUSDJPY` (0 = desactivado) para no comprar por encima de un precio, por ejemplo en zona de intervención.
| **EO** | **Venta EURUSD** | Cierre rompe el mínimo de la vela de las 07:00 UTC (entre 08 y 11 UTC) | 2 ATR | 4R | 24 velas |

Hora del servidor LiteFinance = UTC+2 en invierno y UTC+3 en verano. El robot hace la conversión solo (`DesfaseInvierno = 2`).
Ejemplo: las 08-11 UTC son las **10:00-13:00** del servidor en invierno.

## Instalación (en el MT4 del servidor)
1. **F4** (MetaEditor) → File → New → **Expert Advisor (template)** → nombre `FXIntraEA` → borra todo y pega el código de https://raw.githubusercontent.com/Vegeta2323/macro-scanner/ccr-57f62d56-wqq1bt/oro/mt4/FXIntra_EA.mq4 → **F7** debe decir 0 errors. **No recompiles `OroDolarEA.mq4`** (le quitaría el robot del gráfico).
2. En MT4: **File → New Chart → USDJPY**, ponle **H1**. Es un gráfico nuevo, distinto del XAUUSD del robot diario.
3. Arrastra `FXIntraEA` desde **Navigator → Expert Advisors** a ese gráfico USDJPY H1. Pestaña **Common**: marca **Allow live trading**. **Inputs**: déjalo como está (`RiesgoPct = 0,25`). OK.
4. Comprueba la carita sonriente y el panel arriba a la izquierda. En **Experts** debe salir `FXIntra_EA iniciado… desfase servidor-UTC ahora = 2 h`.

## Cómo comparar con el robot diario
- Cada operación lleva el comentario **`FXI JO`, `FXI JD`, `FXI JM` o `FXI EO`**; las del robot diario, `ORO-EA D`, `ORO-EA E`, etc. Los números mágicos son distintos.
- En el Terminal → **Account History**: clic derecho → **Custom period** (para elegir fechas) y ordena por **Comment**.
- Para un informe completo: clic derecho → **Save as Detailed Report** (HTML). Puedes mandármelo y lo comparo con el backtest.
- `senales_referencia_intradia.csv` lista las operaciones que habría hecho el backtest desde 2025 (con hora del servidor). Sirve para comprobar que las entradas coinciden.

## Qué esperar
- El backtest (22 años) da entre +0,08 y +0,18 R por operación, 30-37 % de acierto y rachas de 14-18 pérdidas. En unas semanas habrá **pocas** operaciones: la comparación será ruidosa. Hacen falta al menos 2-3 meses y varias decenas de operaciones para sacar conclusiones.
- Con la demo de 10.000 USD y 0,25 %, cada operación arriesga unos 25 $ (lote ≈ 0,17 en USDJPY y EURUSD).
- Con 500 USD y 0,25 % el lote calculado sería menor al mínimo y no abriría nada (a menos que pongas `UsarLoteMinimo = true`, que arriesga ≈ 0,3 %).
- **Freno:** 10 % de caída del equity desde su máximo. Si el robot diario y este comparten cuenta, el equity cuenta los dos.
- Riesgo total si coinciden todas las posiciones: robot diario hasta 12 % (6 × 2 %) + este hasta 1 % (4 × 0,25 %).

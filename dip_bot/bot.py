"""Robot simulado de compra en caídas del S&P 500 (sin broker: las órdenes se simulan al cierre).

Uso:
  python dip_bot/bot.py                 procesa las sesiones nuevas y guarda el estado
  python dip_bot/bot.py --init          crea el estado inicial (máximo histórico y niveles de la caída en curso)
  python dip_bot/bot.py --replay 2006-12-01 2026-11-27   reproduce la estrategia sobre la historia (no guarda nada)

Por cada cruce de nivel imprime una línea `ALERTA ...`. La última línea es `RESULTADO_JSON {...}` con `alertas`
(cruces de nivel con el monto que indica la regla) y `avisos` (todos los eventos COMPRA / NIVEL).
Simulación de la estrategia definida por el usuario; no es una recomendación de inversión.
"""
import argparse, csv, json, sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import pandas as pd
import yfinance as yf
from engine import new_state, step

HERE = Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text())
STATE, OPS, EVS, STATUS = HERE / "state.json", HERE / "operaciones.csv", HERE / "eventos.csv", HERE / "estado.md"
BASE = HERE / "state_inicial.json"   # punto de partida fijo: el libro se reconstruye desde aquí en cada ejecución
NY = ZoneInfo("America/New_York")


def market(start: str, end: str | None = None) -> pd.DataFrame:
    end_x = (pd.Timestamp(end) + timedelta(days=1)).date().isoformat() if end else None
    spx = yf.download(CFG["indice"], start=start, end=end_x, auto_adjust=False, progress=False)["Close"].squeeze()
    h = yf.Ticker(CFG["etf"]).history(start=start, end=end_x, auto_adjust=False, actions=True)
    h.index = h.index.tz_localize(None).normalize()
    irx = yf.download(CFG["tasa"], start=start, end=end_x, auto_adjust=False, progress=False)["Close"].squeeze()
    df = pd.DataFrame({"spx": spx, "spy": h["Close"], "div": h.get("Dividends", 0.0)})
    df["irx"] = irx.reindex(df.index).ffill().bfill()
    df = df.dropna(subset=["spx", "spy"])
    df["div"] = df["div"].fillna(0.0)
    if df.empty:
        raise RuntimeError("No se pudieron descargar precios de Yahoo Finance")
    return df


def run_days(st, df, after=None):
    events = []
    for d, r in df.iterrows():
        ds = d.date().isoformat()
        if after and ds <= after:
            continue
        events += step(st, CFG, ds, float(r.spx), float(r.spy), float(r.irx), float(r["div"]))
    return events


def build_alerts(ev, st):
    """Una alerta por sesión en la que el S&P 500 cruzó uno o más niveles de caída.
    Describe lo que indica la regla definida por el usuario; no es una recomendación."""
    out = []
    for d in sorted({e["fecha"] for e in ev if e["tipo"] == "NIVEL"}):
        niveles = [e for e in ev if e["tipo"] == "NIVEL" and e["fecha"] == d]
        orden = next((e for e in ev if e["tipo"] == "ORDEN" and e["fecha"] == d), None)
        n0 = niveles[0]
        monto = orden["monto"] if orden else 0.0
        reserva = orden["reserva_antes"] if orden else 0.0
        pct = monto / reserva if reserva > 0 else 0.0
        nombres = " y ".join(n["nivel"] for n in niveles)
        pend = [f"-{round(t * 100)}%" for (t, _), h in zip(CFG["niveles"], st["hit"]) if not h]
        msg = (f"El S&P 500 cruzó tu nivel {nombres} el {d}: está {n0['caida']:.2%} bajo su máximo "
               f"({n0['indice']:,.2f} frente a {n0['maximo']:,.2f}). Según tu regla corresponde invertir en SPY "
               f"el {pct:.1%} de la reserva: ${monto:,.2f} de ${reserva:,.2f} (plan de ${CFG['aporte_mensual']:,.0f} al mes). "
               + (f"Niveles pendientes: {', '.join(pend)}." if pend else "Ya no quedan niveles: los aportes siguientes van completos a SPY."))
        out.append(dict(fecha=d, niveles=[n["nivel"] for n in niveles], caida=n0["caida"], indice=n0["indice"],
                        maximo=n0["maximo"], monto=monto, porcentaje_reserva=round(pct, 4), reserva=reserva,
                        pendientes=pend, mensaje=msg))
    return out


def value(p, spy):
    return p["cash"] + p["shares"] * spy


def init():
    hist = market("1990-01-01")
    last = hist.index[-1]
    ath = float(hist["spx"].max())
    # niveles ya cruzados en la caída en curso: se marcan como usados (la reserva empieza vacía)
    since_peak = hist.loc[hist["spx"].idxmax():, "spx"]
    worst = float(since_peak.min() / ath - 1)
    hit = [worst <= -t for t, _ in CFG["niveles"]]
    st = new_state(CFG, ath=ath, hit=hit)
    st["last_date"] = last.date().isoformat(); st["last_month"] = st["last_date"][:7]
    st["inicio"] = st["last_date"]; st["dd"] = float(hist["spx"].iat[-1] / ath - 1)
    STATE.write_text(json.dumps(st, indent=1, ensure_ascii=False))
    for f, head in ((OPS, ["fecha", "monto", "precio", "acciones", "motivo"]),
                    (EVS, ["fecha", "tipo", "detalle"])):
        if not f.exists():
            with f.open("w", newline="") as fh:
                csv.writer(fh).writerow(head)
    print(f"Estado inicial al {st['last_date']}: máximo {ath:,.2f}, caída actual {st['dd']:.2%}, peor {worst:.2%}, "
          f"niveles usados {hit}. Primer aporte: primer día hábil del mes siguiente.")


def compute(st, df, hoy):
    """Reproduce todas las sesiones posteriores al estado base. Las alertas incluyen solo los cruces de nivel de la
    última sesión y solo si esa sesión es la de hoy (hora de Nueva York): así un cruce avisa una vez, sin depender
    de que el estado se haya guardado en la ejecución anterior."""
    ev = run_days(st, df, after=st["last_date"])
    ultima = df.index[-1].date().isoformat()
    alertas = [a for a in build_alerts(ev, st) if a["fecha"] == ultima == hoy]
    return ev, alertas


def daily(hoy=None):
    st = json.loads((BASE if BASE.exists() else STATE).read_text())
    df = market((pd.Timestamp(st["last_date"]) - timedelta(days=10)).date().isoformat())
    hoy = hoy or datetime.now(NY).date().isoformat()
    ev, alertas = compute(st, df, hoy)
    spy = float(df["spy"].iat[-1])
    with OPS.open("w", newline="") as fh:   # se reescriben completos: el libro se reconstruye en cada ejecución
        w = csv.writer(fh)
        w.writerow(["fecha", "monto", "precio", "acciones", "motivo"])
        for e in ev:
            if e["tipo"] == "COMPRA":
                w.writerow([e["fecha"], e["monto"], e["precio"], e["acciones"], e["motivo"]])
    with EVS.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["fecha", "tipo", "detalle"])
        for e in ev:
            w.writerow([e["fecha"], e["tipo"], json.dumps({k: v for k, v in e.items() if k not in ("fecha", "tipo")}, ensure_ascii=False)])
    STATE.write_text(json.dumps(st, indent=1, ensure_ascii=False))
    v, vd = value(st, spy), value(st["dca"], spy)
    lv = ", ".join(f"-{round(t * 100)}% {'usado' if h else 'pendiente'}" for (t, _), h in zip(CFG["niveles"], st["hit"]))
    STATUS.write_text(
        f"# Robot simulado de caídas del S&P 500\n\n"
        f"*Simulación de la estrategia «{CFG['estrategia']}». Órdenes simuladas, sin broker ni dinero real. No es recomendación de inversión.*\n\n"
        f"| Dato | Valor |\n|---|---|\n"
        f"| Última sesión | {st['last_date']} |\n| Inicio | {st.get('inicio')} |\n"
        f"| Caída del S&P 500 desde su máximo ({st['ath']:,.2f}) | {st['dd']:.2%} |\n| Niveles | {lv} |\n"
        f"| Aportado | ${st['contributed']:,.2f} |\n| Valor de la cartera | ${v:,.2f} |\n"
        f"| Acciones de SPY | {st['shares']:.6f} |\n| Reserva en efectivo | ${st['cash']:,.2f} |\n"
        f"| Orden pendiente para el próximo cierre | ${st['pending']:,.2f} |\n"
        f"| Cartera DCA de referencia | ${vd:,.2f} |\n| Diferencia contra DCA | {(v / vd - 1) if vd else 0:+.2%} |\n")
    avisos = [e for e in ev if e["tipo"] in ("COMPRA", "NIVEL") and e["fecha"] == st["last_date"]]
    print(f"Sesiones procesadas hasta {st['last_date']}. Eventos: {len(ev)}. Valor ${v:,.2f} | DCA ${vd:,.2f}")
    for al in alertas:
        print("ALERTA " + al["mensaje"])
    print("RESULTADO_JSON " + json.dumps(dict(ultima_sesion=st["last_date"], alertas=alertas, avisos=avisos, valor=round(v, 2),
                                              reserva=round(st["cash"], 2), caida=round(st["dd"], 4)), ensure_ascii=False))


def replay(start, end):
    pre = market("1990-01-01", end)
    st = new_state(CFG, ath=float(pre.loc[:pd.Timestamp(start) - timedelta(days=1), "spx"].max()))
    ev = run_days(st, pre.loc[start:end])
    spy = float(pre["spy"].iat[-1])
    print(f"Replay {start}..{end}: aportado ${st['contributed']:,.0f}  valor ${value(st, spy):,.2f}  "
          f"DCA ${value(st['dca'], spy):,.2f}  compras {sum(e['tipo'] == 'COMPRA' for e in ev)}")
    return value(st, spy), value(st["dca"], spy)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--replay", nargs=2, metavar=("INICIO", "FIN"))
    ap.add_argument("--hoy", metavar="AAAA-MM-DD", help="fecha que se considera hoy (pruebas); por defecto, Nueva York")
    a = ap.parse_args()
    if a.replay:
        replay(*a.replay)
    elif a.init or not STATE.exists():
        init()
    else:
        daily(a.hoy)

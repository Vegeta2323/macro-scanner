"""Regla de un día de la estrategia de caídas. Misma lógica que dip_strategy/backtest.run:
señal al cierre, orden ejecutada al cierre de la sesión siguiente, efectivo a tasa de T-Bills."""


def new_state(cfg, ath=0.0, hit=None):
    n = len(cfg["niveles"])
    return dict(cash=0.0, shares=0.0, contributed=0.0, pending=0.0, months_waiting=0, ath=ath,
                hit=list(hit) if hit else [False] * n, last_date=None, last_month=None,
                dca=dict(cash=0.0, shares=0.0))


def step(st, cfg, date, spx, spy, irx, dividend=0.0):
    """Procesa una sesión. Devuelve la lista de eventos (dicts). Modifica st."""
    ev = []
    fee = cfg["comision"]
    g = (1 + irx / 100) ** (1 / 252)
    st["cash"] *= g
    # 1) orden pendiente de ayer -> se ejecuta al cierre de hoy
    if st["pending"] > 0:
        amt = min(st["pending"], st["cash"])
        sh = amt * (1 - fee) / spy
        st["shares"] += sh; st["cash"] -= amt
        ev.append(dict(tipo="COMPRA", fecha=date, monto=round(amt, 2), precio=round(spy, 2), acciones=round(sh, 6),
                       motivo=st.get("pending_reason", "reserva")))
        st["pending"] = 0.0; st["pending_reason"] = None
    # 2) dividendos reinvertidos al cierre (equivale al precio ajustado del backtest)
    if dividend > 0:
        for p in (st, st["dca"]):
            p["shares"] += p["shares"] * dividend / spy
    # 3) aporte del primer día hábil del mes
    month = date[:7]
    new_month = month != st["last_month"]
    if new_month:
        st["last_month"] = month
        a = cfg["aporte_mensual"]
        st["cash"] += a; st["contributed"] += a; st["months_waiting"] += 1
        direct = a * cfg["fraccion_dca"]
        if direct > 0:
            sh = direct * (1 - fee) / spy
            st["shares"] += sh; st["cash"] -= direct
            ev.append(dict(tipo="COMPRA", fecha=date, monto=round(direct, 2), precio=round(spy, 2), acciones=round(sh, 6),
                           motivo="aporte mensual (parte DCA)"))
        d = st["dca"]  # cartera DCA de referencia, para comparar
        d["shares"] += a * (1 - fee) / spy
    # 4) drawdown y niveles
    st["ath"] = max(st["ath"], spx)
    dd = spx / st["ath"] - 1
    levels = cfg["niveles"]
    if dd >= 0:
        st["hit"] = [False] * len(levels)
    new = [k for k, (t, _) in enumerate(levels) if not st["hit"][k] and dd <= -t]
    order, reason = 0.0, None
    if new:
        remaining = sum(w for k, (_, w) in enumerate(levels) if not st["hit"][k])
        wsum = sum(levels[k][1] for k in new)
        for k in new:
            st["hit"][k] = True
            ev.append(dict(tipo="NIVEL", fecha=date, nivel=f"-{round(levels[k][0] * 100)}%", caida=round(dd, 4),
                           indice=round(spx, 2), maximo=round(st["ath"], 2)))
        order = st["cash"] * wsum / remaining
        reason = "nivel " + ", ".join(f"-{round(levels[k][0] * 100)}%" for k in new)
    elif levels and all(st["hit"]) and new_month:
        order, reason = st["cash"], "aporte tras el último nivel"
    if cfg.get("meses_max_espera") is not None and st["months_waiting"] > cfg["meses_max_espera"] and st["cash"] > 1:
        order, reason = st["cash"], f"límite de {cfg['meses_max_espera']} meses sin usar la reserva"
    if order > 0.01:
        st["pending"] = order; st["pending_reason"] = reason; st["months_waiting"] = 0
        ev.append(dict(tipo="ORDEN", fecha=date, monto=round(order, 2), reserva_antes=round(st["cash"], 2), motivo=reason))
    st["dd"] = dd
    st["last_date"] = date
    return ev


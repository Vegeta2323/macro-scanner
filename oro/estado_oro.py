"""Genera data/oro.json con el estado de las 6 estrategias (oro y dólar) para el tablero web.
Sin datos personales: solo señales, métricas del backtest y precios públicos. Uso: python estado_oro.py (desde oro/)."""
import json, pathlib
import numpy as np, pandas as pd
import motor_ls as m
from cartera_oro_dolar import EST, cache, ORO

ROOT = pathlib.Path(__file__).resolve().parent.parent
out = {"estrategias": [], "oro": {}}
for k, (d, p) in EST.items():
    t, e = cache[(k, 0.02)]; mm = m.metricas(t, e)
    s = m.senal(d, p)
    hoy = bool(s.iloc[-1]); ult = s[s].index[-1].strftime("%Y-%m-%d") if s.any() else None
    out["estrategias"].append(dict(id=k, nombre=p.nombre, senal_hoy=hoy, ultima_senal=ult, activo=d.attrs.get("activo"),
        ops_ano=round(len(t) / 20.9, 1), acierto=round(float(mm["acierto"]), 2), R_medio=round(float(mm["R_medio"]), 2),
        R_ano=round(float(mm["R_ano"]), 2), max_dd=round(float(mm["max_dd"]), 3)))
x = ORO.iloc[-1]
out["oro"] = dict(fecha=ORO.index[-1].strftime("%Y-%m-%d"), cierre=round(float(x.Close), 2), dd252=round(float(x.DD252), 3),
    rsi2=round(float(x.RSI2), 1), sma200=round(float(x.SMA200), 2),
    serie=[[d.strftime("%Y-%m-%d"), round(float(v), 2)] for d, v in ORO.Close.tail(260).items()])
out["nota"] = "Backtest 2006-2026 al 2 % de riesgo con costes reales de LiteFinance. Informativo: no es una recomendación."
(ROOT / "data" / "oro.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("OK", [(e["id"], e["senal_hoy"]) for e in out["estrategias"]], out["oro"]["fecha"])

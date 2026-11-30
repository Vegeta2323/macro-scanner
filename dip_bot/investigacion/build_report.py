"""Compacta los resultados en un JSON y lo inyecta en la plantilla HTML del reporte."""
import json, sys
dd = json.load(open("output/drawdowns.json")); bt = json.load(open("output/backtest.json"))
k = 2  # cada 2 puntos semanales => ~quincenal
data = dict(
    start=dd["start"], end=dd["end"], table=dd["table"], swing_table=dd["swing_table"],
    thresholds=dd["thresholds"], time_in=dd["time_in_drawdown"],
    episodes=[{x: e[x] for x in ("peak","trough","recovery","depth","peak_px","trough_px","days_to_trough",
               "days_to_recover","from_trough_12m")} for e in dd["episodes"]],
    dd=[[d, x] for d, x, p in dd["dd_series"]],
    bt_table=bt["table"], bt_dates=bt["dates"][::k],
    curves={n: [c[0] for c in v[::k]] for n, v in bt["curves"].items()},
    contributed=[c[1] for c in bt["curves"]["DCA mensual (benchmark)"][::k]],
    rolling={y: r["summary"] for y, r in bt["rolling"].items()},
)
mc = json.load(open("output/montecarlo.json"))
data["mc"] = dict(n=mc["n"], stats=mc["252"]["stats"], market=mc["252"]["market"],
                  sens={b: {k: dict(beat=v["vs_dca"]["beat"], median=v["vs_dca"]["median"], p5=v["vs_dca"]["p5"])
                            for k, v in mc[b]["stats"].items()} for b in ("63", "252", "504")})
tpl = open(sys.argv[1]).read()
open(sys.argv[2], "w").write(tpl.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":"))))
print(len(json.dumps(data)))

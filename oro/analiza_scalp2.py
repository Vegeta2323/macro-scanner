import pandas as pd, numpy as np
pd.set_option("display.width", 270); pd.set_option("display.max_columns", 40)
r = pd.read_csv("resultados/grid_scalp_mt4_1h.csv")
ok = (r.ops_A >= 60) & (r.ops_B >= 40) & (r.ops_C >= 40)
r["ganaABC"] = ok & (r.R_A > 0) & (r.R_B > 0) & (r.R_C > 0)
r["ganaBC"] = (r.ops_B >= 40) & (r.ops_C >= 40) & (r.R_B > 0) & (r.R_C > 0)
print("Variantes por par:", r.groupby("par").size().to_dict())
print("Positivas en A, B y C:", r.groupby("par").ganaABC.sum().to_dict(), "| positivas en B y C:", r.groupby("par").ganaBC.sum().to_dict())
cols = ["par", "familia", "filtro", "lados", "k", "R", "max_barras", "modo", "ops_tot", "ops_ano_tot", "acierto_tot", "R_A", "R_B", "R_C", "R_medio_tot", "R_ano_tot", "pf_tot", "dd_R_tot", "racha_tot"]
for par in ["EURUSD", "USDJPY"]:
    x = r[(r.par == par) & r.ganaABC]
    print(f"\n===== {par}: top 15 por R/año entre las positivas en A, B y C")
    print(x.sort_values("R_ano_tot", ascending=False)[cols].head(15).round(3).to_string(index=False))
    y = r[r.par == par]
    print(f"\n{par}: % de variantes positivas en A, B y C, por familia/lados y filtro")
    print(y.pivot_table(index=["familia", "lados"], columns="filtro", values="ganaABC", aggfunc="mean").round(2).to_string())
    print(f"\n{par}: R medio mediano por periodo (A / B / C) y por familia/lados (filtro ninguno)")
    z = y[y.filtro == "ninguno"].groupby(["familia", "lados"])[["R_A", "R_B", "R_C"]].median().round(3)
    print(z.to_string())

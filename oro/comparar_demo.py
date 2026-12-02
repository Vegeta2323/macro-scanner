"""Compara las operaciones reales de la demo con el backtest.
Uso:  python comparar_demo.py historial.html      (MT4: Historial de cuentas → clic derecho → Guardar como informe detallado)
      python comparar_demo.py historial.csv       (columnas: Ticket, Open Time, Type, Size, Item, Price, S/L, T/P, Close Time, Price, Commission, Swap, Profit, Comment)
Agrupa por comentario (ORO-EA D/E/G/S/J/U y FXI JO/JD/JM/EO) y muestra operaciones, acierto y beneficio neto (con comisión y swap).
"""
import re, sys
import pandas as pd

def leer(ruta):
    if ruta.lower().endswith((".htm", ".html")):
        tablas = pd.read_html(ruta, encoding="utf-8")
        t = max(tablas, key=len)
    else:
        t = pd.read_csv(ruta)
    return t

def normaliza(t):
    t = t.copy(); t.columns = [str(c).strip() for c in t.columns]
    cols = {c.lower(): c for c in t.columns}
    def pick(*n):
        for k in n:
            for c in t.columns:
                if c.lower().startswith(k): return c
        return None
    cm, pf, tp, sz, it = pick("comment", "comentario"), pick("profit", "beneficio"), pick("type", "tipo"), pick("size", "volume", "volumen"), pick("item", "symbol", "símbolo", "simbolo")
    if not (cm and pf): raise SystemExit("No encuentro las columnas Comment/Profit en el archivo.")
    out = pd.DataFrame({"comentario": t[cm].astype(str), "profit": pd.to_numeric(t[pf].astype(str).str.replace(" ", "").str.replace(",", "."), errors="coerce")})
    for k, c in (("com", pick("commission", "comisi")), ("swap", pick("swap"))):
        out[k] = pd.to_numeric(t[c].astype(str).str.replace(" ", "").str.replace(",", "."), errors="coerce").fillna(0) if c else 0.0
    out["neto"] = out.profit + out.com + out.swap
    out["id"] = out.comentario.str.extract(r"(ORO-EA\s*\w|FXI\s*\w+)", flags=re.I)[0].str.upper().str.replace(r"\s+", " ", regex=True)
    return out.dropna(subset=["profit", "id"])

if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    d = normaliza(leer(sys.argv[1]))
    g = d.groupby("id").neto.agg(operaciones="count", beneficio="sum", acierto=lambda s: (s > 0).mean(), medio="mean")
    print(g.round(2).to_string()); print("\nTotal neto:", round(d.neto.sum(), 2), "$ en", len(d), "operaciones")
    print("Backtest de referencia: D +0,59 R · E +0,64 · G +0,59 · S +0,65 · J +0,68 · U +0,50 (diario); JM +0,18 · JO +0,10 · EO +0,08 (intradía)")

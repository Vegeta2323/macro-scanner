"""Descarga y caché de precios: ^GSPC (índice), SPY (ajustado con dividendos), ^IRX (T-Bill 13 semanas)."""
from pathlib import Path
import pandas as pd
import yfinance as yf

CACHE = Path(__file__).parent / "output" / "prices.csv"

def load(refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        return pd.read_csv(CACHE, index_col=0, parse_dates=True)
    raw = yf.download(["^GSPC", "SPY", "^IRX"], start="1993-01-01", auto_adjust=False, progress=False)
    df = pd.DataFrame({
        "spx": raw["Close"]["^GSPC"],
        "spx_low": raw["Low"]["^GSPC"],
        "spy": raw["Adj Close"]["SPY"],
        "irx": raw["Close"]["^IRX"],
    })
    df = df.dropna(subset=["spx", "spy"])
    df["irx"] = df["irx"].ffill()
    CACHE.parent.mkdir(exist_ok=True)
    df.to_csv(CACHE)
    return df

if __name__ == "__main__":
    d = load(refresh=True)
    print(d.tail(), len(d))

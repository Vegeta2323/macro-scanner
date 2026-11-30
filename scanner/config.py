"""Configuración del escáner: series, tickers, pesos y calendario."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE = DATA / "cache"
REPORTS = ROOT / "reports"
SITE = ROOT / "site"

# --- FRED ---------------------------------------------------------------
FRED_SERIES = {
    # Crecimiento
    "ICSA": "Solicitudes iniciales de desempleo",
    "CCSA": "Solicitudes continuas",
    "GDPNOW": "GDPNow (Atlanta Fed)",
    "INDPRO": "Producción industrial",
    "RSAFS": "Ventas minoristas",
    "PERMIT": "Permisos de construcción",
    "UMCSENT": "Sentimiento consumidor Michigan",
    "SAHMREALTIME": "Regla de Sahm (tiempo real)",
    # Inflación
    "CPILFESL": "CPI subyacente",
    "PCEPILFE": "PCE subyacente",
    "T10YIE": "Breakeven 10a",
    "T5YIFR": "Forward 5a5a inflación",
    "DCOILWTICO": "Petróleo WTI",
    # Liquidez y condiciones
    "WALCL": "Activos totales Fed",
    "WTREGEN": "Cuenta del Tesoro (TGA)",
    "RRPONTSYD": "Repo inverso (ON RRP)",
    "WRESBAL": "Reservas bancarias",
    "DFII10": "Rendimiento real 10a (TIPS)",
    "DGS10": "Tesoro 10a",
    "DGS2": "Tesoro 2a",
    "DFF": "Fed funds efectivo",
    "T10Y2Y": "Pendiente 10a-2a",
    "T10Y3M": "Pendiente 10a-3m",
    "DTWEXBGS": "Dólar amplio",
    "BAMLH0A0HYM2": "Spread HY (OAS)",
    "BAMLC0A0CM": "Spread IG (OAS)",
    "NFCI": "Condiciones financieras Chicago Fed",
    "STLFSI4": "Estrés financiero St. Louis",
}

# --- Yahoo Finance --------------------------------------------------------
INDICES = ["SPY", "QQQ", "VOO", "RSP", "QQEW"]
SECTORES = {
    "XLK": "Tecnología", "SMH": "Semiconductores", "XLC": "Comunicaciones",
    "XLY": "Consumo discrecional", "XLF": "Financieras", "XLI": "Industriales",
    "XLE": "Energía", "XLB": "Materiales", "XLV": "Salud", "XLP": "Consumo básico",
    "XLU": "Utilities", "XLRE": "Inmobiliario",
}
REFUGIOS = {
    "TLT": "Bonos Tesoro largos", "IEF": "Bonos Tesoro 7-10a", "SHY": "Bonos cortos/cash",
    "GLD": "Oro", "UUP": "Dólar", "HYG": "Crédito HY", "IWM": "Small caps", "EEM": "Emergentes",
}
OTROS = ["^VIX", "^VIX3M", "^VIX9D", "^MOVE", "HG=F", "GC=F"]
ALL_TICKERS = INDICES + list(SECTORES) + list(REFUGIOS) + OTROS

# --- CFTC (Traders in Financial Futures, futures only) --------------------
CFTC_DATASET = "gpe5-46if"
CFTC_CONTRACTS = {"13874A": "E-mini S&P 500", "209742": "E-mini Nasdaq-100"}

# --- Pesos de los pilares (horizonte swing) ------------------------------
WEIGHTS = {
    "regimen": 0.15,
    "liquidez": 0.20,
    "politica": 0.15,
    "noticias": 0.15,
    "flujos": 0.15,
    "internos": 0.20,
}
PILLAR_NAMES = {
    "regimen": "Régimen macro",
    "liquidez": "Liquidez y condiciones",
    "politica": "Política monetaria",
    "noticias": "Noticias y narrativas",
    "flujos": "Flujos y posicionamiento",
    "internos": "Internos y rotación",
}

# --- Calendario de alto impacto (actualizar periódicamente) --------------
EVENTOS = [
    ("2026-12-04", "Informe de empleo (NFP) de noviembre"),
    ("2026-12-09", "Decisión FOMC + proyecciones (SEP/dots)"),
    ("2026-12-10", "CPI de noviembre"),
    ("2026-12-18", "Vencimiento trimestral de opciones (quad witching)"),
    ("2026-12-23", "PCE de noviembre"),
    ("2026-12-30", "Minutas FOMC de diciembre"),
]
# Fechas estimadas: verificar con los calendarios oficiales (BLS, BEA, Fed).

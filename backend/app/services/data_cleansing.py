from __future__ import annotations
from typing import Optional, Tuple
"""
Data cleansing utilities for the import pipeline.
Handles ticker, currency, date, and amount normalization.
"""
import re
import hashlib
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from dateutil import parser as date_parser


# ---------------------------------------------------------------------------
# Ticker normalization
# ---------------------------------------------------------------------------

TICKER_ALIASES = {
    "GOOG": "GOOGL",
    "BRK.B": "BRKB",
    "BRK/B": "BRKB",
    "FB": "META",
}

KNOWN_TICKERS = {
    "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "JPM", "VTI", "BND",
    "VXUS", "PETR4", "VALE3", "META", "BRKB", "V", "JNJ", "WMT", "PG",
    "MA", "UNH", "HD", "DIS", "BAC", "XOM", "KO", "PEP", "COST", "ABBV",
    "MRK", "TMO", "CASH",
}


def normalize_ticker(raw: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    """
    Normalize a ticker symbol. Returns (normalized_ticker, warning_message).
    """
    if not raw or not raw.strip():
        return None, "Empty ticker"

    ticker = raw.strip().upper().replace(".", "").replace("/", "")
    ticker = TICKER_ALIASES.get(ticker, ticker)

    if ticker not in KNOWN_TICKERS:
        return ticker, f"Unknown ticker: {ticker}"

    return ticker, None


# ---------------------------------------------------------------------------
# Currency normalization
# ---------------------------------------------------------------------------

CURRENCY_MAP = {
    "US DOLLAR": "USD", "USD": "USD", "US$": "USD", "$": "USD", "DOLLAR": "USD",
    "REAL": "BRL", "BRL": "BRL", "R$": "BRL", "BRAZILIAN REAL": "BRL",
    "PESO": "MXN", "MXN": "MXN", "MX$": "MXN", "MEXICAN PESO": "MXN",
    "EUR": "EUR", "EURO": "EUR", "€": "EUR",
    "GBP": "GBP", "POUND": "GBP", "£": "GBP",
}


def normalize_currency(raw: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    """Normalize currency string to ISO 3-letter code."""
    if not raw or not raw.strip():
        return "USD", None  # default

    key = raw.strip().upper()
    if key in CURRENCY_MAP:
        return CURRENCY_MAP[key], None

    if re.match(r"^[A-Z]{3}$", key):
        return key, f"Unrecognized but valid format currency: {key}"

    return None, f"Invalid currency: {raw}"


# ---------------------------------------------------------------------------
# Date normalization
# ---------------------------------------------------------------------------

def normalize_date(raw: Optional[str]) -> Tuple[Optional[date], Optional[str]]:
    """
    Parse various date formats into ISO date.
    Accepts: 2024-11-15, 11/15/2024, 15-Nov-2024, November 15, 2024
    Rejects: dates before 1990 or after tomorrow.
    """
    if not raw or not raw.strip():
        return None, "Empty date"

    try:
        parsed = date_parser.parse(raw.strip(), dayfirst=False).date()
    except (ValueError, OverflowError):
        return None, f"Cannot parse date: {raw}"

    if parsed.year < 1990:
        return None, f"Date too old (before 1990): {parsed}"

    from datetime import timedelta
    tomorrow = date.today() + timedelta(days=1)
    if parsed > tomorrow:
        return None, f"Future date: {parsed}"

    return parsed, None


# ---------------------------------------------------------------------------
# Amount cleansing
# ---------------------------------------------------------------------------

def normalize_amount(raw: Optional[str]) -> Tuple[Optional[Decimal], Optional[str]]:
    """
    Clean and parse monetary amounts.
    Handles: $1,234.56, (1000), -1000, 1000-, etc.
    Returns Decimal for precision.
    """
    if raw is None:
        return None, "Empty amount"

    s = str(raw).strip()
    if not s:
        return None, "Empty amount"

    # Handle parenthesized negatives: (1000) → -1000
    is_negative = False
    if s.startswith("(") and s.endswith(")"):
        s = s[1:-1]
        is_negative = True
    elif s.endswith("-"):
        s = s[:-1]
        is_negative = True

    # Remove currency symbols and separators
    s = re.sub(r"[$ ,R\$MX€£]", "", s)

    if not s:
        return None, "No numeric value after cleaning"

    try:
        val = Decimal(s)
    except InvalidOperation:
        return None, f"Cannot parse amount: {raw}"

    if is_negative:
        val = -val

    return val, None


# ---------------------------------------------------------------------------
# Deduplication hash
# ---------------------------------------------------------------------------

def compute_row_hash(account_id: str, trade_date: str, txn_type: str, amount: str, ticker: str = "") -> str:
    """Generate SHA-256 hash for deduplication."""
    # Normalize amount to 2 decimal places for consistent hashing
    try:
        norm_amount = f"{float(amount):.2f}"
    except (ValueError, TypeError):
        norm_amount = str(amount)
    composite = f"{account_id}|{trade_date}|{txn_type}|{norm_amount}|{ticker}".lower().strip()
    return hashlib.sha256(composite.encode()).hexdigest()

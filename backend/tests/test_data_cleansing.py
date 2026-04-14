"""Tests for data cleansing utilities."""
from decimal import Decimal
from datetime import date

from app.services.data_cleansing import (
    normalize_ticker, normalize_currency, normalize_date,
    normalize_amount, compute_row_hash,
)


# --- Ticker normalization ---

def test_ticker_standard():
    ticker, warn = normalize_ticker("AAPL")
    assert ticker == "AAPL"
    assert warn is None

def test_ticker_lowercase():
    ticker, _ = normalize_ticker("aapl")
    assert ticker == "AAPL"

def test_ticker_with_spaces():
    ticker, _ = normalize_ticker("  AAPL  ")
    assert ticker == "AAPL"

def test_ticker_alias_goog():
    ticker, _ = normalize_ticker("GOOG")
    assert ticker == "GOOGL"

def test_ticker_alias_brkb():
    ticker, _ = normalize_ticker("BRK.B")
    assert ticker == "BRKB"

def test_ticker_empty():
    ticker, warn = normalize_ticker("")
    assert ticker is None
    assert warn is not None

def test_ticker_unknown():
    ticker, warn = normalize_ticker("XYZABC")
    assert ticker == "XYZABC"
    assert "Unknown" in warn


# --- Currency normalization ---

def test_currency_usd():
    curr, _ = normalize_currency("USD")
    assert curr == "USD"

def test_currency_dollar_sign():
    curr, _ = normalize_currency("$")
    assert curr == "USD"

def test_currency_brl():
    curr, _ = normalize_currency("BRL")
    assert curr == "BRL"

def test_currency_real():
    curr, _ = normalize_currency("Real")
    assert curr == "BRL"

def test_currency_empty_defaults_usd():
    curr, _ = normalize_currency("")
    assert curr == "USD"


# --- Date normalization ---

def test_date_iso():
    d, _ = normalize_date("2024-11-15")
    assert d == date(2024, 11, 15)

def test_date_us_format():
    d, _ = normalize_date("11/15/2024")
    assert d == date(2024, 11, 15)

def test_date_long_format():
    d, _ = normalize_date("November 15, 2024")
    assert d == date(2024, 11, 15)

def test_date_too_old():
    _, err = normalize_date("1980-01-01")
    assert err is not None
    assert "too old" in err

def test_date_future():
    _, err = normalize_date("2028-12-01")
    assert err is not None
    assert "Future" in err

def test_date_empty():
    _, err = normalize_date("")
    assert err is not None


# --- Amount normalization ---

def test_amount_simple():
    amt, _ = normalize_amount("11250.00")
    assert amt == Decimal("11250.00")

def test_amount_with_dollar_sign():
    amt, _ = normalize_amount("$11,250.00")
    assert amt == Decimal("11250.00")

def test_amount_parenthesized_negative():
    amt, _ = normalize_amount("(1000)")
    assert amt == Decimal("-1000")

def test_amount_trailing_negative():
    amt, _ = normalize_amount("1000-")
    assert amt == Decimal("-1000")

def test_amount_empty():
    _, err = normalize_amount("")
    assert err is not None


# --- Deduplication hash ---

def test_hash_deterministic():
    h1 = compute_row_hash("ACCT-001", "2024-11-15", "buy", "11250", "AAPL")
    h2 = compute_row_hash("ACCT-001", "2024-11-15", "buy", "11250", "AAPL")
    assert h1 == h2

def test_hash_different_for_different_data():
    h1 = compute_row_hash("ACCT-001", "2024-11-15", "buy", "11250", "AAPL")
    h2 = compute_row_hash("ACCT-001", "2024-11-15", "sell", "11250", "AAPL")
    assert h1 != h2

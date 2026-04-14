from __future__ import annotations
from typing import Optional, Tuple
"""Multi-currency conversion using stored exchange rates."""
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.exchange_rate import ExchangeRate


def convert_amount(db: Session, amount: float, from_currency: str, to_currency: str, as_of_date: date) -> float:
    """Convert amount from one currency to another using the closest available rate."""
    if from_currency == to_currency:
        return amount

    # Find the closest rate on or before the as_of_date
    rate_record = (
        db.query(ExchangeRate)
        .filter(
            ExchangeRate.from_currency == from_currency,
            ExchangeRate.to_currency == to_currency,
            ExchangeRate.rate_date <= as_of_date,
        )
        .order_by(desc(ExchangeRate.rate_date))
        .first()
    )

    if rate_record:
        return round(amount * float(rate_record.rate), 2)

    # Try inverse
    inverse = (
        db.query(ExchangeRate)
        .filter(
            ExchangeRate.from_currency == to_currency,
            ExchangeRate.to_currency == from_currency,
            ExchangeRate.rate_date <= as_of_date,
        )
        .order_by(desc(ExchangeRate.rate_date))
        .first()
    )

    if inverse:
        return round(amount / float(inverse.rate), 2)

    # Fallback: return unconverted with a note (in production, raise)
    return amount


def get_rate(db: Session, from_currency: str, to_currency: str, as_of_date: date) -> Optional[float]:
    """Get exchange rate for a given date."""
    if from_currency == to_currency:
        return 1.0

    rate_record = (
        db.query(ExchangeRate)
        .filter(
            ExchangeRate.from_currency == from_currency,
            ExchangeRate.to_currency == to_currency,
            ExchangeRate.rate_date <= as_of_date,
        )
        .order_by(desc(ExchangeRate.rate_date))
        .first()
    )
    return float(rate_record.rate) if rate_record else None

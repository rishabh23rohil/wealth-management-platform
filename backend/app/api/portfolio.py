from __future__ import annotations
from typing import Optional, Tuple
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.price import HistoricalPrice
from app.models.exchange_rate import ExchangeRate
from app.services.portfolio_calculator import get_portfolio_summary

router = APIRouter(prefix="/api/v1", tags=["portfolio"])


@router.get("/portfolio/summary/{entity_id}")
def portfolio_summary(
    entity_id: str,
    as_of_date: Optional[str] = None,
    db: Session = Depends(get_db),
):
    aod = date.fromisoformat(as_of_date) if as_of_date else None
    return get_portfolio_summary(db, entity_id, aod)


@router.get("/prices/historical")
def historical_prices(
    ticker: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(HistoricalPrice).filter(HistoricalPrice.ticker == ticker.upper())
    if start_date:
        q = q.filter(HistoricalPrice.price_date >= date.fromisoformat(start_date))
    if end_date:
        q = q.filter(HistoricalPrice.price_date <= date.fromisoformat(end_date))
    prices = q.order_by(HistoricalPrice.price_date).all()
    return {
        "data": [
            {
                "ticker": p.ticker,
                "date": str(p.price_date),
                "close_price": float(p.close_price),
                "currency": p.currency,
            }
            for p in prices
        ],
        "meta": {"total": len(prices)},
    }


@router.get("/exchange-rates")
def exchange_rates(
    from_currency: str = "BRL",
    to_currency: str = "USD",
    date_str: Optional[str] = Query(None, alias="date"),
    db: Session = Depends(get_db),
):
    q = db.query(ExchangeRate).filter(
        ExchangeRate.from_currency == from_currency.upper(),
        ExchangeRate.to_currency == to_currency.upper(),
    )
    if date_str:
        q = q.filter(ExchangeRate.rate_date == date.fromisoformat(date_str))
    else:
        q = q.order_by(desc(ExchangeRate.rate_date)).limit(30)

    rates = q.all()
    return {
        "data": [
            {
                "from": r.from_currency,
                "to": r.to_currency,
                "date": str(r.rate_date),
                "rate": float(r.rate),
            }
            for r in rates
        ]
    }

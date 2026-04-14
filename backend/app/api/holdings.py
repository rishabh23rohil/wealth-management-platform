from __future__ import annotations
from typing import Optional, Tuple
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.holding import Holding
from app.models.entity import Entity
from app.services.ownership_graph import get_all_descendant_account_ids

router = APIRouter(prefix="/api/v1", tags=["holdings"])


def _holding_to_dict(h: Holding, account_name: Optional[str] = None) -> dict:
    return {
        "id": h.id,
        "account_entity_id": h.account_entity_id,
        "account_name": account_name,
        "ticker": h.ticker,
        "security_name": h.security_name,
        "asset_class": h.asset_class,
        "units": float(h.units or 0),
        "cost_basis": float(h.cost_basis or 0),
        "market_value": float(h.market_value or 0),
        "price_per_unit": float(h.price_per_unit or 0),
        "currency": h.currency,
        "unrealized_gain_loss": float(h.unrealized_gain_loss or 0),
        "weight_in_account": float(h.weight_in_account or 0),
        "as_of_date": str(h.as_of_date),
    }


@router.get("/holdings")
def list_holdings(
    account_entity_id: Optional[str] = None,
    as_of_date: Optional[str] = None,
    asset_class: Optional[str] = None,
    currency: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Holding)
    if account_entity_id:
        q = q.filter(Holding.account_entity_id == account_entity_id)
    if as_of_date:
        q = q.filter(Holding.as_of_date == date.fromisoformat(as_of_date))
    if asset_class:
        q = q.filter(Holding.asset_class == asset_class)
    if currency:
        q = q.filter(Holding.currency == currency)

    holdings = q.order_by(Holding.as_of_date.desc(), Holding.market_value.desc()).all()

    # Get account names
    acct_ids = {h.account_entity_id for h in holdings}
    accounts = {e.id: e.original_name for e in db.query(Entity).filter(Entity.id.in_(acct_ids)).all()} if acct_ids else {}

    return {
        "data": [_holding_to_dict(h, accounts.get(h.account_entity_id)) for h in holdings],
        "meta": {"total": len(holdings)},
    }


@router.get("/holdings/by-entity/{entity_id}")
def holdings_by_entity(
    entity_id: str,
    as_of_date: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Get all holdings rolled up through ownership tree."""
    aod = date.fromisoformat(as_of_date) if as_of_date else date(2025, 3, 31)

    accounts = get_all_descendant_account_ids(db, entity_id)
    # Also check if entity itself is an account
    entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if entity and entity.model_type == "FINANCIAL_ACCOUNT" and not accounts:
        accounts = [(entity_id, 1.0)]

    all_holdings = []
    for acct_id, pct in accounts:
        acct = db.query(Entity).filter(Entity.id == acct_id).first()
        holdings = db.query(Holding).filter(
            Holding.account_entity_id == acct_id,
            Holding.as_of_date == aod,
        ).all()
        for h in holdings:
            d = _holding_to_dict(h, acct.original_name if acct else None)
            d["effective_ownership"] = pct
            d["effective_market_value"] = round(float(h.market_value or 0) * pct, 2)
            all_holdings.append(d)

    return {"data": all_holdings, "meta": {"total": len(all_holdings)}}

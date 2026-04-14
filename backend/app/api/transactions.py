from __future__ import annotations
from typing import Optional, Tuple
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.transaction import Transaction
from app.models.entity import Entity
from app.services.ownership_graph import get_all_descendant_ids

router = APIRouter(prefix="/api/v1", tags=["transactions"])


@router.get("/transactions")
def list_transactions(
    account_entity_id: Optional[str] = None,
    transaction_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    ticker: Optional[str] = None,
    limit: int = Query(100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
):
    q = db.query(Transaction).filter(Transaction.is_cancelled == False)
    if account_entity_id:
        q = q.filter(Transaction.account_entity_id == account_entity_id)
    if transaction_type:
        q = q.filter(Transaction.transaction_type == transaction_type)
    if start_date:
        q = q.filter(Transaction.trade_date >= date.fromisoformat(start_date))
    if end_date:
        q = q.filter(Transaction.trade_date <= date.fromisoformat(end_date))

    total = q.count()
    txns = q.order_by(Transaction.trade_date.desc()).offset(offset).limit(limit).all()

    # Resolve account names
    acct_ids = {t.account_entity_id for t in txns}
    accounts = {e.id: e for e in db.query(Entity).filter(Entity.id.in_(acct_ids)).all()} if acct_ids else {}

    # Resolve investment names
    inv_ids = {t.investment_entity_id for t in txns if t.investment_entity_id}
    investments = {e.id: e for e in db.query(Entity).filter(Entity.id.in_(inv_ids)).all()} if inv_ids else {}

    return {
        "data": [
            {
                "id": t.id,
                "account_entity_id": t.account_entity_id,
                "account_name": accounts.get(t.account_entity_id, Entity()).original_name if t.account_entity_id in accounts else None,
                "investment_ticker": investments.get(t.investment_entity_id, Entity()).display_name if t.investment_entity_id and t.investment_entity_id in investments else None,
                "transaction_type": t.transaction_type,
                "trade_date": str(t.trade_date),
                "settlement_date": str(t.settlement_date) if t.settlement_date else None,
                "units": float(t.units) if t.units else None,
                "amount": float(t.amount),
                "price_per_unit": float(t.price_per_unit) if t.price_per_unit else None,
                "currency": t.currency,
                "fee": float(t.fee) if t.fee else 0,
                "description": t.description,
                "custodian_ref": t.custodian_ref,
            }
            for t in txns
        ],
        "meta": {"total": total, "limit": limit, "offset": offset},
    }


@router.get("/transactions/by-entity/{entity_id}")
def transactions_by_entity(
    entity_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = Query(100, le=500),
    db: Session = Depends(get_db),
):
    """Get all transactions for entity and all sub-entities."""
    descendant_ids = get_all_descendant_ids(db, entity_id)

    q = db.query(Transaction).filter(
        Transaction.account_entity_id.in_(descendant_ids),
        Transaction.is_cancelled == False,
    )
    if start_date:
        q = q.filter(Transaction.trade_date >= date.fromisoformat(start_date))
    if end_date:
        q = q.filter(Transaction.trade_date <= date.fromisoformat(end_date))

    txns = q.order_by(Transaction.trade_date.desc()).limit(limit).all()

    acct_ids = {t.account_entity_id for t in txns}
    accounts = {e.id: e.original_name for e in db.query(Entity).filter(Entity.id.in_(acct_ids)).all()} if acct_ids else {}

    inv_ids = {t.investment_entity_id for t in txns if t.investment_entity_id}
    investments = {e.id: e.display_name for e in db.query(Entity).filter(Entity.id.in_(inv_ids)).all()} if inv_ids else {}

    return {
        "data": [
            {
                "id": t.id,
                "account_name": accounts.get(t.account_entity_id),
                "investment_ticker": investments.get(t.investment_entity_id),
                "transaction_type": t.transaction_type,
                "trade_date": str(t.trade_date),
                "units": float(t.units) if t.units else None,
                "amount": float(t.amount),
                "currency": t.currency,
                "description": t.description,
            }
            for t in txns
        ],
        "meta": {"total": len(txns)},
    }

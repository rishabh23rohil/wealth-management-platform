from __future__ import annotations
from typing import Optional, Tuple
"""
Portfolio aggregation — rolls up holdings through the ownership graph.
Computes total AUM, asset allocation, currency exposure, custodian breakdown.
"""
from datetime import date
from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.entity import Entity
from app.models.holding import Holding
from app.services.ownership_graph import get_all_descendant_account_ids
from app.services.currency_converter import convert_amount


def get_portfolio_summary(db: Session, entity_id: str, as_of_date: Optional[date] = None) -> dict:
    """
    Compute aggregated portfolio summary for any entity.
    Traverses ownership tree, collects holdings, converts currencies, aggregates.
    """
    entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if not entity:
        return {"error": "Entity not found"}

    if as_of_date is None:
        as_of_date = date(2025, 3, 31)

    # Get all accounts with effective ownership percentages
    accounts = get_all_descendant_account_ids(db, entity_id)

    # Also check if the entity itself is an account
    if entity.model_type == "FINANCIAL_ACCOUNT" and not accounts:
        accounts = [(entity_id, 1.0)]

    total_market_value = 0.0
    total_cost_basis = 0.0
    asset_allocation = defaultdict(float)
    currency_exposure = defaultdict(float)
    custodian_breakdown = defaultdict(float)
    top_holdings = []

    seen_accounts = set()

    for acct_id, ownership_pct in accounts:
        if acct_id in seen_accounts:
            continue
        seen_accounts.add(acct_id)

        account = db.query(Entity).filter(Entity.id == acct_id).first()
        if not account:
            continue

        holdings = (
            db.query(Holding)
            .filter(Holding.account_entity_id == acct_id, Holding.as_of_date == as_of_date)
            .all()
        )

        for h in holdings:
            mv = float(h.market_value or 0)
            cb = float(h.cost_basis or 0)

            # Convert to USD if needed
            mv_usd = convert_amount(db, mv, h.currency, "USD", as_of_date) if h.currency != "USD" else mv
            cb_usd = convert_amount(db, cb, h.currency, "USD", as_of_date) if h.currency != "USD" else cb

            # Apply ownership percentage
            effective_mv = mv_usd * ownership_pct
            effective_cb = cb_usd * ownership_pct

            total_market_value += effective_mv
            total_cost_basis += effective_cb

            ac = h.asset_class or "OTHER"
            asset_allocation[ac] += effective_mv
            currency_exposure[h.currency] += effective_mv
            custodian_breakdown[account.custodian or "Unknown"] += effective_mv

            top_holdings.append({
                "ticker": h.ticker,
                "security_name": h.security_name,
                "asset_class": h.asset_class,
                "units": float(h.units or 0) * ownership_pct,
                "market_value": round(effective_mv, 2),
                "cost_basis": round(effective_cb, 2),
                "unrealized_gain_loss": round(effective_mv - effective_cb, 2),
                "currency": h.currency,
                "account": account.original_name,
                "custodian": account.custodian,
            })

    # Also add non-account direct holdings (Real Estate, PE)
    # These are owned directly via positions with a value
    from app.models.position import Position
    direct_positions = (
        db.query(Position, Entity)
        .join(Entity, Position.owned_entity_id == Entity.id)
        .filter(
            Position.owner_entity_id == entity_id,
            Position.is_active == True,
            Entity.model_type.in_(["REAL_ESTATE", "PRIVATE_EQUITY"]),
        )
        .all()
    )

    # If entity is not the top level, also check descendants for RE/PE
    if entity.model_type in ("HOUSEHOLD", "PERSON_NODE"):
        from app.services.ownership_graph import get_all_descendant_ids
        descendant_ids = get_all_descendant_ids(db, entity_id)
        for did in descendant_ids:
            if did == entity_id:
                continue
            child_positions = (
                db.query(Position, Entity)
                .join(Entity, Position.owned_entity_id == Entity.id)
                .filter(
                    Position.owner_entity_id == did,
                    Position.is_active == True,
                    Entity.model_type.in_(["REAL_ESTATE", "PRIVATE_EQUITY"]),
                )
                .all()
            )
            direct_positions.extend(child_positions)

    seen_re_pe = set()
    for pos, ent in direct_positions:
        if ent.id in seen_re_pe:
            continue
        seen_re_pe.add(ent.id)
        val = float(pos.value or 0)
        pct = float(pos.ownership_percentage or 100) / 100.0
        effective_val = val * pct

        total_market_value += effective_val
        ac = ent.asset_class or ent.model_type
        asset_allocation[ac] += effective_val
        currency_exposure[ent.currency_factor or "USD"] += effective_val
        custodian_breakdown["Manual"] += effective_val

        top_holdings.append({
            "ticker": None,
            "security_name": ent.display_name or ent.original_name,
            "asset_class": ac,
            "units": 1,
            "market_value": round(effective_val, 2),
            "cost_basis": round(effective_val, 2),
            "unrealized_gain_loss": 0,
            "currency": ent.currency_factor or "USD",
            "account": "Direct",
            "custodian": "Manual",
        })

    # Compute percentages
    total_unrealized = round(total_market_value - total_cost_basis, 2)
    return_pct = round((total_unrealized / total_cost_basis * 100), 2) if total_cost_basis > 0 else 0

    def _breakdown(data: dict) -> list[dict]:
        items = []
        for key, val in sorted(data.items(), key=lambda x: -x[1]):
            weight = round(val / total_market_value * 100, 1) if total_market_value > 0 else 0
            items.append({"name": key, "market_value": round(val, 2), "weight": weight})
        return items

    # Sort holdings by market value desc, take top 10
    top_holdings.sort(key=lambda x: -x["market_value"])

    return {
        "entity_id": entity_id,
        "entity_name": entity.display_name or entity.original_name,
        "total_market_value": round(total_market_value, 2),
        "total_cost_basis": round(total_cost_basis, 2),
        "total_unrealized_gain_loss": total_unrealized,
        "return_percentage": return_pct,
        "currency": "USD",
        "as_of_date": str(as_of_date),
        "asset_allocation": _breakdown(asset_allocation),
        "currency_exposure": _breakdown(currency_exposure),
        "custodian_breakdown": _breakdown(custodian_breakdown),
        "top_holdings": top_holdings[:10],
        "all_holdings_count": len(top_holdings),
    }

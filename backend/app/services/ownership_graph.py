from __future__ import annotations
from typing import Optional, Tuple
"""
Recursive ownership graph traversal.
Core concept from Addepar: everything is an Entity connected by Positions.
Traverse the tree to roll up holdings, compute aggregate values, etc.
"""
from sqlalchemy.orm import Session

from app.models.entity import Entity
from app.models.position import Position


def get_children(db: Session, entity_id: str) -> list[dict]:
    """Get all entities directly owned by this entity."""
    positions = (
        db.query(Position, Entity)
        .join(Entity, Position.owned_entity_id == Entity.id)
        .filter(Position.owner_entity_id == entity_id, Position.is_active == True)
        .all()
    )
    return [
        {
            "position_id": pos.id,
            "entity": ent,
            "ownership_percentage": float(pos.ownership_percentage or 100),
        }
        for pos, ent in positions
    ]


def get_owners(db: Session, entity_id: str) -> list[dict]:
    """Get all entities that own this entity."""
    positions = (
        db.query(Position, Entity)
        .join(Entity, Position.owner_entity_id == Entity.id)
        .filter(Position.owned_entity_id == entity_id, Position.is_active == True)
        .all()
    )
    return [
        {
            "position_id": pos.id,
            "entity": ent,
            "ownership_percentage": float(pos.ownership_percentage or 100),
        }
        for pos, ent in positions
    ]


def get_hierarchy(db: Session, entity_id: str, visited: Optional[set] = None) -> Optional[dict]:
    """
    Recursively build the full ownership tree from entity_id downward.
    Returns a nested dict structure.
    Prevents circular references via visited set.
    """
    if visited is None:
        visited = set()

    if entity_id in visited:
        return None  # circular reference guard

    visited.add(entity_id)
    entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if not entity:
        return None

    children_positions = get_children(db, entity_id)
    children = []
    for cp in children_positions:
        child_tree = get_hierarchy(db, cp["entity"].id, visited.copy())
        if child_tree:
            child_tree["ownership_percentage"] = cp["ownership_percentage"]
            children.append(child_tree)

    return {
        "id": entity.id,
        "name": entity.display_name or entity.original_name,
        "model_type": entity.model_type,
        "custodian": entity.custodian,
        "currency": entity.currency_factor,
        "asset_class": entity.asset_class,
        "account_number": entity.account_number,
        "ownership_percentage": 100.0,
        "children": children,
    }


def get_all_descendant_account_ids(db: Session, entity_id: str, visited: Optional[set] = None) -> list[Tuple[str, float]]:
    """
    From an entity, traverse downward and collect all FINANCIAL_ACCOUNT entity IDs
    with their effective ownership percentage (product of ownership chain).
    Returns list of (account_entity_id, effective_ownership_pct).
    """
    if visited is None:
        visited = set()
    if entity_id in visited:
        return []
    visited.add(entity_id)

    entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if not entity:
        return []

    result = []
    if entity.model_type == "FINANCIAL_ACCOUNT":
        result.append((entity_id, 1.0))
        # Still traverse children (account → investments) but those are holdings, not accounts
        # Actually, accounts don't own other accounts in our model, so we can stop here for account collection.

    children = get_children(db, entity_id)
    for child in children:
        child_entity = child["entity"]
        pct = child["ownership_percentage"] / 100.0

        if child_entity.model_type == "FINANCIAL_ACCOUNT":
            result.append((child_entity.id, pct))
        else:
            # Recurse into trusts, LLCs, person nodes
            sub_accounts = get_all_descendant_account_ids(db, child_entity.id, visited.copy())
            for acct_id, sub_pct in sub_accounts:
                result.append((acct_id, pct * sub_pct))

    return result


def get_all_descendant_ids(db: Session, entity_id: str, visited: Optional[set] = None) -> list[str]:
    """Get all descendant entity IDs (flat list)."""
    if visited is None:
        visited = set()
    if entity_id in visited:
        return []
    visited.add(entity_id)

    result = [entity_id]
    children = get_children(db, entity_id)
    for child in children:
        result.extend(get_all_descendant_ids(db, child["entity"].id, visited.copy()))
    return result

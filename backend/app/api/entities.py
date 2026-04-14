from __future__ import annotations
from typing import Optional, Tuple
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entity import Entity
from app.models.position import Position
from app.models.audit_trail import AuditTrail
from app.schemas.entity import EntityCreate, EntityUpdate, EntityResponse, PositionCreate, PositionResponse
from app.services.ownership_graph import get_children, get_owners, get_hierarchy

router = APIRouter(prefix="/api/v1", tags=["entities"])


def _entity_to_jsonapi(e: Entity, children=None, owners=None) -> dict:
    """Format entity in JSON:API-like structure."""
    result = {
        "data": {
            "id": e.id,
            "type": "entities",
            "attributes": {
                "original_name": e.original_name,
                "display_name": e.display_name,
                "model_type": e.model_type,
                "ownership_type": e.ownership_type,
                "currency_factor": e.currency_factor,
                "custodian": e.custodian,
                "account_number": _mask_account(e.account_number),
                "asset_class": e.asset_class,
                "region": e.region,
                "is_active": e.is_active,
                "created_at": str(e.created_at),
                "modified_at": str(e.modified_at),
            },
            "links": {"self": f"/api/v1/entities/{e.id}"},
        }
    }
    if children is not None:
        result["data"]["relationships"] = {
            "children": {"data": [{"id": c["entity"].id, "type": "entities", "name": c["entity"].original_name, "model_type": c["entity"].model_type, "ownership_percentage": c["ownership_percentage"]} for c in children]}
        }
    if owners is not None:
        result["data"]["relationships"] = result["data"].get("relationships", {})
        result["data"]["relationships"]["owners"] = {
            "data": [{"id": o["entity"].id, "type": "entities", "name": o["entity"].original_name, "ownership_percentage": o["ownership_percentage"]} for o in owners]
        }
    return result


def _mask_account(acct: Optional[str]) -> Optional[str]:
    if not acct or len(acct) < 4:
        return acct
    return "****" + acct[-4:]


@router.get("/entities")
def list_entities(
    model_type: Optional[str] = None,
    custodian: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Entity)
    if model_type:
        q = q.filter(Entity.model_type == model_type)
    if custodian:
        q = q.filter(Entity.custodian == custodian)
    if is_active is not None:
        q = q.filter(Entity.is_active == is_active)

    entities = q.order_by(Entity.model_type, Entity.original_name).all()
    return {
        "data": [
            {
                "id": e.id,
                "type": "entities",
                "attributes": {
                    "original_name": e.original_name,
                    "display_name": e.display_name,
                    "model_type": e.model_type,
                    "custodian": e.custodian,
                    "account_number": _mask_account(e.account_number),
                    "currency_factor": e.currency_factor,
                    "asset_class": e.asset_class,
                    "is_active": e.is_active,
                },
            }
            for e in entities
        ],
        "meta": {"total": len(entities)},
    }


@router.get("/entities/{entity_id}")
def get_entity(entity_id: str, db: Session = Depends(get_db)):
    e = db.query(Entity).filter(Entity.id == entity_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Entity not found")
    children = get_children(db, entity_id)
    owners = get_owners(db, entity_id)
    return _entity_to_jsonapi(e, children, owners)


@router.post("/entities", status_code=201)
def create_entity(body: EntityCreate, db: Session = Depends(get_db)):
    e = Entity(**body.model_dump())
    db.add(e)
    db.flush()
    db.add(AuditTrail(entity_type="entity", entity_id=e.id, action="CREATE", change_source="api"))
    db.commit()
    return _entity_to_jsonapi(e)


@router.patch("/entities/{entity_id}")
def update_entity(entity_id: str, body: EntityUpdate, db: Session = Depends(get_db)):
    e = db.query(Entity).filter(Entity.id == entity_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Entity not found")
    updates = body.model_dump(exclude_unset=True)
    for field, value in updates.items():
        old = getattr(e, field)
        setattr(e, field, value)
        db.add(AuditTrail(entity_type="entity", entity_id=e.id, action="UPDATE",
                          field_changed=field, old_value=str(old), new_value=str(value), change_source="api"))
    db.commit()
    return _entity_to_jsonapi(e)


@router.delete("/entities/{entity_id}")
def delete_entity(entity_id: str, db: Session = Depends(get_db)):
    e = db.query(Entity).filter(Entity.id == entity_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Entity not found")
    e.is_active = False
    db.add(AuditTrail(entity_type="entity", entity_id=e.id, action="DELETE", change_source="api"))
    db.commit()
    return {"message": "Entity deactivated"}


@router.get("/entities/{entity_id}/children")
def entity_children(entity_id: str, db: Session = Depends(get_db)):
    children = get_children(db, entity_id)
    return {
        "data": [
            {
                "id": c["entity"].id, "type": "entities",
                "attributes": {
                    "original_name": c["entity"].original_name,
                    "display_name": c["entity"].display_name,
                    "model_type": c["entity"].model_type,
                    "custodian": c["entity"].custodian,
                    "ownership_percentage": c["ownership_percentage"],
                },
            }
            for c in children
        ]
    }


@router.get("/entities/{entity_id}/owners")
def entity_owners(entity_id: str, db: Session = Depends(get_db)):
    owners = get_owners(db, entity_id)
    return {
        "data": [
            {
                "id": o["entity"].id, "type": "entities",
                "attributes": {
                    "original_name": o["entity"].original_name,
                    "model_type": o["entity"].model_type,
                    "ownership_percentage": o["ownership_percentage"],
                },
            }
            for o in owners
        ]
    }


@router.get("/entities/{entity_id}/hierarchy")
def entity_hierarchy(entity_id: str, db: Session = Depends(get_db)):
    tree = get_hierarchy(db, entity_id)
    if not tree:
        raise HTTPException(status_code=404, detail="Entity not found")
    return {"data": tree}


# --- Positions ---

@router.get("/positions")
def list_positions(db: Session = Depends(get_db)):
    positions = db.query(Position).filter(Position.is_active == True).all()
    return {
        "data": [
            {
                "id": p.id,
                "owner_entity_id": p.owner_entity_id,
                "owned_entity_id": p.owned_entity_id,
                "ownership_percentage": float(p.ownership_percentage),
                "value": float(p.value) if p.value else None,
                "currency": p.currency,
            }
            for p in positions
        ]
    }


@router.post("/positions", status_code=201)
def create_position(body: PositionCreate, db: Session = Depends(get_db)):
    p = Position(
        owner_entity_id=body.owner_entity_id,
        owned_entity_id=body.owned_entity_id,
        ownership_percentage=body.ownership_percentage,
        value=body.value,
        currency=body.currency,
    )
    db.add(p)
    db.flush()
    db.add(AuditTrail(entity_type="position", entity_id=p.id, action="CREATE", change_source="api"))
    db.commit()
    return {"data": {"id": p.id, "owner_entity_id": p.owner_entity_id, "owned_entity_id": p.owned_entity_id}}

from __future__ import annotations
from typing import Optional, Tuple
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.audit_trail import AuditTrail

router = APIRouter(prefix="/api/v1", tags=["audit"])


@router.get("/audit-trail")
def list_audit(
    entity_id: Optional[str] = None,
    action: Optional[str] = None,
    change_source: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = Query(100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
):
    q = db.query(AuditTrail)
    if entity_id:
        q = q.filter(AuditTrail.entity_id == entity_id)
    if action:
        q = q.filter(AuditTrail.action == action.upper())
    if change_source:
        q = q.filter(AuditTrail.change_source == change_source)
    if start_date:
        q = q.filter(AuditTrail.created_at >= date.fromisoformat(start_date))
    if end_date:
        q = q.filter(AuditTrail.created_at <= date.fromisoformat(end_date))

    total = q.count()
    entries = q.order_by(AuditTrail.created_at.desc()).offset(offset).limit(limit).all()

    return {
        "data": [
            {
                "id": a.id,
                "entity_type": a.entity_type,
                "entity_id": a.entity_id,
                "action": a.action,
                "field_changed": a.field_changed,
                "old_value": a.old_value,
                "new_value": a.new_value,
                "changed_by": a.changed_by,
                "change_source": a.change_source,
                "import_batch_id": a.import_batch_id,
                "created_at": str(a.created_at),
            }
            for a in entries
        ],
        "meta": {"total": total, "limit": limit, "offset": offset},
    }


@router.get("/audit-trail/entity/{entity_id}")
def audit_for_entity(entity_id: str, db: Session = Depends(get_db)):
    entries = (
        db.query(AuditTrail)
        .filter(AuditTrail.entity_id == entity_id)
        .order_by(AuditTrail.created_at.desc())
        .all()
    )
    return {
        "data": [
            {
                "id": a.id,
                "entity_type": a.entity_type,
                "action": a.action,
                "field_changed": a.field_changed,
                "old_value": a.old_value,
                "new_value": a.new_value,
                "changed_by": a.changed_by,
                "change_source": a.change_source,
                "created_at": str(a.created_at),
            }
            for a in entries
        ]
    }

from __future__ import annotations
from typing import Optional, Tuple
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.import_batch import ImportBatch
from app.services.import_pipeline import process_import

router = APIRouter(prefix="/api/v1", tags=["imports"])


@router.post("/imports")
async def upload_import(
    file: UploadFile = File(...),
    import_type: str = Form("TRANSACTIONS"),
    is_dry_run: bool = Form(False),
    db: Session = Depends(get_db),
):
    content = (await file.read()).decode("utf-8-sig")  # handle BOM
    result = process_import(
        db=db,
        file_content=content,
        import_type=import_type.upper(),
        file_name=file.filename or "unknown.csv",
        is_dry_run=is_dry_run,
        imported_by="operations",
    )
    return result


@router.get("/imports")
def list_imports(
    status: Optional[str] = None,
    import_type: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(ImportBatch)
    if status:
        q = q.filter(ImportBatch.status == status)
    if import_type:
        q = q.filter(ImportBatch.import_type == import_type.upper())

    batches = q.order_by(ImportBatch.started_at.desc()).all()
    return {
        "data": [
            {
                "id": b.id,
                "import_type": b.import_type,
                "file_name": b.file_name,
                "status": b.status,
                "total_rows": b.total_rows,
                "successful_rows": b.successful_rows,
                "failed_rows": b.failed_rows,
                "warning_rows": b.warning_rows,
                "is_dry_run": b.is_dry_run,
                "imported_by": b.imported_by,
                "started_at": str(b.started_at) if b.started_at else None,
                "completed_at": str(b.completed_at) if b.completed_at else None,
            }
            for b in batches
        ],
        "meta": {"total": len(batches)},
    }


@router.get("/imports/{batch_id}")
def get_import(batch_id: str, db: Session = Depends(get_db)):
    b = db.query(ImportBatch).filter(ImportBatch.id == batch_id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Import batch not found")
    return {
        "id": b.id,
        "import_type": b.import_type,
        "file_name": b.file_name,
        "status": b.status,
        "total_rows": b.total_rows,
        "successful_rows": b.successful_rows,
        "failed_rows": b.failed_rows,
        "warning_rows": b.warning_rows,
        "is_dry_run": b.is_dry_run,
        "error_details": b.error_details or [],
        "imported_by": b.imported_by,
        "started_at": str(b.started_at) if b.started_at else None,
        "completed_at": str(b.completed_at) if b.completed_at else None,
    }


@router.get("/imports/{batch_id}/results")
def get_import_results(batch_id: str, db: Session = Depends(get_db)):
    b = db.query(ImportBatch).filter(ImportBatch.id == batch_id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Import batch not found")
    return {
        "batch_id": b.id,
        "status": b.status,
        "summary": {
            "total_rows": b.total_rows,
            "successful": b.successful_rows,
            "failed": b.failed_rows,
            "warnings": b.warning_rows,
        },
        "errors": [e for e in (b.error_details or []) if e.get("severity") == "ERROR"],
        "warnings": [e for e in (b.error_details or []) if e.get("severity") == "WARNING"],
    }

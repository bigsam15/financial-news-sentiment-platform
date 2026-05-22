from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.history_service import (
    clear_analysis_history,
    delete_analysis_record,
    get_analysis_history,
    get_analytics_summary,
)

router = APIRouter(
    prefix="/api",
    tags=["Analysis History"],
)


@router.get("/history")
def list_history(limit: int = 25, db: Session = Depends(get_db)):
    try:
        return {
            "total_returned": limit,
            "records": get_analysis_history(db=db, limit=limit),
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/analytics/summary")
def analytics_summary(db: Session = Depends(get_db)):
    try:
        return get_analytics_summary(db=db)

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.delete("/history/{record_id}")
def delete_history_record(record_id: int, db: Session = Depends(get_db)):
    deleted = delete_analysis_record(db=db, record_id=record_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Analysis record not found.")

    return {
        "message": "Analysis record deleted successfully.",
        "record_id": record_id,
    }


@router.delete("/history")
def clear_history(db: Session = Depends(get_db)):
    deleted_count = clear_analysis_history(db=db)

    return {
        "message": "Analysis history cleared successfully.",
        "deleted_count": deleted_count,
    }
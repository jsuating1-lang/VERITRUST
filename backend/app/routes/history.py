from fastapi import APIRouter, Query
from app.database.db import clear_history, get_history
from app.models.schemas import HistoryResponse

router = APIRouter(prefix="/api/history", tags=["Scan History"])


@router.get("", response_model=HistoryResponse)
def history(limit: int = Query(50, ge=1, le=200), scan_type: str | None = Query(None, pattern="^(url|sms|media)$")):
    items = get_history(limit=limit, scan_type=scan_type)
    return HistoryResponse(items=items)


@router.delete("", status_code=200)
def delete_history(scan_type: str | None = Query(None, pattern="^(url|sms|media)$")):
    deleted = clear_history(scan_type=scan_type)
    return {"deleted": deleted}

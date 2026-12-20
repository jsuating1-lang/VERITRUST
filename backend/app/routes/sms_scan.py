from fastapi import APIRouter
from app.models.schemas import ScanResponse, SMSScanRequest
from app.services.sms_analyzer import analyze_sms
from app.database.db import log_scan

router = APIRouter(prefix="/api/scan", tags=["SMS Scan"])


@router.post("/sms", response_model=ScanResponse)
def scan_sms(payload: SMSScanRequest):
    result = analyze_sms(payload.message)
    log_scan("sms", payload.message, result.trust_score, result.verdict, result.checks)
    return result

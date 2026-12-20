from fastapi import APIRouter
from app.models.schemas import ScanResponse, URLScanRequest
from app.services.url_analyzer import analyze_url
from app.database.db import log_scan

router = APIRouter(prefix="/api/scan", tags=["URL Scan"])


@router.post("/url", response_model=ScanResponse)
def scan_url(payload: URLScanRequest):
    result = analyze_url(payload.url)
    log_scan("url", payload.url, result.trust_score, result.verdict, result.checks)
    return result

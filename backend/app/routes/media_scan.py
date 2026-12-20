from fastapi import APIRouter, File, UploadFile, HTTPException
from app.models.schemas import ScanResponse
from app.services.media_analyzer import analyze_media
from app.database.db import log_scan

router = APIRouter(prefix="/api/scan", tags=["Media Scan"])

MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "application/pdf"}


@router.post("/media", response_model=ScanResponse)
async def scan_media(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported file type. Upload JPG, PNG, WebP, or PDF.")

    content = await file.read(MAX_FILE_SIZE + 1)
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File is too large. Maximum size is 10 MB.")

    result = analyze_media(file.filename or "upload", file.content_type or "", content)
    log_scan("media", file.filename or "upload", result.trust_score, result.verdict, result.checks)
    return result

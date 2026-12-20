from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class CheckItem(BaseModel):
    text: str
    level: Literal["safe", "warn", "danger"]
    penalty: int = 0


class ScanResponse(BaseModel):
    trust_score: int = Field(..., ge=0, le=100)
    verdict: str
    description: str
    checks: List[CheckItem]
    meta: Optional[str] = ""


class URLScanRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048)


class SMSScanRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)


class HistoryItem(BaseModel):
    id: int
    scan_type: Literal["url", "sms", "media"]
    target_preview: str
    trust_score: int = Field(..., ge=0, le=100)
    verdict: str
    checks: List[CheckItem]
    created_at: str


class HistoryResponse(BaseModel):
    items: List[HistoryItem]

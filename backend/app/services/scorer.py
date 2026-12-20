from typing import List
from app.models.schemas import CheckItem, ScanResponse


def build_scan_response(raw_score: int, checks: List[CheckItem], meta: str = "") -> ScanResponse:
    score = max(0, min(100, int(round(raw_score))))

    if score >= 75:
        verdict = "Likely Safe"
        description = "Low risk detected based on current verification checks."
    elif score >= 45:
        verdict = "Suspicious — Proceed With Caution"
        description = "Multiple warning signs found. Verify the source independently."
    else:
        verdict = "High Risk — Potential Scam / Tampering"
        description = "Strong indicators of phishing, social engineering, or manipulation."

    return ScanResponse(
        trust_score=score,
        verdict=verdict,
        description=description,
        checks=checks,
        meta=meta,
    )

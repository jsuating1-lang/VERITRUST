import re
from app.models.schemas import CheckItem, ScanResponse
from app.services.scorer import build_scan_response

RULES = [
    {
        "label": "Urgency or threat language",
        "terms": ["urgent", "immediately", "suspended", "locked", "within 24 hours", "final warning", "action required", "terminated"],
        "penalty": 25,
        "level": "danger",
    },
    {
        "label": "OTP / credential harvesting attempt",
        "terms": ["otp", "one-time password", "pin", "cvv", "password", "verify your account", "confirm your identity"],
        "penalty": 35,
        "level": "danger",
    },
    {
        "label": "Financial / prize / crypto lure",
        "terms": ["congratulations", "you won", "lottery", "free cash", "crypto", "guaranteed return", "unclaimed", "claim your prize"],
        "penalty": 25,
        "level": "warn",
    },
    {
        "label": "Delivery / government / e-wallet impersonation cues",
        "terms": ["package pending", "delivery failed", "customs fee", "redelivery", "tax refund", "bir", "gcash", "maya"],
        "penalty": 20,
        "level": "warn",
    },
]


def analyze_sms(message: str) -> ScanResponse:
    text = message.strip()
    if not text:
        return build_scan_response(0, [CheckItem(text="Empty message provided", level="danger", penalty=-100)])

    lower = text.lower()
    score = 100
    checks: list[CheckItem] = []

    for rule in RULES:
        hits = [term for term in rule["terms"] if term in lower]
        if hits:
            score -= rule["penalty"]
            preview = '", "'.join(hits[:3])
            checks.append(
                CheckItem(
                    text=f'{rule["label"]} ("{preview}")',
                    level=rule["level"],
                    penalty=-rule["penalty"],
                )
            )

    urls = re.findall(r"(https?://\S+|bit\.ly/\S+|tinyurl\.com/\S+)", text, flags=re.IGNORECASE)
    if urls:
        score -= 15
        checks.append(CheckItem(text=f"Contains {len(urls)} embedded link(s) — verify before clicking", level="warn", penalty=-15))

    if not checks:
        checks.append(CheckItem(text="No common SMS phishing or social engineering triggers found", level="safe", penalty=0))

    return build_scan_response(score, checks, meta=f"Message length: {len(text)} characters")

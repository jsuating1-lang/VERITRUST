import re
from urllib.parse import urlparse
from app.models.schemas import CheckItem, ScanResponse
from app.services.scorer import build_scan_response

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "rb.gy", "is.gd", "cutt.ly", "shorturl.at"}
BAD_TLDS = (".xyz", ".top", ".zip", ".mov", ".click", ".tk", ".ml", ".ga", ".cf", ".gq", ".vip", ".work")
PHISHING_KEYWORDS = ("login", "verify", "secure", "update", "bank", "account", "password", "otp", "suspended", "claim")


def analyze_url(raw_url: str) -> ScanResponse:
    raw_url = raw_url.strip()
    if not raw_url:
        return build_scan_response(0, [CheckItem(text="Empty URL provided", level="danger", penalty=-100)])

    normalized = raw_url if raw_url.startswith(("http://", "https://")) else f"http://{raw_url}"
    parsed = urlparse(normalized)
    host = (parsed.hostname or "").lower()
    full = normalized.lower()

    if not host or "." not in host:
        return build_scan_response(10, [CheckItem(text="Malformed or invalid URL structure", level="danger", penalty=-90)])

    score = 100
    checks: list[CheckItem] = []

    if parsed.scheme != "https":
        score -= 20
        checks.append(CheckItem(text="Insecure connection (uses HTTP instead of HTTPS)", level="warn", penalty=-20))
    else:
        checks.append(CheckItem(text="Encrypted HTTPS protocol detected", level="safe", penalty=0))

    if re.match(r"^(\d{1,3}\.){3}\d{1,3}$", host):
        score -= 35
        checks.append(CheckItem(text="Uses a raw IP address instead of a registered domain", level="danger", penalty=-35))

    if host in SHORTENERS or any(host.endswith(f".{s}") for s in SHORTENERS):
        score -= 25
        checks.append(CheckItem(text="URL shortener hides the true destination", level="warn", penalty=-25))

    if host.endswith(BAD_TLDS):
        tld = host[host.rfind("."):]
        score -= 25
        checks.append(CheckItem(text=f"High-risk top-level domain ({tld})", level="danger", penalty=-25))

    if "xn--" in host:
        score -= 35
        checks.append(CheckItem(text="Punycode detected (possible lookalike/homograph domain)", level="danger", penalty=-35))

    if len(host.split(".")) >= 4:
        score -= 15
        checks.append(CheckItem(text="Excessive subdomains used to obscure the real domain", level="warn", penalty=-15))

    matched_kw = [k for k in PHISHING_KEYWORDS if k in full]
    if len(matched_kw) >= 2:
        score -= 20
        checks.append(
            CheckItem(text=f"Multiple phishing keywords found: {', '.join(matched_kw)}", level="warn", penalty=-20)
        )

    if "@" in raw_url:
        score -= 30
        checks.append(CheckItem(text="Contains '@' symbol — common redirect obfuscation trick", level="danger", penalty=-30))

    if len(checks) == 1 and checks[0].level == "safe":
        checks.append(CheckItem(text="No known URL phishing patterns matched", level="safe", penalty=0))

    return build_scan_response(score, checks, meta=f"Parsed Host: {host}")

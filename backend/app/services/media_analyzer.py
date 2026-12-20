import io
import re
from PIL import Image
from app.models.schemas import CheckItem, ScanResponse
from app.services.scorer import build_scan_response

EDITORS = ("adobe photoshop", "gimp", "canva", "lightroom", "pixlr", "snapseed")
AI_MARKERS = ("midjourney", "dall-e", "stable diffusion", "comfyui", "automatic1111", "invokeai", "firefly", "c2pa", "ai generated")


def analyze_media(filename: str, content_type: str, data: bytes) -> ScanResponse:
    score = 100
    checks: list[CheckItem] = []

    if re.search(r"\.(jpg|jpeg|png|pdf|doc|docx)\.(exe|bat|scr|js|zip|apk)$", filename, re.IGNORECASE):
        score -= 50
        checks.append(CheckItem(text="Dangerous double file extension detected", level="danger", penalty=-50))

    # Inspect header bytes for printable metadata strings
    header_ascii = data[:131072].decode("latin-1", errors="ignore").lower()

    found_editors = [ed for ed in EDITORS if ed in header_ascii]
    if found_editors:
        score -= 20
        checks.append(CheckItem(text=f"Editing software metadata found: {', '.join(found_editors)}", level="warn", penalty=-20))

    found_ai = [ai for ai in AI_MARKERS if ai in header_ascii]
    if found_ai:
        score -= 40
        checks.append(CheckItem(text=f"Synthetic / AI-generation marker detected: {', '.join(found_ai)}", level="danger", penalty=-40))

    # Deep EXIF check via Pillow for supported images
    if content_type.startswith("image/"):
        try:
            with Image.open(io.BytesIO(data)) as img:
                exif = img.getexif()
                if content_type in ("image/jpeg", "image/jpg"):
                    if not exif:
                        score -= 15
                        checks.append(CheckItem(text="No EXIF camera metadata present (may be stripped or re-saved)", level="warn", penalty=-15))
                    else:
                        checks.append(CheckItem(text=f"EXIF metadata present ({len(exif)} tag(s))", level="safe", penalty=0))
        except Exception:
            score -= 15
            checks.append(CheckItem(text="Unable to parse image header cleanly", level="warn", penalty=-15))

    if not checks:
        checks.append(CheckItem(text="No tampering or synthetic metadata markers detected", level="safe", penalty=0))

    meta = f"File: {filename} • MIME: {content_type or 'unknown'} • Size: {len(data) / 1024:.1f} KB"
    return build_scan_response(score, checks, meta=meta)

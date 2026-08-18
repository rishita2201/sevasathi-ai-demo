"""
Document Intelligence: extracts text from PDF/DOCX/images (OCR), then runs
deterministic regex-based detection for dates, registration numbers, and
obligation keywords. An optional LLM pass produces a plain-language summary
and risk framing, grounded strictly in the extracted text (no invention).
"""
import re
import os
from typing import Dict, Any, List

DATE_PATTERN = re.compile(
    r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
    r"[a-z]*\s+\d{4})\b", re.IGNORECASE)

REG_NUMBER_PATTERNS = {
    "GSTIN": re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}\d[Z]{1}[A-Z\d]{1}\b"),
    "UDYAM": re.compile(r"\bUDYAM-[A-Z]{2}-\d{2}-\d{7}\b", re.IGNORECASE),
    "PAN": re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),
}

OBLIGATION_KEYWORDS = [
    "submit", "file", "pay", "respond", "renew", "deposit", "furnish",
    "comply", "produce documents", "attend", "clarify", "reply",
]

RISK_KEYWORDS_HIGH = ["penalty", "prosecution", "cancellation", "show cause", "demand notice", "seizure"]
RISK_KEYWORDS_MEDIUM = ["reminder", "discrepancy", "mismatch", "verification"]


def extract_text_from_pdf(path: str) -> str:
    import fitz  # PyMuPDF
    text_parts = []
    with fitz.open(path) as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts).strip()


def extract_text_from_docx(path: str) -> str:
    import docx
    document = docx.Document(path)
    return "\n".join(p.text for p in document.paragraphs).strip()


def extract_text_from_image(path: str) -> str:
    import pytesseract
    from PIL import Image
    try:
        image = Image.open(path)
        return pytesseract.image_to_string(image).strip()
    except Exception:
        # Tesseract binary may not be installed on the host - degrade gracefully
        return ""


def extract_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(path)
    if ext == ".docx":
        return extract_text_from_docx(path)
    if ext in (".jpg", ".jpeg", ".png"):
        return extract_text_from_image(path)
    return ""


def mask_entity(value: str) -> str:
    """Mask sensitive identifiers for on-screen display (last 4 chars visible)."""
    if len(value) <= 4:
        return "*" * len(value)
    return "*" * (len(value) - 4) + value[-4:]


def detect_document_type(text: str) -> str:
    lower = text.lower()
    if any(k in lower for k in ["show cause", "notice", "demand"]):
        return "notice"
    if any(k in lower for k in ["certificate", "certify"]):
        return "certificate"
    if any(k in lower for k in ["registration", "udyam", "incorporation"]):
        return "registration"
    if any(k in lower for k in ["invoice", "bill of supply"]):
        return "invoice"
    return "other"


def detect_risk_level(text: str, has_near_deadline: bool) -> str:
    lower = text.lower()
    if any(k in lower for k in RISK_KEYWORDS_HIGH):
        return "CRITICAL" if has_near_deadline else "HIGH"
    if any(k in lower for k in RISK_KEYWORDS_MEDIUM):
        return "MEDIUM"
    return "LOW"


def analyze_document(text: str) -> Dict[str, Any]:
    if not text:
        return {
            "document_type": "unknown",
            "summary": "No extractable text was found (the file may be a low-quality scan).",
            "important_dates": [],
            "detected_obligations": [],
            "action_items": [],
            "entities": {},
            "risk_level": "LOW",
            "confidence": "low",
        }

    dates = list(dict.fromkeys(DATE_PATTERN.findall(text)))[:5]

    entities: Dict[str, str] = {}
    for label, pattern in REG_NUMBER_PATTERNS.items():
        match = pattern.search(text)
        if match:
            entities[label] = mask_entity(match.group(0))

    obligations = []
    for keyword in OBLIGATION_KEYWORDS:
        idx = text.lower().find(keyword)
        if idx != -1:
            snippet = text[max(0, idx - 30): idx + 80].strip().replace("\n", " ")
            obligations.append(snippet)
        if len(obligations) >= 4:
            break

    action_items: List[str] = []
    if obligations:
        action_items.append("Review the highlighted obligation text and prepare a response.")
    if dates:
        action_items.append(f"Note the key date: {dates[0]}.")
    if not action_items:
        action_items.append("No explicit action items detected - review the document manually.")

    doc_type = detect_document_type(text)
    risk = detect_risk_level(text, has_near_deadline=bool(dates))

    summary = f"This appears to be a {doc_type} document."
    if dates:
        summary += f" It references {len(dates)} date(s), most notably {dates[0]}."
    if obligations:
        summary += " It contains at least one action-required obligation."

    return {
        "document_type": doc_type,
        "summary": summary,
        "important_dates": dates,
        "detected_obligations": obligations,
        "action_items": action_items,
        "entities": entities,
        "risk_level": risk,
        "confidence": "high" if (dates or obligations) else "medium",
    }

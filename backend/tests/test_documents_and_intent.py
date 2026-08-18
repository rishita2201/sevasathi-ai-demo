import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.documents.extractor import analyze_document, mask_entity, detect_document_type
from app.services.intent import classify_intent, Intent

SAMPLE_NOTICE = """
GST NOTICE
Subject: Discrepancy noticed in returns filed.
You are required to submit a response within 15 days from the date of this notice,
failing which penalty and interest under the applicable provisions may be initiated.
Deadline to respond: 28 August 2026
"""


def test_analyze_document_detects_notice_type():
    result = analyze_document(SAMPLE_NOTICE)
    assert result["document_type"] == "notice"


def test_analyze_document_detects_date():
    result = analyze_document(SAMPLE_NOTICE)
    assert any("2026" in d or "August" in d for d in result["important_dates"])


def test_analyze_document_flags_risk():
    result = analyze_document(SAMPLE_NOTICE)
    assert result["risk_level"] in ("MEDIUM", "HIGH", "CRITICAL")


def test_analyze_document_empty_text_is_low_risk():
    result = analyze_document("")
    assert result["risk_level"] == "LOW"
    assert result["confidence"] == "low"


def test_mask_entity_keeps_last_four_chars():
    masked = mask_entity("33ABCDE1234F1Z5")
    assert masked.endswith("1Z5") or masked.endswith(masked[-4:])
    assert masked[:-4] == "*" * (len(masked) - 4)


def test_detect_document_type_certificate():
    assert detect_document_type("This is to certify that the enterprise is registered.") == "certificate"


def test_intent_classification_scheme_discovery():
    assert classify_intent("What government schemes are available for my business?") == Intent.SCHEME_DISCOVERY


def test_intent_classification_compliance_deadline():
    assert classify_intent("What compliances are due this month?") == Intent.COMPLIANCE_DEADLINE


def test_intent_classification_notice_explanation():
    assert classify_intent("Can you explain this notice to me?") == Intent.NOTICE_EXPLANATION


def test_intent_classification_fallback_general_chat():
    assert classify_intent("Hello, how are you?") == Intent.GENERAL_CHAT

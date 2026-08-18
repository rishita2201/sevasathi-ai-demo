"""
Lightweight deterministic intent classification with keyword rules.
Kept deterministic (not LLM-only) so routing/UI-rendering decisions never
depend on a model that might be offline. The LLM is layered on top only to
generate the natural-language answer, not to decide app logic.
"""
import re
from enum import Enum


class Intent(str, Enum):
    GENERAL_GOVERNMENT_SERVICE = "GENERAL_GOVERNMENT_SERVICE"
    SCHEME_DISCOVERY = "SCHEME_DISCOVERY"
    SCHEME_ELIGIBILITY = "SCHEME_ELIGIBILITY"
    DOCUMENT_REQUIREMENTS = "DOCUMENT_REQUIREMENTS"
    APPLICATION_PROCESS = "APPLICATION_PROCESS"
    MSME_COMPLIANCE = "MSME_COMPLIANCE"
    COMPLIANCE_DEADLINE = "COMPLIANCE_DEADLINE"
    COMPLIANCE_RISK = "COMPLIANCE_RISK"
    NOTICE_EXPLANATION = "NOTICE_EXPLANATION"
    DOCUMENT_ANALYSIS = "DOCUMENT_ANALYSIS"
    TRANSLATION = "TRANSLATION"
    GENERAL_CHAT = "GENERAL_CHAT"


_RULES = [
    (Intent.COMPLIANCE_DEADLINE, [r"due\s+this\s+month", r"deadline", r"when\s+is.*due", r"upcoming"]),
    (Intent.COMPLIANCE_RISK, [r"risk", r"overdue", r"penalty", r"high[- ]risk"]),
    (Intent.NOTICE_EXPLANATION, [r"notice", r"explain.*notice", r"what does this notice mean"]),
    (Intent.DOCUMENT_ANALYSIS, [r"uploaded", r"this document", r"attached (file|document)"]),
    (Intent.MSME_COMPLIANCE, [r"compliance", r"gst return", r"labour law", r"shops.*establishment",
                               r"factory", r"license renewal", r"filing"]),
    (Intent.SCHEME_ELIGIBILITY, [r"am i eligible", r"eligibility", r"do i qualify", r"check eligib"]),
    (Intent.SCHEME_DISCOVERY, [r"scheme", r"subsidy", r"loan", r"pmegp", r"mudra", r"government support",
                                r"financial assistance"]),
    (Intent.DOCUMENT_REQUIREMENTS, [r"documents? (do i|are) need", r"what documents", r"required documents"]),
    (Intent.APPLICATION_PROCESS, [r"how (do|to) (i )?(apply|register)", r"application process", r"steps to"]),
    (Intent.TRANSLATION, [r"translate", r"in tamil", r"in hindi", r"simple (tamil|hindi|language)"]),
    (Intent.GENERAL_GOVERNMENT_SERVICE, [r"certificate", r"registration", r"government service", r"license"]),
]


def classify_intent(message: str) -> Intent:
    text = message.lower()
    for intent, patterns in _RULES:
        for pattern in patterns:
            if re.search(pattern, text):
                return intent
    return Intent.GENERAL_CHAT

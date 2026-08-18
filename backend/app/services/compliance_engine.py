"""
Deterministic compliance scoring. Per architecture principle: risk/score
math is NEVER delegated to the LLM - only explained by it afterwards.
"""
from datetime import datetime
from typing import List, Dict, Any


def score_compliance(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    items: list of dicts with keys: status, priority, due_date (datetime|None), category
    Returns overall score (0-100), risk_level, reasons, recommendations, breakdown by category.
    """
    if not items:
        return {
            "score": 100, "risk_level": "LOW",
            "reasons": ["No compliance obligations on record yet."],
            "recommendations": ["Add your business profile to auto-detect applicable compliances."],
            "breakdown": {},
        }

    score = 100
    reasons: List[str] = []
    now = datetime.utcnow()
    category_scores: Dict[str, List[int]] = {}

    for item in items:
        status = item.get("status", "upcoming")
        priority = item.get("priority", "medium")
        due_date = item.get("due_date")
        category = item.get("category", "General")
        penalty = 0

        if status == "overdue":
            penalty = 25 if priority in ("high", "critical") else 15
            reasons.append(f"⚠ Overdue: {item.get('title', category)}")
        elif status == "at_risk":
            penalty = 12
            reasons.append(f"⚠ At risk: {item.get('title', category)}")
        elif status == "upcoming" and due_date:
            days_left = (due_date - now).days
            if days_left <= 3:
                penalty = 10
                reasons.append(f"⚠ Due within 3 days: {item.get('title', category)}")
            elif days_left <= 10:
                penalty = 4
        elif status == "completed":
            penalty = -2  # small positive contribution, capped later

        score -= penalty
        category_scores.setdefault(category, []).append(max(0, 100 - penalty * 8))

    score = max(0, min(100, score))

    if score >= 85:
        risk_level = "LOW"
    elif score >= 65:
        risk_level = "MEDIUM"
    elif score >= 40:
        risk_level = "HIGH"
    else:
        risk_level = "CRITICAL"

    if not reasons:
        reasons = ["✓ No overdue filings", "✓ All tracked obligations are on schedule"]

    recommendations = []
    if risk_level in ("HIGH", "CRITICAL"):
        recommendations.append("Resolve overdue items immediately to avoid penalties.")
    if risk_level in ("MEDIUM", "HIGH", "CRITICAL"):
        recommendations.append("Prepare documents in advance for upcoming deadlines.")
    recommendations.append("Review your compliance calendar weekly.")

    breakdown = {cat: round(sum(v) / len(v)) for cat, v in category_scores.items()}

    return {
        "score": score,
        "risk_level": risk_level,
        "reasons": reasons[:6],
        "recommendations": recommendations,
        "breakdown": breakdown,
    }

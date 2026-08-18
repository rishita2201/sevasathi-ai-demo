"""
Rule-based (+ optional AI-explained) scheme recommendation engine.
Deterministic matching logic; the LLM is only used later to phrase the
"why this recommendation" explanation in natural language if desired.
"""
from typing import Dict, Any, List


def _rule_match(rules: Dict[str, Any], profile: Dict[str, Any]) -> tuple[int, List[str]]:
    """
    rules example:
    {
      "max_investment_lakh": 50,
      "min_investment_lakh": 0,
      "business_types": ["Manufacturing", "Services"],
      "max_employees": 50,
      "new_enterprise_only": true,
      "states": ["ANY"],
      "gender_priority": ["Woman", "Any"]
    }
    """
    score = 0
    max_score = 0
    reasons: List[str] = []

    # Investment / turnover range
    max_score += 30
    turnover = profile.get("annual_turnover_lakh", 0)
    lo = rules.get("min_investment_lakh", 0)
    hi = rules.get("max_investment_lakh", 10**9)
    if lo <= turnover <= hi:
        score += 30
        reasons.append("✓ Suitable investment/turnover range")

    # Business type
    max_score += 25
    business_type = profile.get("business_type", "")
    allowed_types = rules.get("business_types", ["ANY"])
    if "ANY" in allowed_types or business_type in allowed_types:
        score += 25
        reasons.append("✓ Eligible business category")

    # Employee count
    max_score += 15
    max_emp = rules.get("max_employees", 10**6)
    if profile.get("employees", 0) <= max_emp:
        score += 15
        reasons.append("✓ Within employee-count limit")

    # New enterprise
    max_score += 15
    if rules.get("new_enterprise_only"):
        if profile.get("age_years", 0) <= 3:
            score += 15
            reasons.append("✓ New enterprise")
    else:
        score += 15

    # State
    max_score += 10
    allowed_states = rules.get("states", ["ANY"])
    if "ANY" in allowed_states or profile.get("state") in allowed_states:
        score += 10
        reasons.append("✓ Available in your state")

    # Gender priority (bonus, not exclusionary)
    max_score += 5
    gender_pref = rules.get("gender_priority", ["ANY"])
    if "ANY" in gender_pref or profile.get("owner_gender") in gender_pref:
        score += 5

    match_pct = round((score / max_score) * 100) if max_score else 0
    return match_pct, reasons


def recommend_schemes(schemes: List[Dict[str, Any]], profile: Dict[str, Any],
                       min_score: int = 40, top_n: int = 6) -> List[Dict[str, Any]]:
    results = []
    for scheme in schemes:
        rules = scheme.get("eligibility_rules") or {}
        match_score, reasons = _rule_match(rules, profile)
        if match_score >= min_score:
            results.append({
                "scheme_id": scheme["id"],
                "name": scheme["name"],
                "short_code": scheme.get("short_code"),
                "match_score": match_score,
                "reasons": reasons if reasons else ["✓ General eligibility criteria met"],
            })
    results.sort(key=lambda r: r["match_score"], reverse=True)
    return results[:top_n]

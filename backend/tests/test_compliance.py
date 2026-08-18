import sys, os
from datetime import datetime, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.compliance_engine import score_compliance


def test_no_items_returns_perfect_score():
    result = score_compliance([])
    assert result["score"] == 100
    assert result["risk_level"] == "LOW"


def test_overdue_high_priority_lowers_score_significantly():
    items = [{"title": "GST Return", "status": "overdue", "priority": "high",
              "category": "GST", "due_date": datetime.utcnow() - timedelta(days=5)}]
    result = score_compliance(items)
    assert result["score"] <= 80
    assert result["risk_level"] in ("MEDIUM", "HIGH", "CRITICAL")


def test_all_completed_items_keep_score_high():
    items = [{"title": "Filing A", "status": "completed", "priority": "medium",
              "category": "Tax", "due_date": None} for _ in range(5)]
    result = score_compliance(items)
    assert result["score"] >= 90
    assert result["risk_level"] == "LOW"


def test_multiple_overdue_critical_pushes_to_critical_band():
    items = [{"title": f"Item {i}", "status": "overdue", "priority": "critical",
              "category": "Licensing", "due_date": datetime.utcnow() - timedelta(days=10)}
             for i in range(4)]
    result = score_compliance(items)
    assert result["risk_level"] in ("HIGH", "CRITICAL")


def test_breakdown_has_category_keys():
    items = [{"title": "A", "status": "upcoming", "priority": "low", "category": "GST",
              "due_date": datetime.utcnow() + timedelta(days=20)}]
    result = score_compliance(items)
    assert "GST" in result["breakdown"]

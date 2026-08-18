"""
Seeds the SQLite database with:
  - a demo user + business profile ("Aruna Textiles")
  - 15 government services
  - 15 government schemes
  - 20 MSME compliance items (clearly flagged as demo/synthetic data)
  - 10 notifications

Run:  python scripts/seed_db.py
Safe to re-run - it clears and reseeds reference + demo data each time.
"""
import os
import sys
import json
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database.session import SessionLocal, Base, engine
from app.models import *  # noqa
from app.core.security import hash_password

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))


def load_json(relative_path):
    with open(os.path.join(DATA_DIR, relative_path), "r", encoding="utf-8") as f:
        return json.load(f)


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    print("Clearing existing reference + demo data...")
    db.query(ComplianceDeadline).delete()
    db.query(ComplianceItem).delete()
    db.query(GovernmentService).delete()
    db.query(GovernmentScheme).delete()
    db.query(Notification).delete()
    db.commit()

    # ---- Demo user ----
    user = db.query(User).filter(User.email == "demo@sevasathi.ai").first()
    if not user:
        user = User(full_name="Rishita Kumar", email="demo@sevasathi.ai",
                    hashed_password=hash_password("demo1234"), is_demo=True, preferred_language="en")
        db.add(user)
        db.commit()
        db.refresh(user)
    print(f"Demo user: {user.email} (id={user.id})")

    # ---- Business profile ----
    if not user.business_profile:
        profile = BusinessProfile(
            user_id=user.id, business_name="Aruna Textiles", industry="Textile Manufacturing",
            business_type="Manufacturing", state="Tamil Nadu", district="Coimbatore",
            employees=18, annual_turnover_lakh=45.0, age_years=4, owner_gender="Woman",
            owner_age=34, registration_status="udyam", udyam_number="UDYAM-TN-03-0045218",
        )
        db.add(profile)
        db.commit()
        print("Seeded business profile: Aruna Textiles")

    # ---- Government services ----
    services = load_json("government/services.json")
    for s in services:
        db.add(GovernmentService(**s))
    db.commit()
    print(f"Seeded {len(services)} government services")

    # ---- Government schemes ----
    schemes = load_json("schemes/schemes.json")
    for s in schemes:
        db.add(GovernmentScheme(**s))
    db.commit()
    print(f"Seeded {len(schemes)} government schemes")

    # ---- Compliance items (demo data) ----
    compliance_rules = load_json("compliance/compliance_rules.json")
    now = datetime.utcnow()
    # Sprinkle in a couple of intentionally overdue items for a realistic demo
    overdue_indices = {2, 9}
    for idx, c in enumerate(compliance_rules):
        item = ComplianceItem(
            user_id=user.id, title=c["title"], category=c["category"], description=c["description"],
            frequency=c["frequency"], documents_required=c["documents_required"], priority=c["priority"],
            is_demo_data=True,
            status="overdue" if idx in overdue_indices else "upcoming",
        )
        db.add(item)
        db.commit()
        db.refresh(item)

        days = c["days_from_now"]
        due_date = now - timedelta(days=abs(days) // 3 + 1) if idx in overdue_indices else now + timedelta(days=days)
        deadline = ComplianceDeadline(compliance_item_id=item.id, due_date=due_date,
                                       recommended_action=f"Prepare and submit: {c['title']}")
        db.add(deadline)
    # Mark a few as completed for a realistic health score
    completed_titles = ["MSME Udyam Details Update", "Employee PF/ESI KYC Update"]
    for item in db.query(ComplianceItem).filter(ComplianceItem.title.in_(completed_titles)).all():
        item.status = "completed"
        for d in item.deadlines:
            d.completed = True
            d.completed_at = now
    db.commit()
    print(f"Seeded {len(compliance_rules)} compliance items")

    # ---- Notifications ----
    notifications = [
        ("GST filing deadline in 5 days", "GSTR-3B for the current period is due soon.", "critical"),
        ("Factory License renewal in 30 days", "Renew before expiry to avoid disruption.", "warning"),
        ("MSME Udyam Details Update completed", "Your Udyam details are up to date.", "success"),
        ("New scheme potentially available", "You may be eligible for CGTMSE collateral-free credit.", "info"),
        ("PF Monthly Return due in 3 days", "Submit your ECR filing to avoid penalty.", "critical"),
        ("Fire Safety NOC expiring soon", "Renewal recommended before 15 September 2026.", "warning"),
        ("Pollution Control consent renewal due", "Submit effluent test report with your application.", "warning"),
        ("Document analyzed: GST Notice", "A high-risk GST notice was detected in your uploads.", "critical"),
        ("Compliance health improved", "Your score rose after completing 2 pending items.", "success"),
        ("Labour inspection notice received", "Response required within 10 working days.", "critical"),
    ]
    for title, message, level in notifications:
        db.add(Notification(user_id=user.id, title=title, message=message, level=level))
    db.commit()
    print(f"Seeded {len(notifications)} notifications")

    db.close()
    print("\nSeed complete.")


if __name__ == "__main__":
    seed()

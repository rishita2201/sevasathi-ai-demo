import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    os.environ["DATABASE_URL"] = f"sqlite:///{tmp_path_factory.mktemp('db')}/test.db"
    os.environ["CHROMA_PATH"] = str(tmp_path_factory.mktemp("chroma"))
    from app.main import app
    return TestClient(app)


def test_root(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert "llm" in body and "vector_db" in body and "database" in body


def test_demo_login_creates_user(client):
    resp = client.post("/api/auth/demo-login")
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert body["user"]["is_demo"] is True


def test_services_endpoint_empty_ok(client):
    resp = client.get("/api/services")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_scheme_recommendation_endpoint(client):
    payload = {
        "business_name": "Test Co", "industry": "Textile", "business_type": "Manufacturing",
        "state": "Tamil Nadu", "employees": 10, "annual_turnover_lakh": 20, "age_years": 1,
        "registration_status": "unregistered",
    }
    resp = client.post("/api/schemes/recommend", json=payload)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_dashboard_requires_demo_user(client):
    client.post("/api/auth/demo-login")
    resp = client.get("/api/dashboard")
    assert resp.status_code == 200
    body = resp.json()
    assert "msme_compliance" in body

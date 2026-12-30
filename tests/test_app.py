"""API tests. They use a temporary SQLite file, never the real database."""

import os
import tempfile

# Must be set before importing the app, because db.py reads it on import.
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app

NEW_CLAIM = {
    "policy_number": "POL-001",
    "claimant_name": "Jane Smith",
    "description": "Water damage in kitchen",
    "amount": "1250.50",
}


@pytest.fixture
def client():
    """Start each test with empty tables."""
    Base.metadata.drop_all(engine)
    with TestClient(app) as test_client:  # "with" runs the startup code
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "ClaimTrack" in response.text


def test_create_and_list_claim(client):
    response = client.post("/api/claims", json=NEW_CLAIM)
    assert response.status_code == 201
    created = response.json()
    assert created["status"] == "Submitted"
    assert created["amount"] == "1250.50"

    claims = client.get("/api/claims").json()
    assert len(claims) == 1
    assert claims[0]["id"] == created["id"]


def test_negative_amount_is_rejected(client):
    response = client.post("/api/claims", json={**NEW_CLAIM, "amount": "-5"})
    assert response.status_code == 422


def test_update_status(client):
    claim_id = client.post("/api/claims", json=NEW_CLAIM).json()["id"]
    response = client.patch(f"/api/claims/{claim_id}", json={"status": "Approved"})
    assert response.status_code == 200
    assert client.get("/api/claims").json()[0]["status"] == "Approved"


def test_invalid_status_is_rejected(client):
    claim_id = client.post("/api/claims", json=NEW_CLAIM).json()["id"]
    response = client.patch(f"/api/claims/{claim_id}", json={"status": "Lost"})
    assert response.status_code == 422


def test_update_missing_claim_returns_404(client):
    response = client.patch("/api/claims/999", json={"status": "Approved"})
    assert response.status_code == 404

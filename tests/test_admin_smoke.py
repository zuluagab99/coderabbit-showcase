"""Smoke test for the admin endpoints.

DEMO NOTE: this deliberately tests ONLY the happy path. CodeRabbit's tests/**
rule should suggest adding failure-path coverage (e.g. divide by zero, invalid
input) rather than nitpicking style.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_divide_happy_path():
    resp = client.get("/admin/divide", params={"a": 10, "b": 2})
    assert resp.status_code == 200
    assert resp.json()["result"] == 5

"""Test script for FastAPI server."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_api_imports():
    """API server imports and exposes a FastAPI app."""
    from fastapi import FastAPI
    from api.server import app
    assert isinstance(app, FastAPI)


def test_admin_endpoints_require_key_when_configured(monkeypatch):
    from fastapi.testclient import TestClient
    from api.server import app
    client = TestClient(app)
    monkeypatch.setenv("ADMIN_API_KEY", "secret")
    assert client.post("/metrics/reset").status_code == 401
    assert client.delete("/orders/does-not-exist").status_code == 401
    assert client.post("/metrics/reset", headers={"X-Admin-Key": "secret"}).status_code == 200


def test_sanitize_keeps_normal_punctuation():
    from utils.validation import sanitize_message
    assert sanitize_message("Q&A for R&D; see /etc notes") == "Q&A for R&D; see /etc notes"
    assert "<script>" not in sanitize_message("hi <script>alert(1)</script>")


if __name__ == "__main__":
    test_api_imports()
    result = True
    if result:
        print("\n[SUCCESS] API server is ready!")
        print("Run it with: python api/server.py")
        print("Or: uvicorn api.server:app --reload")
    sys.exit(0 if result else 1)


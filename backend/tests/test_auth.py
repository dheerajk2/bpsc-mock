import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}

def test_login_and_me():
    # login
    res = client.post("/api/auth/login", json={
        "email": "admin@bpsc.com",
        "password": "ChangeMe123!"
    })
    assert res.status_code == 200
    token = res.json()["access_token"]

    # /me
    res = client.get("/api/users/me", headers={
        "Authorization": f"Bearer {token}"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["email"] == "admin@bpsc.com"
    assert data["role"] == "ADMIN"


import pytest
from fastapi.testclient import TestClient
from backend.app.db import session
from backend.app.main import app
from backend.app.core.version import read_version
client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_about():
    response = client.get("/about")
    assert response.status_code == 200
    assert response.json()["api_version"] == read_version()   # Episode 033: no hard-coded number
    assert response.json()["environment"] == "development"


def test_routes_still_registered():
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/health", "/about", "/api/v1/products", "/api/v1/products/{product_id}", "/api/v1/auth/register", "/api/v1/auth/login", "/api/v1/auth/me", "/api/v1/auth/refresh", "/api/v1/auth/logout", "/api/v1/auth/logout-all", "/api/v1/auth/change-password","/api/v1/auth/forgot-password", "/api/v1/auth/reset-password","/api/v1/auth/verify-email", "/api/v1/auth/resend-verification","/api/v1/auth/google","/api/v1/auth/2fa/setup", "/api/v1/auth/2fa/qr",
    "/api/v1/auth/2fa/enable", "/api/v1/auth/2fa/verify","/api/v1/auth/2fa/enable", "/api/v1/auth/2fa/verify","/api/v1/audit-logs"} <= set(paths)
    assert "/products" not in paths   # business endpoints only under /api/v1


def test_database_health_ok(monkeypatch):
    monkeypatch.setattr(session, "get_database_version", lambda: "PostgreSQL 17.0")
    response = client.get("/health/db")
    assert response.status_code == 200
    assert response.json() == {"database": "ok", "version": "PostgreSQL 17.0"}


def test_database_health_down(monkeypatch):
    from sqlalchemy.exc import OperationalError

    def broken():
        raise OperationalError("SELECT version()", {}, Exception("connection refused"))

    monkeypatch.setattr(session, "get_database_version", broken)
    response = client.get("/health/db")
    assert response.status_code == 503
    assert response.json()["message"] == "Database is not reachable"
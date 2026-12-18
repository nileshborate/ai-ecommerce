"""Login with JWT: POST /api/v1/auth/login and GET /api/v1/auth/me (Episode 029)."""
import base64
import json
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from backend.app.core import security
from backend.app.core.config import settings
from backend.app.core.security import create_access_token, decode_access_token
from backend.app.models import User
from backend.app.services.user_service import create_user

EMAIL, PASSWORD = "priya@example.com", "mango river 2026"


@pytest.fixture
def user(db):
    return create_user(db, email=EMAIL, full_name="Priya Sharma", password=PASSWORD)


def login(client, username=EMAIL, password=PASSWORD):
    # A FORM, not JSON: data=..., exactly like the Swagger Authorize dialog sends it.
    return client.post("/auth/login", data={"username": username, "password": password})


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


# ---------- login ----------

def test_login_returns_a_token(client, user):
    response = login(client)
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == settings.access_token_expire_minutes * 60
    payload = decode_access_token(body["access_token"])
    assert payload["sub"] == str(user.id) and payload["type"] == "access"
    assert 0 < payload["exp"] - payload["iat"] <= settings.access_token_expire_minutes * 60


def test_token_payload_has_no_secrets(client, user):
    token = login(client).json()["access_token"]
    # Anyone can read the payload WITHOUT the key: so nothing secret may be inside.
    readable = jwt.decode(token, options={"verify_signature": False})
    assert set(readable) == {"sub", "type", "iat", "exp"}
    assert PASSWORD not in token and EMAIL not in str(readable)


def test_email_is_case_insensitive(client, user):
    assert login(client, username="  PRIYA@example.com ").status_code == 200


def test_login_updates_last_login_at(client, db, user):
    assert user.last_login_at is None
    login(client)
    db.refresh(user)
    assert user.last_login_at is not None


@pytest.mark.parametrize("username, password", [(EMAIL, "wrong password 1"), ("nobody@example.com", PASSWORD)])
def test_wrong_email_or_password_same_401(client, user, username, password):
    response = login(client, username, password)
    assert response.status_code == 401
    assert response.json()["message"] == "Invalid email or password"
    assert response.json()["code"] == "unauthorized"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_unknown_email_still_checks_a_hash(client, monkeypatch):
    calls = []
    real = security.password_hash.verify
    monkeypatch.setattr(security.password_hash, "verify", lambda p, h: calls.append(h) or real(p, h))
    login(client, "nobody@example.com", PASSWORD)
    assert calls == [security.DUMMY_HASH]      # same slow work as a wrong password


def test_inactive_user_cannot_login(client, db, user):
    user.is_active = False
    db.commit()
    assert login(client).status_code == 401


def test_login_needs_form_data_not_json(client, user):
    response = client.post("/auth/login", json={"username": EMAIL, "password": PASSWORD})
    assert response.status_code == 422


# ---------- protected endpoint /auth/me ----------

def test_me_with_token(client, user):
    token = login(client).json()["access_token"]
    response = client.get("/auth/me", headers=bearer(token))
    assert response.status_code == 200
    assert response.json()["email"] == EMAIL
    assert "password_hash" not in response.json()


def test_me_without_token_is_401(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.parametrize("token", ["abc", "a.b.c", ""])
def test_me_with_garbage_token_is_401(client, user, token):
    response = client.get("/auth/me", headers=bearer(token))
    assert response.status_code == 401


def test_expired_token_is_401(client, user):
    token = create_access_token(user.id, expires_minutes=-1)
    response = client.get("/auth/me", headers=bearer(token))
    assert response.status_code == 401
    assert response.json()["message"] == "Token expired"


def test_token_signed_with_another_key_is_401(client, user):
    now = datetime.now(timezone.utc)
    fake = jwt.encode({"sub": str(user.id), "type": "access", "iat": now, "exp": now + timedelta(minutes=5)},"hacker-secret-key-hacker-secret-key", algorithm="HS256")
    assert client.get("/auth/me", headers=bearer(fake)).status_code == 401


def test_changed_payload_breaks_the_signature(client, db, user):
    other = create_user(db, email="admin@example.com", full_name="Admin", password=PASSWORD)
    header, payload, signature = login(client).json()["access_token"].split(".")
    data = json.loads(base64.urlsafe_b64decode(payload + "=="))
    data["sub"] = str(other.id)                     # try to become another user
    forged_payload = base64.urlsafe_b64encode(json.dumps(data).encode()).decode().rstrip("=")
    response = client.get("/auth/me", headers=bearer(f"{header}.{forged_payload}.{signature}"))
    assert response.status_code == 401


def test_alg_none_token_is_rejected(client, user):
    unsigned = jwt.encode({"sub": str(user.id), "type": "access", "iat": 1, "exp": 9999999999}, None, algorithm="none")
    assert client.get("/auth/me", headers=bearer(unsigned)).status_code == 401


def test_token_of_deleted_or_blocked_user_is_401(client, db, user):
    token = login(client).json()["access_token"]
    user.is_active = False
    db.commit()
    assert client.get("/auth/me", headers=bearer(token)).status_code == 401
    db.delete(user)
    db.commit()
    assert client.get("/auth/me", headers=bearer(token)).status_code == 401


def test_production_refuses_the_default_secret():
    from backend.app.core.config import Settings
    with pytest.raises(ValueError):
        Settings(environment="production", jwt_secret_key="dev-only-change-me-in-env-file-0123456789")
    with pytest.raises(ValueError):
        Settings(environment="production", jwt_secret_key="short")
    # Episode 036: production also needs its own TOTP_ENCRYPTION_KEY.
    assert Settings(environment="production", jwt_secret_key="x" * 40,
                    totp_encryption_key="y" * 40).jwt_secret_key == "x" * 40
    
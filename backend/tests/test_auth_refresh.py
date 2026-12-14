"""Refresh tokens, rotation and logout (Episode 030)."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from backend.app.core.config import settings
from backend.app.core.security import hash_refresh_token
from backend.app.main import app
from backend.app.models import RefreshToken
from backend.app.services.user_service import create_user

EMAIL, PASSWORD = "priya@example.com", "mango river 2026"


@pytest.fixture
def user(db):
    return create_user(db, email=EMAIL, full_name="Priya Sharma", password=PASSWORD)


def login(client):
    response = client.post("/auth/login", data={"username": EMAIL, "password": PASSWORD})
    assert response.status_code == 200
    return response.json()


def refresh(client, token):
    return client.post("/auth/refresh", json={"refresh_token": token})


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


# ---------- login gives two tokens ----------

def test_login_returns_access_and_refresh_token(client, db, user):
    body = login(client)
    assert body["refresh_expires_in"] == settings.refresh_token_expire_days * 24 * 3600
    assert body["refresh_token"] != body["access_token"]
    assert len(body["refresh_token"]) >= 60


def test_only_the_hash_is_stored(client, db, user):
    raw = login(client)["refresh_token"]
    row = db.scalar(select(RefreshToken))
    assert row.token_hash == hash_refresh_token(raw)
    assert raw not in row.token_hash and len(row.token_hash) == 64
    assert row.user_id == user.id and row.revoked_at is None


def test_each_login_is_its_own_session(client, db, user):
    login(client)
    login(client)
    rows = db.scalars(select(RefreshToken)).all()
    assert len(rows) == 2 and rows[0].family_id != rows[1].family_id


# ---------- refresh + rotation ----------

def test_refresh_returns_a_new_pair(client, user):
    first = login(client)
    response = refresh(client, first["refresh_token"])
    assert response.status_code == 200
    second = response.json()
    assert second["refresh_token"] != first["refresh_token"]
    assert client.get("/auth/me", headers=bearer(second["access_token"])).status_code == 200


def test_rotation_keeps_the_same_family(client, db, user):
    first = login(client)
    refresh(client, first["refresh_token"])
    old, new = db.scalars(select(RefreshToken).order_by(RefreshToken.id)).all()
    assert old.revoked_at is not None and new.revoked_at is None
    assert old.family_id == new.family_id


def test_reuse_of_an_old_token_revokes_the_whole_family(client, db, user):
    first = login(client)
    second = refresh(client, first["refresh_token"]).json()      # real user refreshes
    stolen = refresh(client, first["refresh_token"])             # attacker uses the OLD token
    assert stolen.status_code == 401
    assert stolen.json()["message"] == "Refresh token reused, please log in again"
    # Now even the real user's newest token is dead: log in again.
    assert refresh(client, second["refresh_token"]).status_code == 401


def test_reuse_does_not_touch_other_devices(client, db, user):
    phone = login(client)
    laptop = login(client)
    refresh(client, phone["refresh_token"])
    refresh(client, phone["refresh_token"])                      # reuse on the phone family
    assert refresh(client, laptop["refresh_token"]).status_code == 200


def test_unknown_refresh_token_is_401(client, user):
    response = refresh(client, "x" * 64)
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_expired_refresh_token_is_401(client, db, user):
    raw = login(client)["refresh_token"]
    row = db.scalar(select(RefreshToken))
    row.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
    db.commit()
    response = refresh(client, raw)
    assert response.status_code == 401
    assert response.json()["message"] == "Refresh token expired, please log in again"


def test_blocked_user_cannot_refresh(client, db, user):
    raw = login(client)["refresh_token"]
    user.is_active = False
    db.commit()
    assert refresh(client, raw).status_code == 401


def test_access_token_is_not_a_refresh_token(client, user):
    access = login(client)["access_token"]
    assert refresh(client, access).status_code == 401


@pytest.mark.parametrize("body", [{}, {"refresh_token": "short"}, {"refresh_token": "x" * 64, "user_id": 1}])
def test_refresh_body_validation_is_422(client, body):
    assert client.post("/auth/refresh", json=body).status_code == 422


# ---------- logout ----------

def test_logout_revokes_this_device(client, user):
    tokens = login(client)
    assert client.post("/auth/logout", json={"refresh_token": tokens["refresh_token"]}).status_code == 204
    assert refresh(client, tokens["refresh_token"]).status_code == 401


def test_logout_twice_or_unknown_is_still_204(client, user):
    tokens = login(client)
    for _ in range(2):
        assert client.post("/auth/logout", json={"refresh_token": tokens["refresh_token"]}).status_code == 204
    assert client.post("/auth/logout", json={"refresh_token": "y" * 64}).status_code == 204


def test_access_token_still_works_until_it_expires(client, user):
    tokens = login(client)
    client.post("/auth/logout", json={"refresh_token": tokens["refresh_token"]})
    # Honest limit of JWT: the short access token lives on (max 15 minutes).
    assert client.get("/auth/me", headers=bearer(tokens["access_token"])).status_code == 200


def test_logout_all_ends_every_device(client, user):
    phone, laptop = login(client), login(client)
    response = client.post("/auth/logout-all", headers=bearer(laptop["access_token"]))
    assert response.status_code == 204
    assert refresh(client, phone["refresh_token"]).status_code == 401
    assert refresh(client, laptop["refresh_token"]).status_code == 401


def test_logout_all_needs_an_access_token(client):
    assert client.post("/auth/logout-all").status_code == 401


# ---------- carry-over from Episode 029 ----------

def test_swagger_remembers_the_token():
    assert app.swagger_ui_parameters == {"persistAuthorization": True}


def test_refresh_token_never_in_logs(client, user, caplog):
    caplog.set_level("DEBUG", logger="shopsphere")
    first = login(client)
    refresh(client, first["refresh_token"])
    refresh(client, first["refresh_token"])          # reuse → warning log
    assert first["refresh_token"] not in caplog.text
    assert "Refresh token reuse detected" in caplog.text

"""My account: change password and edit profile (Episode 031)."""
from pathlib import Path

import pytest
from sqlalchemy import select

from backend.app.core.security import verify_password
from backend.app.models import RefreshToken
from backend.app.services.user_service import create_user

EMAIL, PASSWORD, NEW_PASSWORD = "priya@example.com", "mango river 2026", "blue lotus 2027"


@pytest.fixture
def user(db):
    return create_user(db, email=EMAIL, full_name="Priya Sharma", password=PASSWORD, mobile="9876543210")


def login(client, password=PASSWORD):
    return client.post("/auth/login", data={"username": EMAIL, "password": password})


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def change(client, access, current=PASSWORD, new=NEW_PASSWORD):
    return client.post("/auth/change-password", headers=bearer(access), json={"current_password": current, "new_password": new})


# ---------- carry-over from Episode 030: the leaked key ----------

def test_env_example_has_no_real_jwt_secret():
    # .env.example goes to GitHub. A real key there = anyone can sign tokens.
    lines = (Path(__file__).resolve().parents[1] / ".env.example").read_text().splitlines()
    values = dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))
    assert values["JWT_SECRET_KEY"].strip() == "change-me"


# ---------- change password ----------

def test_change_password_works_and_returns_new_tokens(client, db, user):
    tokens = login(client).json()
    response = change(client, tokens["access_token"])
    assert response.status_code == 200
    body = response.json()
    assert body["access_token"] != tokens["access_token"]
    db.refresh(user)
    assert verify_password(NEW_PASSWORD, user.password_hash)
    assert user.password_changed_at is not None


def test_old_password_no_longer_logs_in(client, user):
    change(client, login(client).json()["access_token"])
    assert login(client).status_code == 401
    assert login(client, NEW_PASSWORD).status_code == 200


def test_wrong_current_password_is_400(client, db, user):
    tokens = login(client).json()
    response = change(client, tokens["access_token"], current="wrong password 1")
    assert response.status_code == 400
    assert response.json()["message"] == "Current password is incorrect"
    db.refresh(user)
    assert verify_password(PASSWORD, user.password_hash)          # nothing changed


def test_other_devices_are_logged_out(client, user):
    phone = login(client).json()
    laptop = login(client).json()
    change(client, laptop["access_token"])
    # The phone's refresh token is revoked ...
    assert client.post("/auth/refresh", json={"refresh_token": phone["refresh_token"]}).status_code == 401
    # ... and its access token is rejected at once, not after 15 minutes.
    response = client.get("/auth/me", headers=bearer(phone["access_token"]))
    assert response.status_code == 401
    assert response.json()["message"] == "Password changed, please log in again"


def test_this_device_stays_logged_in(client, user):
    laptop = login(client).json()
    new = change(client, laptop["access_token"]).json()
    assert client.get("/auth/me", headers=bearer(new["access_token"])).status_code == 200
    assert client.post("/auth/refresh", json={"refresh_token": new["refresh_token"]}).status_code == 200


def test_all_old_refresh_tokens_revoked(client, db, user):
    login(client)
    login(client)
    tokens = login(client).json()
    change(client, tokens["access_token"])
    rows = db.scalars(select(RefreshToken).order_by(RefreshToken.id)).all()
    assert [r.revoked_at is None for r in rows] == [False, False, False, True]   # only the new one lives


@pytest.mark.parametrize("new, reason", [
    ("short1", "at least 8 characters"),
    ("onlyletters", "at least one digit"),
    ("password123", "not a common password"),
    (PASSWORD, "different from the current password"),
])
def test_weak_or_same_new_password_is_422(client, user, new, reason):
    response = change(client, login(client).json()["access_token"], new=new)
    assert response.status_code == 422
    assert reason in str(response.json())


def test_new_password_cannot_contain_email_name(client, user):
    response = change(client, login(client).json()["access_token"], new="priya 2027 river")
    assert response.status_code == 422
    assert "email" in str(response.json())


def test_change_password_needs_a_token(client):
    response = client.post("/auth/change-password", json={"current_password": PASSWORD, "new_password": NEW_PASSWORD})
    assert response.status_code == 401


def test_change_password_rejects_extra_fields(client, user):
    response = client.post("/auth/change-password", headers=bearer(login(client).json()["access_token"]), json={"current_password": PASSWORD, "new_password": NEW_PASSWORD, "user_id": 2})
    assert response.status_code == 422


def test_password_never_in_logs(client, user, caplog):
    caplog.set_level("DEBUG", logger="shopsphere")
    change(client, login(client).json()["access_token"])
    assert PASSWORD not in caplog.text and NEW_PASSWORD not in caplog.text
    assert "Password changed" in caplog.text


# ---------- edit profile ----------

def test_update_name_only(client, user):
    access = login(client).json()["access_token"]
    response = client.patch("/auth/me", headers=bearer(access), json={"full_name": "  Priya S. Sharma "})
    assert response.status_code == 200
    body = response.json()
    assert body["full_name"] == "Priya S. Sharma"
    assert body["mobile"] == "9876543210"            # not sent = not touched
    assert "password_hash" not in body


def test_update_mobile_and_remove_it(client, user):
    access = login(client).json()["access_token"]
    assert client.patch("/auth/me", headers=bearer(access), json={"mobile": "9123456789"}).json()["mobile"] == "9123456789"
    assert client.patch("/auth/me", headers=bearer(access), json={"mobile": None}).json()["mobile"] is None


def test_mobile_of_another_user_is_409(client, db, user):
    create_user(db, email="rahul@example.com", full_name="Rahul Patil", password="green tiger 2026", mobile="9000000001")
    access = login(client).json()["access_token"]
    response = client.patch("/auth/me", headers=bearer(access), json={"mobile": "9000000001"})
    assert response.status_code == 409


def test_keeping_my_own_mobile_is_fine(client, user):
    access = login(client).json()["access_token"]
    assert client.patch("/auth/me", headers=bearer(access), json={"mobile": "9876543210"}).status_code == 200


@pytest.mark.parametrize("body", [
    {},                                        # nothing to update
    {"full_name": None},                       # name cannot be removed
    {"full_name": "A"},                        # too short
    {"mobile": "12345"},                       # not an Indian mobile
    {"is_active": False},                      # not allowed: extra="forbid"
    {"email": "new@example.com"},              # email change needs verification: later
    {"full_name": "Priya", "password_hash": "x"},
])
def test_invalid_profile_update_is_422(client, user, body):
    access = login(client).json()["access_token"]
    assert client.patch("/auth/me", headers=bearer(access), json=body).status_code == 422


def test_update_profile_needs_a_token(client):
    assert client.patch("/auth/me", json={"full_name": "Hacker"}).status_code == 401

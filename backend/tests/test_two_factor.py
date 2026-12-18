"""Two-factor login for admins (Episode 036).

The tests make codes with pyotp, exactly like the authenticator app on a phone.
"""
from datetime import datetime, timezone

import pyotp
import pytest
from sqlalchemy import select

from backend.app.core import totp
from backend.app.core.config import settings
from backend.app.core.google import GoogleIdentity, get_google_verifier
from backend.app.core.security import create_access_token
from backend.app.main import app
from backend.app.models import BackupCode, Role
from backend.app.services.user_service import create_user

PASSWORD = "admin pass 2026"
PRODUCT_PATH = "/categories"
CATEGORY = {"name": "Chairs", "slug": "chairs"}


@pytest.fixture
def admin(db):
    # An admin WITHOUT two-factor login (like a freshly promoted one).
    return create_user(db, email="boss@example.com", full_name="Boss", password=PASSWORD, role=Role.ADMIN)


def bearer(user):
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


def login(client, email="boss@example.com", password=PASSWORD):
    return client.post("/auth/login", data={"username": email, "password": password})


def turn_on(client, user):
    """Setup + enable, like a real admin with his phone. Returns (secret, backup codes)."""
    secret = client.post("/auth/2fa/setup", headers=bearer(user)).json()["secret"]
    codes = client.post("/auth/2fa/enable", headers=bearer(user),
                        json={"code": pyotp.TOTP(secret).now()}).json()["backup_codes"]
    return secret, codes


def code_for_next_window(secret):
    # The code of the NEXT 30-second window (also accepted: phone clocks are a bit off).
    return pyotp.TOTP(secret).generate_otp(totp.current_step() + 1)


# ---------- admins must turn it on ----------

def test_admin_without_2fa_is_403(client, admin):
    response = client.post(PRODUCT_PATH, json=CATEGORY, headers=bearer(admin))
    assert response.status_code == 403
    assert "two-factor" in response.json()["message"]


def test_rule_can_be_switched_off(client, admin, monkeypatch):
    monkeypatch.setattr(settings, "admin_2fa_required", False)
    assert client.post(PRODUCT_PATH, json=CATEGORY, headers=bearer(admin)).status_code == 201


# ---------- setup + enable ----------

def test_setup_returns_secret_uri_and_qr(client, admin):
    response = client.post("/auth/2fa/setup", headers=bearer(admin))
    assert response.status_code == 200
    body = response.json()
    assert body["otpauth_uri"].startswith("otpauth://totp/ShopSphere:boss%40example.com?secret=")
    qr = client.get("/auth/2fa/qr", headers=bearer(admin))
    assert qr.status_code == 200 and qr.headers["content-type"] == "image/png"
    assert qr.content[:4] == b"\x89PNG"
    assert qr.headers["cache-control"] == "no-store"


def test_secret_is_stored_encrypted(client, db, admin):
    secret = client.post("/auth/2fa/setup", headers=bearer(admin)).json()["secret"]
    db.refresh(admin)
    assert secret not in admin.totp_secret                       # not readable in the database
    assert totp.decrypt_secret(admin.totp_secret) == secret      # but WE can read it


def test_setup_alone_turns_nothing_on(client, db, admin):
    client.post("/auth/2fa/setup", headers=bearer(admin))
    db.refresh(admin)
    assert admin.totp_enabled_at is None
    assert "access_token" in login(client).json()                # still a normal login


def test_enable_with_wrong_code_is_400(client, admin):
    client.post("/auth/2fa/setup", headers=bearer(admin))
    response = client.post("/auth/2fa/enable", headers=bearer(admin), json={"code": "000000"})
    assert response.status_code == 400 and response.json()["message"] == "Invalid code"


def test_enable_without_setup_is_400(client, admin):
    assert client.post("/auth/2fa/enable", headers=bearer(admin), json={"code": "123456"}).status_code == 400


def test_enable_gives_10_backup_codes_stored_as_hashes(client, db, admin):
    _, codes = turn_on(client, admin)
    assert len(codes) == 10 and len(set(codes)) == 10
    stored = db.scalars(select(BackupCode.code_hash)).all()
    assert len(stored) == 10 and codes[0] not in stored          # only hashes
    db.refresh(admin)
    assert admin.totp_enabled_at is not None


def test_setup_again_when_on_is_409(client, admin):
    turn_on(client, admin)
    assert client.post("/auth/2fa/setup", headers=bearer(admin)).status_code == 409


def test_enable_logs_out_other_devices(client, admin):
    refresh_token = login(client).json()["refresh_token"]        # a session with the password only
    turn_on(client, admin)
    assert client.post("/auth/refresh", json={"refresh_token": refresh_token}).status_code == 401


# ---------- logging in with two factors ----------

def test_password_alone_gives_only_a_challenge(client, admin):
    turn_on(client, admin)
    body = login(client).json()
    assert body["two_factor_required"] is True
    assert "access_token" not in body
    # The challenge token is NOT an access token.
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {body['challenge_token']}"}).status_code == 401


def test_password_plus_code_logs_in(client, admin):
    secret, _ = turn_on(client, admin)
    challenge = login(client).json()["challenge_token"]
    response = client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": code_for_next_window(secret)})
    assert response.status_code == 200
    token = response.json()["access_token"]
    assert client.post(PRODUCT_PATH, json=CATEGORY, headers={"Authorization": f"Bearer {token}"}).status_code == 201


def test_wrong_code_is_400(client, admin):
    turn_on(client, admin)
    challenge = login(client).json()["challenge_token"]
    response = client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": "000000"})
    assert response.status_code == 400


def test_same_code_cannot_be_used_twice(client, admin):
    secret, _ = turn_on(client, admin)
    code = code_for_next_window(secret)
    challenge = login(client).json()["challenge_token"]
    assert client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": code}).status_code == 200
    challenge = login(client).json()["challenge_token"]
    assert client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": code}).status_code == 400


def test_backup_code_works_once(client, db, admin):
    _, codes = turn_on(client, admin)
    challenge = login(client).json()["challenge_token"]
    first = codes[0].upper()                                      # case and dash do not matter
    assert client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": first}).status_code == 200
    assert client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": first}).status_code == 400
    assert len(db.scalars(select(BackupCode).where(BackupCode.used_at.is_not(None))).all()) == 1


def test_fake_or_access_token_as_challenge_is_401(client, admin):
    secret, _ = turn_on(client, admin)
    for fake in ["x" * 40, create_access_token(admin.id)]:
        response = client.post("/auth/2fa/verify", json={"challenge_token": fake, "code": code_for_next_window(secret)})
        assert response.status_code == 401


def test_customer_without_2fa_logs_in_as_before(client, db):
    create_user(db, email="priya@example.com", full_name="Priya", password="green field 2031")
    assert "access_token" in login(client, "priya@example.com", "green field 2031").json()


def test_google_login_also_needs_the_code(client, admin):
    turn_on(client, admin)
    identity = GoogleIdentity(sub="google-9", email="boss@example.com", email_verified=True, name="Boss")
    app.dependency_overrides[get_google_verifier] = lambda: (lambda token: identity)
    body = client.post("/auth/google", json={"id_token": "google-token-" + "x" * 20}).json()
    assert body["two_factor_required"] is True and "access_token" not in body


# ---------- the TOTP helpers ----------

def test_codes_match_an_authenticator_app():
    secret = totp.new_secret()
    app_code = pyotp.TOTP(secret).now()                  # what the phone shows
    assert totp.verify_code(secret, app_code, None) is not None


def test_old_window_is_rejected():
    secret = totp.new_secret()
    old = pyotp.TOTP(secret).generate_otp(totp.current_step() - 3)   # 90 seconds ago
    assert totp.verify_code(secret, old, None) is None


def test_backup_code_hash_ignores_case_and_dash():
    assert totp.hash_backup_code("ABCDE-12345") == totp.hash_backup_code(" abcde12345 ")


def test_swagger_offers_a_paste_token_option():
    schemes = app.openapi()["components"]["securitySchemes"]
    assert {"OAuth2PasswordBearer", "HTTPBearer"} <= set(schemes)


def test_me_shows_2fa_status(client, admin):
    assert client.get("/auth/me", headers=bearer(admin)).json()["totp_enabled_at"] is None
    turn_on(client, admin)
    assert client.get("/auth/me", headers=bearer(admin)).json()["totp_enabled_at"] is not None

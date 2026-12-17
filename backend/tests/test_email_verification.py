"""Email verification after sign-up (Episode 034)."""
import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from backend.app.core import email as mailer
from backend.app.core.deps import require_verified_email
from backend.app.models import EmailVerificationToken, User
from backend.app.services.user_service import create_user

EMAIL, PASSWORD = "rahul@example.com", "blue river 2030"
NEW_USER = {"email": EMAIL, "full_name": "Rahul Patil", "password": PASSWORD}

@pytest.fixture
def outbox(monkeypatch):
    sent = []
    monkeypatch.setattr(mailer, "send_email", lambda to, subject, body: sent.append({"to": to, "subject": subject, "body": body}))
    return sent

def token_from(mail) -> str:
    return re.search(r"token=([\w-]+)", mail["body"]).group(1)

def verify(client, token):
    return client.post("/auth/verify-email", json={"token": token})

def login_headers(client):
    token = client.post("/auth/login", data={"username": EMAIL, "password": PASSWORD}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

# ---------- sign-up sends the email ----------

def test_register_sends_a_verification_email(client, outbox):
    response = client.post("/auth/register", json=NEW_USER)
    assert response.status_code == 201
    assert response.json()["email_verified_at"] is None          # not verified yet
    assert outbox[0]["to"] == EMAIL
    assert outbox[0]["subject"] == "Verify your ShopSphere email"
    assert "http://localhost:5173/verify-email?token=" in outbox[0]["body"]
    
def test_only_the_hash_is_stored(client, db, outbox):
    client.post("/auth/register", json=NEW_USER)
    row = db.scalar(select(EmailVerificationToken))
    assert row.token_hash != token_from(outbox[0]) and len(row.token_hash) == 64

def test_link_lives_24_hours(client, db, outbox):
    client.post("/auth/register", json=NEW_USER)
    row = db.scalar(select(EmailVerificationToken))
    expires = row.expires_at if row.expires_at.tzinfo else row.expires_at.replace(tzinfo=timezone.utc)
    left = expires - datetime.now(timezone.utc)
    assert timedelta(hours=23, minutes=59) < left <= timedelta(hours=24)

def test_unverified_user_can_still_log_in(client, outbox):
    client.post("/auth/register", json=NEW_USER)
    me = client.get("/auth/me", headers=login_headers(client))
    assert me.status_code == 200 and me.json()["email_verified_at"] is None

# ---------- verify ----------
def test_verify_works(client, db, outbox):
    client.post("/auth/register", json=NEW_USER)
    response = verify(client, token_from(outbox[0]))
    assert response.status_code == 200
    assert response.json()["email_verified_at"] is not None
    assert db.scalar(select(User)).email_verified_at is not None

def test_link_works_only_once(client, outbox):
    client.post("/auth/register", json=NEW_USER)
    token = token_from(outbox[0])
    assert verify(client, token).status_code == 200
    response = verify(client, token)
    assert response.status_code == 400
    assert response.json()["message"] == "Invalid or expired verification link"

def test_expired_link_is_400(client, db, outbox):
    client.post("/auth/register", json=NEW_USER)
    row = db.scalar(select(EmailVerificationToken))
    row.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.commit()
    assert verify(client, token_from(outbox[0])).status_code == 400

def test_made_up_token_is_400(client):
    assert verify(client, "x" * 43).status_code == 400

def test_verify_rejects_extra_fields(client):
    assert client.post("/auth/verify-email", json={"token": "x" * 43, "user_id": 1}).status_code == 422

def test_reset_token_cannot_verify(client, db, outbox):
    # Separate tables: a password-reset link is useless here.
    client.post("/auth/register", json=NEW_USER)
    client.post("/auth/forgot-password", json={"email": EMAIL})
    reset_token = token_from(outbox[1])
    assert verify(client, reset_token).status_code == 400

# ---------- resend ----------
def test_resend_kills_the_old_link(client, outbox):
    client.post("/auth/register", json=NEW_USER)
    response = client.post("/auth/resend-verification", headers=login_headers(client))
    assert response.status_code == 202
    assert response.json()["message"] == "Verification email sent"
    old, new = token_from(outbox[0]), token_from(outbox[1])
    assert verify(client, old).status_code == 400
    assert verify(client, new).status_code == 200

def test_resend_when_already_verified(client, outbox):
    client.post("/auth/register", json=NEW_USER)
    verify(client, token_from(outbox[0]))
    response = client.post("/auth/resend-verification", headers=login_headers(client))
    assert response.json()["message"] == "Email is already verified"
    assert len(outbox) == 1                                  # no new email

def test_resend_needs_a_token(client):
    assert client.post("/auth/resend-verification").status_code == 401

# ---------- other ways to be verified ----------
def test_password_reset_also_verifies(client, db, outbox):
    client.post("/auth/register", json=NEW_USER)
    client.post("/auth/forgot-password", json={"email": EMAIL})
    client.post("/auth/reset-password", json={"token": token_from(outbox[1]), "new_password": "green field 2031"})
    assert db.scalar(select(User)).email_verified_at is not None   # the reset link proved the inbox too

def test_terminal_users_are_verified(db):
    user = create_user(db, email="staff@example.com", full_name="Staff User", password="tall tree 2030", verified=True)
    assert user.email_verified_at is not None

# ---------- the dependency for later episodes ----------

def test_require_verified_email(db):
    user = create_user(db, email=EMAIL, full_name="Rahul Patil", password=PASSWORD)
    with pytest.raises(HTTPException) as exc:
        require_verified_email(user)
    assert exc.value.status_code == 403
    user.email_verified_at = datetime.now(timezone.utc)
    assert require_verified_email(user) is user
"""Forgot password and reset link (Episode 033)."""
import re
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from backend.app.core import email as mailer
from backend.app.models import PasswordResetToken, RefreshToken
from backend.app.services.user_service import create_user

EMAIL, PASSWORD, NEW_PASSWORD = "priya@example.com", "green mango 2028", "silver river 2029"
SAME_ANSWER = "If that email is registered, a reset link has been sent."


@pytest.fixture
def outbox(monkeypatch):
    """Catch emails instead of printing them."""
    sent = []
    monkeypatch.setattr(mailer, "send_email", lambda to, subject, body: sent.append({"to": to, "body": body}))
    return sent


@pytest.fixture
def user(db):
    return create_user(db, email=EMAIL, full_name="Priya Sharma", password=PASSWORD)


def forgot(client, email=EMAIL):
    return client.post("/auth/forgot-password", json={"email": email})


def token_from(mail) -> str:
    return re.search(r"token=([\w-]+)", mail["body"]).group(1)


def reset(client, token, new=NEW_PASSWORD):
    return client.post("/auth/reset-password", json={"token": token, "new_password": new})


def login(client, password):
    return client.post("/auth/login", data={"username": EMAIL, "password": password})


# ---------- forgot password ----------

def test_forgot_sends_a_link(client, user, outbox):
    response = forgot(client)
    assert response.status_code == 202
    assert response.json()["message"] == SAME_ANSWER
    assert outbox[0]["to"] == EMAIL
    assert "http://localhost:5173/reset-password?token=" in outbox[0]["body"]


def test_unknown_email_gets_the_same_answer(client, outbox):
    response = forgot(client, "nobody@example.com")
    assert response.status_code == 202
    assert response.json()["message"] == SAME_ANSWER      # nobody learns who has an account
    assert outbox == []                                    # but no email is sent


def test_only_the_hash_is_stored(client, db, user, outbox):
    forgot(client)
    raw = token_from(outbox[0])
    row = db.scalar(select(PasswordResetToken))
    assert row.token_hash != raw and len(row.token_hash) == 64


def test_bad_email_format_is_422(client):
    assert client.post("/auth/forgot-password", json={"email": "not-an-email"}).status_code == 422


# ---------- reset password ----------

def test_reset_works_and_old_password_is_gone(client, user, outbox):
    forgot(client)
    response = reset(client, token_from(outbox[0]))
    assert response.status_code == 200
    assert login(client, PASSWORD).status_code == 401
    assert login(client, NEW_PASSWORD).status_code == 200


def test_link_works_only_once(client, user, outbox):
    forgot(client)
    token = token_from(outbox[0])
    assert reset(client, token).status_code == 200
    response = reset(client, token, new="golden lake 2030")
    assert response.status_code == 400
    assert response.json()["message"] == "Invalid or expired reset link"


def test_new_request_kills_the_old_link(client, user, outbox):
    forgot(client)
    forgot(client)
    old, new = token_from(outbox[0]), token_from(outbox[1])
    assert reset(client, old).status_code == 400
    assert reset(client, new).status_code == 200


def test_expired_link_is_400(client, db, user, outbox):
    forgot(client)
    row = db.scalar(select(PasswordResetToken))
    row.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.commit()
    assert reset(client, token_from(outbox[0])).status_code == 400


def test_made_up_token_is_400(client, user):
    assert reset(client, "x" * 43).status_code == 400


def test_reset_logs_out_every_device(client, db, user, outbox):
    phone = login(client, PASSWORD).json()
    forgot(client)
    reset(client, token_from(outbox[0]))
    assert client.post("/auth/refresh", json={"refresh_token": phone["refresh_token"]}).status_code == 401
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {phone['access_token']}"})
    assert me.status_code == 401
    assert all(r.revoked_at is not None for r in db.scalars(select(RefreshToken)))


@pytest.mark.parametrize("new, reason", [("short1", "at least 8 characters"), ("password123", "not a common password"),("priya 2029 river", "email")])
def test_weak_new_password_is_422(client, user, outbox, new, reason):
    forgot(client)
    response = reset(client, token_from(outbox[0]), new=new)
    assert response.status_code == 422
    assert reason in str(response.json())


def test_weak_password_does_not_use_up_the_link(client, user, outbox):
    forgot(client)
    token = token_from(outbox[0])
    assert reset(client, token, new="priya 2029 river").status_code == 422
    assert reset(client, token).status_code == 200


def test_reset_rejects_extra_fields(client):
    response = client.post("/auth/reset-password", json={"token": "x" * 43, "new_password": NEW_PASSWORD, "user_id": 1})
    assert response.status_code == 422


def test_token_never_in_logs(client, user, caplog):
    caplog.set_level("INFO", logger="shopsphere")
    forgot(client)
    # the DEV EMAIL line contains the link (that IS the email), every other line must not
    lines = [r.getMessage() for r in caplog.records if not r.getMessage().startswith("DEV EMAIL")]
    assert "Password reset link sent" in " ".join(lines)
    assert "token=" not in " ".join(lines)

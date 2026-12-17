"""Login with Google (Episode 035).

The tests never talk to Google: a FAKE verifier replaces the real one, so
they run without internet and we decide what "Google" answers.
"""
import pytest
from sqlalchemy import select

from backend.app.core import google
from backend.app.core.config import settings
from backend.app.core.google import (GoogleIdentity, GoogleNotConfigured, GoogleTokenError, GoogleUnavailable,get_google_verifier)
from backend.app.main import app
from backend.app.models import OAuthAccount, User
from backend.app.services.user_service import create_user

GOOD = "good-google-token-" + "x" * 20
OTHER = "other-google-token-" + "x" * 20
UNVERIFIED = "unverified-token-" + "x" * 20
FAKE_GOOGLE = {
    GOOD: GoogleIdentity(sub="google-111", email="Anita@Gmail.com", email_verified=True, name="Anita Desai"),
    OTHER: GoogleIdentity(sub="google-222", email="rahul@example.com", email_verified=True, name="Rahul Patil"),
    UNVERIFIED: GoogleIdentity(sub="google-333", email="rahul@example.com", email_verified=False, name="Someone"),
}


def fake_verifier(token: str) -> GoogleIdentity:
    if token not in FAKE_GOOGLE:
        raise GoogleTokenError("Wrong number of segments")
    return FAKE_GOOGLE[token]


@pytest.fixture
def client(client):
    # Same name: this client is the normal one + the fake Google.
    app.dependency_overrides[get_google_verifier] = lambda: fake_verifier
    return client


def google_login(client, token=GOOD):
    return client.post("/auth/google", json={"id_token": token})


# ---------- case 3: new email → new customer ----------

def test_new_google_user_gets_an_account(client, db):
    response = google_login(client)
    assert response.status_code == 200
    assert {"access_token", "refresh_token"} <= response.json().keys()
    user = db.scalar(select(User))
    assert user.email == "anita@gmail.com"                    # stored lower-case
    assert user.full_name == "Anita Desai"
    assert user.password_hash is None                         # Google-only: no password
    assert user.email_verified_at is not None                 # Google proved the inbox
    assert user.role == "customer"


def test_our_tokens_work_after_google_login(client):
    token = google_login(client).json()["access_token"]
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200 and me.json()["email"] == "anita@gmail.com"


def test_only_googles_id_is_stored(client, db):
    google_login(client)
    link = db.scalar(select(OAuthAccount))
    assert (link.provider, link.provider_user_id) == ("google", "google-111")
    assert GOOD not in str(link.__dict__)                     # never the Google token


# ---------- case 1: second login ----------

def test_second_login_uses_the_same_account(client, db):
    google_login(client)
    google_login(client)
    assert len(db.scalars(select(User)).all()) == 1
    assert len(db.scalars(select(OAuthAccount)).all()) == 1


# ---------- case 2: existing email → link ----------

def test_existing_password_user_is_linked(client, db):
    user = create_user(db, email="rahul@example.com", full_name="Rahul Patil", password="blue river 2030")
    response = google_login(client, OTHER)
    assert response.status_code == 200
    assert db.scalar(select(OAuthAccount)).user_id == user.id
    db.refresh(user)
    assert user.email_verified_at is not None                 # Google verified it for us
    # The password still works too: one account, two ways to log in.
    login = client.post("/auth/login", data={"username": "rahul@example.com", "password": "blue river 2030"})
    assert login.status_code == 200


def test_unverified_google_email_is_not_linked(client, db):
    create_user(db, email="rahul@example.com", full_name="Rahul Patil", password="blue river 2030")
    response = google_login(client, UNVERIFIED)
    assert response.status_code == 400
    assert response.json()["message"] == "Google has not verified this email address"
    assert db.scalar(select(OAuthAccount)) is None


def test_disabled_account_cannot_log_in(client, db):
    user = create_user(db, email="rahul@example.com", full_name="Rahul Patil", password="blue river 2030")
    user.is_active = False
    db.commit()
    assert google_login(client, OTHER).status_code == 403
    assert db.scalar(select(OAuthAccount)) is None


# ---------- bad requests ----------

def test_fake_token_is_400(client):
    response = google_login(client, "made-up-token-" + "x" * 20)
    assert response.status_code == 400
    assert response.json()["message"] == "Invalid Google token"


def test_extra_fields_are_422(client):
    assert client.post("/auth/google", json={"id_token": GOOD, "role": "admin"}).status_code == 422


def test_not_configured_is_503(client):
    def off(token):
        raise GoogleNotConfigured()
    app.dependency_overrides[get_google_verifier] = lambda: off
    assert google_login(client).status_code == 503


# ---------- a Google-only account and passwords ----------

def test_google_only_user_cannot_log_in_with_a_password(client):
    google_login(client)
    login = client.post("/auth/login", data={"username": "anita@gmail.com", "password": "anything 2030"})
    assert login.status_code == 401


def test_google_only_user_cannot_change_password(client):
    token = google_login(client).json()["access_token"]
    response = client.post("/auth/change-password", headers={"Authorization": f"Bearer {token}"},
                           json={"current_password": "anything 2030", "new_password": "green field 2031"})
    assert response.status_code == 400
    assert "Use forgot password" in response.json()["message"]


# ---------- the real verifier (Google's library is faked here) ----------

def test_real_verifier_checks_our_client_id(monkeypatch):
    seen = {}

    def fake_verify(token, request, audience):
        seen["audience"] = audience
        return {"sub": "google-111", "email": "anita@gmail.com", "email_verified": True, "name": "Anita"}

    monkeypatch.setattr(settings, "google_client_id", "my-app.apps.googleusercontent.com")
    monkeypatch.setattr(google.id_token, "verify_oauth2_token", fake_verify)
    identity = google.verify_google_id_token(GOOD)
    assert seen["audience"] == "my-app.apps.googleusercontent.com"     # made for OUR app
    assert identity == GoogleIdentity("google-111", "anita@gmail.com", True, "Anita")


def test_real_verifier_turns_errors_into_google_token_error(monkeypatch):
    def broken(token, request, audience):
        raise ValueError("Token expired")

    monkeypatch.setattr(settings, "google_client_id", "my-app.apps.googleusercontent.com")
    monkeypatch.setattr(google.id_token, "verify_oauth2_token", broken)
    with pytest.raises(GoogleTokenError):
        google.verify_google_id_token(GOOD)


def test_google_down_is_503(client):
    def down(token):
        raise GoogleUnavailable("no internet")
    app.dependency_overrides[get_google_verifier] = lambda: down
    response = google_login(client)
    assert response.status_code == 503
    assert response.json()["message"] == "Google cannot be reached, please try again"


def test_real_verifier_without_client_id(monkeypatch):
    monkeypatch.setattr(settings, "google_client_id", "")
    with pytest.raises(GoogleNotConfigured):
        google.verify_google_id_token(GOOD)


def test_test_page_only_when_configured(client, monkeypatch):
    monkeypatch.setattr(settings, "google_client_id", "")
    assert client.get("/auth/google/test-page").status_code == 404
    monkeypatch.setattr(settings, "google_client_id", "my-app.apps.googleusercontent.com")
    page = client.get("/auth/google/test-page")
    assert page.status_code == 200 and "my-app.apps.googleusercontent.com" in page.text

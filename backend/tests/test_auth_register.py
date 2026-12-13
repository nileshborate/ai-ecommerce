"""Customer registration: POST /api/v1/auth/register (Episode 028)."""
import pytest

from backend.app.core.passwords import password_problems
from backend.app.core.security import verify_password
from backend.app.models import User

URL = "/auth/register"


def payload(**changes):
    data = {"email": "priya@example.com", "full_name": "Priya Sharma", "mobile": "9876543210", "password": "mango river 2026"}
    data.update(changes)
    return data


def password_errors(response):
    return [d for d in response.json()["details"] if d["field"] == "body.password"]


# ---------- success ----------

def test_register_returns_201_without_password(client, db):
    response = client.post(URL, json=payload(email="  Priya@Example.COM"))
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "priya@example.com"
    assert body["full_name"] == "Priya Sharma" and body["mobile"] == "9876543210"
    assert body["is_active"] is True
    assert "password" not in body and "password_hash" not in body

    user = db.get(User, body["id"])
    assert user.password_hash.startswith("$argon2id$")
    assert verify_password("mango river 2026", user.password_hash)


def test_mobile_is_optional(client):
    response = client.post(URL, json=payload(mobile=None))
    assert response.status_code == 201 and response.json()["mobile"] is None
    assert client.post(URL, json={k: v for k, v in payload(email="b@example.com").items() if k != "mobile"}).status_code == 201


def test_full_name_is_trimmed(client):
    assert client.post(URL, json=payload(full_name="   Priya Sharma  ")).json()["full_name"] == "Priya Sharma"


# ---------- 409 conflicts ----------

def test_duplicate_email_is_409(client):
    assert client.post(URL, json=payload()).status_code == 201
    response = client.post(URL, json=payload(email="PRIYA@example.com", mobile="9123456789"))
    assert response.status_code == 409
    assert response.json()["code"] == "conflict"
    assert response.json()["message"] == "Email already registered"


def test_duplicate_mobile_is_409(client):
    client.post(URL, json=payload())
    response = client.post(URL, json=payload(email="other@example.com"))
    assert response.status_code == 409
    assert response.json()["message"] == "Mobile number already registered"


# ---------- 422 validation ----------

@pytest.mark.parametrize("email", ["priya", "priya@", "@example.com", "priya@example", "priya example@x.com"])
def test_invalid_email_is_422(client, email):
    response = client.post(URL, json=payload(email=email))
    assert response.status_code == 422
    assert response.json()["details"][0]["field"] == "body.email"


@pytest.mark.parametrize("mobile", ["12345", "5876543210", "98765432101", "98765abcde", "+919876543210"])
def test_invalid_mobile_is_422(client, mobile):
    response = client.post(URL, json=payload(mobile=mobile))
    assert response.status_code == 422
    assert response.json()["details"][0]["field"] == "body.mobile"


@pytest.mark.parametrize("name", ["", " ", "P", "x" * 121])
def test_invalid_full_name_is_422(client, name):
    assert client.post(URL, json=payload(full_name=name)).status_code == 422


@pytest.mark.parametrize("password, rule", [
    ("abc12", "at least 8 characters"),
    ("onlyletters", "at least one digit"),
    ("1234567890", "at least one letter"),
    ("password123", "not a common password"),
    ("nilesh.b2026", "must not contain your email"),   # email nilesh.b@example.com
    ("2026-anjali-xyz", "must not contain your name"),  # name Anjali Patil
])
def test_weak_password_is_422(client, password, rule):
    response = client.post(URL, json=payload(email="nilesh.b@example.com", full_name="Anjali Patil", password=password))
    assert response.status_code == 422
    errors = password_errors(response)
    assert errors and rule in errors[0]["message"]


def test_too_long_password_is_422(client):
    response = client.post(URL, json=payload(password="a1" * 65))   # 130 characters
    assert response.status_code == 422
    assert password_errors(response)


def test_all_password_problems_at_once():
    assert password_problems("abc") == ["at least 8 characters", "at least one digit"]


@pytest.mark.parametrize("field, value", [("is_active", False), ("role", "admin"), ("id", 99), ("password_hash", "x")])
def test_extra_fields_are_rejected(client, db, field, value):
    response = client.post(URL, json=payload(**{field: value}))
    assert response.status_code == 422
    assert response.json()["details"][0]["field"] == f"body.{field}"
    assert db.query(User).count() == 0


def test_missing_fields_are_422(client):
    response = client.post(URL, json={})
    assert response.status_code == 422
    fields = {d["field"] for d in response.json()["details"]}
    assert fields == {"body.email", "body.full_name", "body.password"}


def test_password_never_in_logs(client, caplog):
    caplog.set_level("DEBUG", logger="shopsphere")
    client.post(URL, json=payload())
    client.post(URL, json=payload())            # 409
    client.post(URL, json=payload(password="weak"))   # 422
    assert "mango river 2026" not in caplog.text

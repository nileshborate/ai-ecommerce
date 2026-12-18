"""Security hardening (Episode 037): input limits, rate limiting, audit log."""
from decimal import Decimal

import pyotp
import pytest
from sqlalchemy import select

from backend.app.core import rate_limit
from backend.app.core.config import settings
from backend.app.core.rate_limit import RateLimiter
from backend.app.core.security import create_access_token
from backend.app.models import AuditLog, Category, Product, Role
from backend.app.services import audit_service, user_service
from backend.app.services.user_service import create_user

PASSWORD = "blue river 2030"
ADMIN_PASSWORD = "admin pass 2026"


@pytest.fixture
def customer(db):
    return create_user(db, email="rahul@example.com", full_name="Rahul", password=PASSWORD)


@pytest.fixture
def product(db):
    category = Category(name="Electronics", slug="electronics")
    db.add(category)
    db.commit()
    item = Product(sku="MOUSE-001", name="Wireless Mouse", price=Decimal("999.00"), mrp=Decimal("999.00"),
                   stock=25, category_id=category.id)
    db.add(item)
    db.commit()
    return item


def login(client, email="rahul@example.com", password=PASSWORD):
    return client.post("/auth/login", data={"username": email, "password": password})


def logs(db, action=None):
    query = select(AuditLog).order_by(AuditLog.id)
    if action:
        query = query.where(AuditLog.action == action)
    return list(db.scalars(query))


# ---------------- input limits ----------------

def test_big_body_is_refused_with_413(admin_client, product):
    big = {"description": "x" * (settings.max_request_body_bytes + 10)}
    response = admin_client.patch(f"/products/{product.id}", json=big)
    assert response.status_code == 413
    body = response.json()
    assert body["code"] == "payload_too_large"
    assert body["request_id"] == response.headers["X-Request-ID"]


def test_body_without_content_length_is_counted_too(admin_client, product):
    def chunks():                       # a generator: sent in pieces, no Content-Length
        yield b'{"description": "'
        for _ in range(20):
            yield b"x" * 100_000
        yield b'"}'
    response = admin_client.patch(f"/products/{product.id}", content=chunks(),
                                  headers={"Content-Type": "application/json"})
    assert response.status_code == 413


def test_description_has_a_maximum(admin_client, product):
    too_long = admin_client.patch(f"/products/{product.id}", json={"description": "x" * 5001})
    assert too_long.status_code == 422
    assert admin_client.patch(f"/products/{product.id}", json={"description": "x" * 5000}).status_code == 200


def test_huge_password_is_never_hashed(client, customer, monkeypatch):
    def must_not_run(*args):
        raise AssertionError("a 10,000 character password must not be hashed")
    monkeypatch.setattr(user_service, "authenticate", must_not_run)
    assert login(client, password="x" * 10_000).status_code == 401


# ---------------- rate limiting ----------------

def test_rate_limiter_forgets_old_failures():
    now = [1000.0]
    limiter = RateLimiter(max_failures=3, window_seconds=60, clock=lambda: now[0])
    for _ in range(3):
        limiter.fail("k")
    assert limiter.retry_after("k") == 60
    now[0] += 45
    assert limiter.retry_after("k") == 15
    now[0] += 15
    assert limiter.retry_after("k") == 0          # the oldest failure left the window


def test_five_wrong_passwords_block_the_email(client, customer):
    for _ in range(settings.login_max_failures):
        assert login(client, password="wrong pass 1").status_code == 401
    blocked = login(client)                       # even the RIGHT password waits now
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "too_many_requests"
    assert 0 < int(blocked.headers["Retry-After"]) <= settings.login_window_minutes * 60


def test_block_ends_after_the_window(client, customer, monkeypatch):
    now = [5000.0]
    monkeypatch.setattr(rate_limit.login_email_limiter, "clock", lambda: now[0])
    monkeypatch.setattr(rate_limit.login_ip_limiter, "clock", lambda: now[0])
    for _ in range(settings.login_max_failures):
        login(client, password="wrong pass 1")
    assert login(client).status_code == 429
    now[0] += settings.login_window_minutes * 60 + 1
    assert login(client).status_code == 200


def test_success_clears_the_count(client, customer):
    for _ in range(settings.login_max_failures - 1):
        login(client, password="wrong pass 1")
    assert login(client).status_code == 200
    for _ in range(settings.login_max_failures - 1):
        assert login(client, password="wrong pass 1").status_code == 401   # counting starts again


def test_one_ip_trying_many_emails_is_blocked(client):
    for n in range(settings.login_ip_max_failures):
        login(client, email=f"user{n}@example.com", password="wrong pass 1")
    assert login(client, email="someone.new@example.com", password="wrong pass 1").status_code == 429


def test_wrong_two_factor_codes_are_limited(client, db):
    admin = create_user(db, email="boss@example.com", full_name="Boss", password=ADMIN_PASSWORD, role=Role.ADMIN)
    headers = {"Authorization": f"Bearer {create_access_token(admin.id)}"}
    secret = client.post("/auth/2fa/setup", headers=headers).json()["secret"]
    client.post("/auth/2fa/enable", headers=headers, json={"code": pyotp.TOTP(secret).now()})
    challenge = login(client, "boss@example.com", ADMIN_PASSWORD).json()["challenge_token"]
    for _ in range(settings.two_factor_max_failures):
        response = client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": "wrong-code1"})
        assert response.status_code == 400
    response = client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": "123456"})
    assert response.status_code == 429


# ---------------- audit log ----------------

def test_price_change_is_logged_with_old_and_new(admin_client, db, product):
    response = admin_client.patch(f"/products/{product.id}", json={"price": "899.00", "stock": 25})
    assert response.status_code == 200
    [row] = logs(db, "product.updated")
    assert row.entity_type == "product" and row.entity_id == str(product.id)
    assert row.changes == {"price": {"old": "999.00", "new": "899.00"}}   # stock did not change
    assert row.actor_id is not None                                      # WHO
    assert row.created_at is not None                                    # WHEN
    assert row.ip_address == "testclient"
    assert row.request_id == response.headers["X-Request-ID"]            # find the log lines too


def test_create_and_delete_are_logged(admin_client, db, product):
    created = admin_client.post("/products", json={"sku": "KB-001", "name": "Keyboard", "price": "1999.00",
                                                   "category_id": product.category_id})
    assert created.status_code == 201
    assert admin_client.delete(f"/products/{product.id}").status_code == 204
    assert [r.action for r in logs(db)] == ["product.created", "product.deleted"]
    deleted = logs(db, "product.deleted")[0]
    assert deleted.changes["sku"] == "MOUSE-001"           # the row is gone, the log remembers it


def test_no_change_and_failed_change_write_nothing(admin_client, db, product):
    assert admin_client.patch(f"/products/{product.id}", json={"price": "999"}).status_code == 200
    assert admin_client.patch(f"/products/{product.id}", json={"mrp": "10"}).status_code == 422
    assert logs(db) == []


def test_failed_and_blocked_logins_are_logged_without_password(client, db, customer):
    for _ in range(settings.login_max_failures):
        login(client, password="my secret guess 9")
    login(client)
    rows = logs(db)
    assert [r.action for r in rows] == ["login.failed"] * settings.login_max_failures + ["login.blocked"]
    assert rows[0].changes == {"email": "rahul@example.com"}
    assert rows[0].entity_id == str(customer.id)
    assert all("my secret guess" not in str(r.changes) for r in rows)


def test_two_factor_login_logs_the_method_not_the_code(client, db):
    admin = create_user(db, email="boss@example.com", full_name="Boss", password=ADMIN_PASSWORD, role=Role.ADMIN)
    headers = {"Authorization": f"Bearer {create_access_token(admin.id)}"}
    secret = client.post("/auth/2fa/setup", headers=headers).json()["secret"]
    codes = client.post("/auth/2fa/enable", headers=headers,
                        json={"code": pyotp.TOTP(secret).now()}).json()["backup_codes"]
    challenge = login(client, "boss@example.com", ADMIN_PASSWORD).json()["challenge_token"]
    assert client.post("/auth/2fa/verify", json={"challenge_token": challenge, "code": codes[0]}).status_code == 200
    actions = [r.action for r in logs(db)]
    assert actions == ["2fa.enabled", "login.succeeded"]
    assert logs(db, "login.succeeded")[0].changes == {"method": "backup_code"}
    assert all(codes[0] not in str(r.changes) and secret not in str(r.changes) for r in logs(db))


def test_sensitive_fields_are_hidden(db):
    audit_service.record(db, "test.event", entity_type="user", changes={
        "new_password": "blue river 2030", "refresh_token": "abc", "totp_secret": "XYZ", "backup_code": "1-2",
        "full_name": {"old": "Rahul", "new": "Rahul S"}})
    db.commit()
    row = logs(db)[0]
    assert row.changes == {"new_password": "[hidden]", "refresh_token": "[hidden]", "totp_secret": "[hidden]",
                           "backup_code": "[hidden]", "full_name": {"old": "Rahul", "new": "Rahul S"}}


def test_admins_can_read_the_audit_log(admin_client, product):
    admin_client.patch(f"/products/{product.id}", json={"price": "899.00"})
    admin_client.patch(f"/products/{product.id}", json={"stock": 3})
    response = admin_client.get(f"/audit-logs?entity_type=product&entity_id={product.id}")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["items"][0]["changes"] == {"stock": {"old": 25, "new": 3}}   # newest first


def test_audit_log_is_admin_only(client, customer):
    assert client.get("/audit-logs").status_code == 401
    token = create_access_token(customer.id)
    assert client.get("/audit-logs", headers={"Authorization": f"Bearer {token}"}).status_code == 403

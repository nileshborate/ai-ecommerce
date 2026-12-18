"""Admin roles: who may change the catalog (Episode 032)."""
from datetime import datetime, timezone
import pytest

from backend.app.core.security import create_access_token
from backend.app.models import Category, Product, Role
from backend.app.services.user_service import create_user, set_role

PRODUCT = {"sku": "PEN-001", "name": "Gel Pen", "price": "20.00", "category_id": 1}


@pytest.fixture
def category(db):
    category = Category(name="Stationery", slug="stationery")
    db.add(category)
    db.commit()
    return category


@pytest.fixture
def customer(db):
    return create_user(db, email="priya@example.com", full_name="Priya Sharma", password="mango river 2026")


def bearer(user):
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


# ---------- the role column ----------

def test_new_users_are_customers(customer):
    assert customer.role == Role.CUSTOMER == "customer"


def test_unknown_role_is_rejected(customer):
    with pytest.raises(ValueError):
        customer.role = "superuser"


def test_register_cannot_choose_a_role(client):
    response = client.post("/auth/register", json={
        "email": "hacker@example.com", "full_name": "Hacker", "password": "mango river 2026", "role": "admin"})
    assert response.status_code == 422          # extra="forbid" protects us


def test_me_shows_the_role(client, customer):
    assert client.get("/auth/me", headers=bearer(customer)).json()["role"] == "customer"


def test_customer_cannot_make_himself_admin(client, customer):
    response = client.patch("/auth/me", headers=bearer(customer), json={"role": "admin"})
    assert response.status_code == 422


# ---------- 401 / 403 / 201 ----------

def test_no_token_is_401(client, category):
    response = client.post("/products", json=PRODUCT)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_customer_is_403(client, category, customer):
    response = client.post("/products", json=PRODUCT, headers=bearer(customer))
    assert response.status_code == 403
    assert response.json()["message"] == "Admin access required"


def test_admin_can_create(admin_client, category):
    assert admin_client.post("/products", json=PRODUCT).status_code == 201


def test_reading_the_catalog_stays_public(client, category):
    assert client.get("/products").status_code == 200
    assert client.get("/categories").status_code == 200
    assert client.get("/categories/tree").status_code == 200


@pytest.mark.parametrize("method, path", [
    ("post", "/products"),
    ("put", "/products/1"),
    ("patch", "/products/1"),
    ("delete", "/products/1"),
    ("post", "/categories"),
    ("patch", "/categories/1/parent"),
    ("post", "/products/1/images"),
    ("put", "/products/1/images/1/main"),
    ("delete", "/products/1/images/1"),
])
def test_every_catalog_write_is_admin_only(client, customer, method, path):
    # No token -> 401, customer token -> 403. Checked BEFORE the body is even read.
    assert client.request(method, path, json={}).status_code == 401
    assert client.request(method, path, json={}, headers=bearer(customer)).status_code == 403


def test_customer_cannot_delete_a_product(client, db, category, customer):
    db.add(Product(sku="PEN-001", name="Gel Pen", price=20, mrp=20, category_id=category.id))
    db.commit()
    assert client.delete("/products/1", headers=bearer(customer)).status_code == 403
    assert client.get("/products/1").status_code == 200          # still there


# ---------- promote and demote ----------

def test_promoted_user_gets_access_with_the_same_token(client, db, category, customer):
    headers = bearer(customer)
    assert client.post("/products", json=PRODUCT, headers=headers).status_code == 403
    set_role(db, "priya@example.com", Role.ADMIN)
    assert client.post("/products", json=PRODUCT, headers=headers).status_code == 201


def test_demoted_admin_is_stopped_at_once(client, db, category, customer):
    set_role(db, "priya@example.com", Role.ADMIN)
    headers = bearer(customer)                  # token made while she is admin
    set_role(db, "priya@example.com", Role.CUSTOMER)
    # The role is read from the database, not from the token: 403 right away.
    assert client.post("/products", json=PRODUCT, headers=headers).status_code == 403


def test_set_role_unknown_email_is_404(db):
    with pytest.raises(Exception) as exc:
        set_role(db, "nobody@example.com", Role.ADMIN)
    assert exc.value.status_code == 404


def test_denied_access_is_logged(client, category, customer, caplog):
    caplog.set_level("WARNING", logger="shopsphere")
    client.post("/products", json=PRODUCT, headers=bearer(customer))
    assert f"Admin access denied: user_id={customer.id}" in caplog.text

def test_promoted_user_gets_access_with_the_same_token(client, db, category, customer):
    headers = bearer(customer)
    assert client.post("/products", json=PRODUCT, headers=headers).status_code == 403
    set_role(db, "priya@example.com", Role.ADMIN)
    # Episode 036: a new admin must turn on two-factor login first ...
    assert client.post("/products", json=PRODUCT, headers=headers).status_code == 403
    customer.totp_enabled_at = datetime.now(timezone.utc)
    db.commit()
    # ... then the same token works: the role is read from the database.
    assert client.post("/products", json=PRODUCT, headers=headers).status_code == 201

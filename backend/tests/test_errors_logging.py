"""Error format, request id, logging, CORS and API versioning (Episode 026)."""
import json
import logging
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from backend.app.core.logging import JsonFormatter
from backend.app.main import app
from backend.app.models import Category, Product
from backend.app.repositories import product_repository


# Episode 032: catalog writes need an admin, so in this file every request is
# sent as an admin. (A fixture can override another one with the same name.)
@pytest.fixture()
def client(client, admin_headers):
    client.headers.update(admin_headers)
    return client


@pytest.fixture
def product(db):
    p = Product(sku="MOUSE-001", name="Wireless Mouse", price=Decimal("799"), mrp=Decimal("999"),
                category=Category(name="Electronics", slug="electronics"))
    db.add(p)
    db.commit()
    return p


# ---------- one error format ----------

def test_not_found_has_standard_shape(client):
    response = client.get("/products/999")
    body = response.json()
    assert response.status_code == 404
    assert body == {"code": "not_found", "message": "Product not found", "details": [],
                    "request_id": response.headers["X-Request-ID"]}


def test_unknown_url_uses_the_same_shape(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"


def test_wrong_method_is_405(client):
    response = client.put("/products")
    assert response.status_code == 405
    assert response.json()["code"] == "method_not_allowed"


def test_validation_error_lists_every_field(client, product):
    response = client.post("/products", json={"sku": "x", "name": "", "price": -5, "category_id": 1})
    body = response.json()
    assert response.status_code == 422
    assert body["code"] == "validation_error"
    fields = {d["field"] for d in body["details"]}
    assert {"body.sku", "body.name", "body.price"} <= fields      # all problems at once
    assert all({"field", "message", "type"} == set(d) for d in body["details"])


def test_conflict_has_code(client, product):
    payload = {"sku": "MOUSE-001", "name": "Copy", "price": "10", "category_id": product.category_id}
    response = client.post("/products", json=payload)
    assert response.status_code == 409
    assert response.json()["code"] == "conflict"


def test_unexpected_error_is_500_without_internal_details(db, monkeypatch, caplog):
    def broken(*args, **kwargs):
        raise RuntimeError("secret connection string leaked here")

    monkeypatch.setattr(product_repository, "list_products", broken)
    from backend.app.db.session import get_db
    app.dependency_overrides[get_db] = lambda: db
    try:
        # raise_server_exceptions=False: behave like a real server, return the 500 response
        client = TestClient(app, raise_server_exceptions=False, base_url="http://testserver/api/v1")
        with caplog.at_level(logging.ERROR, logger="shopsphere"):
            response = client.get("/products")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 500
    assert response.json()["code"] == "internal_error"
    assert "secret" not in response.text                      # nothing internal for the client
    assert "secret connection string" in caplog.text          # full details for us, in the log


# ---------- request id ----------

def test_request_id_is_generated(client):
    response = client.get("/categories")
    request_id = response.headers["X-Request-ID"]
    assert len(request_id) == 12 and request_id.isalnum()


def test_request_id_from_client_is_reused(client):
    response = client.get("/categories", headers={"X-Request-ID": "react-abc-123"})
    assert response.headers["X-Request-ID"] == "react-abc-123"


def test_unsafe_request_id_is_replaced(client):
    response = client.get("/categories", headers={"X-Request-ID": "bad id <script>"})
    assert response.headers["X-Request-ID"] != "bad id <script>"


# ---------- logging ----------

def test_access_log_line(client, caplog):
    with caplog.at_level(logging.INFO, logger="shopsphere"):
        response = client.get("/categories")
    line = next(r for r in caplog.records if r.name == "shopsphere.access")
    assert line.getMessage().startswith("GET /api/v1/categories 200 ")
    assert line.request_id == response.headers["X-Request-ID"]


def test_service_logs_product_created(client, product, caplog):
    payload = {"sku": "KB-001", "name": "Keyboard", "price": "1499", "category_id": product.category_id}
    with caplog.at_level(logging.INFO, logger="shopsphere"):
        client.post("/products", json=payload)
    assert any("Product created" in r.getMessage() and "KB-001" in r.getMessage() for r in caplog.records)


def test_json_log_format():
    record = logging.LogRecord("shopsphere.access", logging.INFO, __file__, 1, "GET %s", ("/x",), None)
    record.request_id = "abc123"
    record.status = 200
    data = json.loads(JsonFormatter().format(record))
    assert data["message"] == "GET /x"
    assert data["request_id"] == "abc123" and data["status"] == 200 and data["level"] == "INFO"


# ---------- CORS ----------

def test_cors_allows_react_dev_server(client):
    response = client.options("/products", headers={
        "Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"})
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_blocks_unknown_website(client):
    response = client.options("/products", headers={
        "Origin": "https://evil.example.com", "Access-Control-Request-Method": "GET"})
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_cors_exposes_request_id(client):
    response = client.get("/categories", headers={"Origin": "http://localhost:5173"})
    assert "X-Request-ID" in response.headers["access-control-expose-headers"]


# ---------- versioning ----------

def test_old_unversioned_url_is_gone(client):
    response = TestClient(app).get("/products")          # no /api/v1 prefix
    assert response.status_code == 404


def test_health_stays_at_root():
    assert TestClient(app).get("/health").status_code == 200

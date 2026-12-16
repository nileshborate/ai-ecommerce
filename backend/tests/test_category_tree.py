"""Category tree: self-referencing parent_id (Episode 025)."""
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from backend.app.models import Category, Product


# Episode 032: catalog writes need an admin, so in this file every request is
# sent as an admin. (A fixture can override another one with the same name.)
@pytest.fixture()
def client(client, admin_headers):
    client.headers.update(admin_headers)
    return client


@pytest.fixture
def tree(db):
    """Electronics > Audio, Electronics > Computer Accessories, Books."""
    electronics = Category(name="Electronics", slug="electronics")
    books = Category(name="Books", slug="books")
    audio = Category(name="Audio", slug="audio", parent=electronics)
    acc = Category(name="Computer Accessories", slug="computer-accessories", parent=electronics)
    db.add_all([electronics, books, audio, acc])
    db.commit()
    return {c.slug: c.id for c in (electronics, books, audio, acc)}


def test_tree_nests_children(client, tree):
    body = client.get("/categories/tree").json()
    assert [c["name"] for c in body] == ["Books", "Electronics"]          # only top level
    electronics = body[1]
    assert [c["name"] for c in electronics["children"]] == ["Audio", "Computer Accessories"]
    assert electronics["children"][0]["children"] == []


def test_flat_list_shows_parent_id(client, tree):
    audio = next(c for c in client.get("/categories").json() if c["slug"] == "audio")
    assert audio["parent_id"] == tree["electronics"]


def test_create_subcategory(client, tree):
    response = client.post("/categories", json={"name": "Headphones", "slug": "headphones", "parent_id": tree["audio"]})
    assert response.status_code == 201
    assert response.json()["parent_id"] == tree["audio"]
    audio = client.get("/categories/tree").json()[1]["children"][0]
    assert [c["slug"] for c in audio["children"]] == ["headphones"]       # 3 levels deep


@pytest.mark.parametrize("payload, code", [
    ({"name": "Toys", "slug": "toys", "parent_id": 999}, 422),           # parent does not exist
    ({"name": "Books 2", "slug": "books"}, 409),                         # slug already used
    ({"name": "Toys", "slug": "Toys & Games"}, 422),                     # not a valid slug
])
def test_create_category_errors(client, tree, payload, code):
    assert client.post("/categories", json=payload).status_code == code


def test_move_category(client, tree):
    response = client.patch(f"/categories/{tree['audio']}/parent", json={"parent_id": tree["books"]})
    assert response.status_code == 200
    assert response.json()["parent_id"] == tree["books"]
    top = client.patch(f"/categories/{tree['audio']}/parent", json={"parent_id": None})
    assert top.json()["parent_id"] is None                               # now a top-level category


def test_category_cannot_be_its_own_parent(client, tree):
    response = client.patch(f"/categories/{tree['electronics']}/parent", json={"parent_id": tree["electronics"]})
    assert response.status_code == 422


def test_category_cannot_move_under_its_own_child(client, tree):
    # Electronics under Audio would make a loop: Electronics > Audio > Electronics > ...
    response = client.patch(f"/categories/{tree['electronics']}/parent", json={"parent_id": tree["audio"]})
    assert response.status_code == 422
    assert "itself or its own child" in response.json()["message"]


def test_database_blocks_own_parent(db, tree):
    # Even without the API, the CHECK constraint protects the data.
    db.get(Category, tree["books"]).parent_id = tree["books"]
    with pytest.raises(IntegrityError):
        db.commit()


def test_product_filter_includes_subcategories(client, db, tree):
    db.add_all([
        Product(sku="EAR-001", name="Earbuds", price=Decimal("999"), mrp=Decimal("999"), category_id=tree["audio"]),
        Product(sku="MOUSE-001", name="Mouse", price=Decimal("799"), mrp=Decimal("799"), category_id=tree["computer-accessories"]),
        Product(sku="BOOK-001", name="Clean Code", price=Decimal("499"), mrp=Decimal("499"), category_id=tree["books"]),
    ])
    db.commit()
    assert client.get("/products?category=electronics").json()["total"] == 2   # Audio + Accessories
    assert client.get("/products?category=audio").json()["total"] == 1
    assert client.get("/products?category=books").json()["total"] == 1

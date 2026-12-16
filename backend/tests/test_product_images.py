"""Product images: many per product, exactly one main image (Episode 025)."""
from decimal import Decimal

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from backend.app.models import Category, Product, ProductImage


# Episode 032: catalog writes need an admin, so in this file every request is
# sent as an admin. (A fixture can override another one with the same name.)
@pytest.fixture()
def client(client, admin_headers):
    client.headers.update(admin_headers)
    return client

URL = "https://cdn.example.com/mouse"


@pytest.fixture
def product_id(db):
    cat = Category(name="Electronics", slug="electronics")
    product = Product(sku="MOUSE-001", name="Wireless Mouse", price=Decimal("799"), mrp=Decimal("999"), category=cat)
    db.add(product)
    db.commit()
    return product.id


def add(client, product_id, n, **extra):
    response = client.post(f"/products/{product_id}/images", json={"url": f"{URL}-{n}.jpg", **extra})
    assert response.status_code == 201
    return response.json()


def test_first_image_becomes_main(client, product_id):
    first = add(client, product_id, 1)
    second = add(client, product_id, 2)
    assert (first["is_main"], first["position"]) == (True, 0)
    assert (second["is_main"], second["position"]) == (False, 1)


def test_product_shows_images_and_main_image_url(client, product_id):
    add(client, product_id, 1)
    add(client, product_id, 2)
    body = client.get(f"/products/{product_id}").json()
    assert [img["position"] for img in body["images"]] == [0, 1]
    assert body["main_image_url"] == f"{URL}-1.jpg"
    listed = client.get("/products").json()["items"][0]
    assert listed["main_image_url"] == f"{URL}-1.jpg"            # store list shows it too


def test_new_main_image_replaces_old_one(client, product_id):
    add(client, product_id, 1)
    add(client, product_id, 2, is_main=True)
    images = client.get(f"/products/{product_id}/images").json()
    assert [img["is_main"] for img in images] == [False, True]   # still exactly one main


def test_set_main_image(client, product_id):
    add(client, product_id, 1)
    second = add(client, product_id, 2)
    response = client.put(f"/products/{product_id}/images/{second['id']}/main")
    assert response.status_code == 200 and response.json()["is_main"] is True
    assert client.get(f"/products/{product_id}").json()["main_image_url"] == f"{URL}-2.jpg"


def test_delete_main_image_promotes_next(client, product_id):
    first = add(client, product_id, 1)
    add(client, product_id, 2)
    assert client.delete(f"/products/{product_id}/images/{first['id']}").status_code == 204
    images = client.get(f"/products/{product_id}/images").json()
    assert len(images) == 1 and images[0]["is_main"] is True


def test_image_of_another_product_is_404(client, db, product_id):
    image = add(client, product_id, 1)
    other = Product(sku="KB-001", name="Keyboard", price=Decimal("1499"), mrp=Decimal("1499"),
                    category_id=db.get(Product, product_id).category_id)
    db.add(other)
    db.commit()
    assert client.delete(f"/products/{other.id}/images/{image['id']}").status_code == 404
    assert client.get("/products/999/images").status_code == 404


@pytest.mark.parametrize("url", ["not-a-url", "ftp://cdn.example.com/a.jpg", ""])
def test_invalid_url_is_422(client, product_id, url):
    assert client.post(f"/products/{product_id}/images", json={"url": url}).status_code == 422


def test_database_allows_only_one_main_image(db, product_id):
    db.add_all([ProductImage(product_id=product_id, url=f"{URL}-1.jpg", is_main=True),
                ProductImage(product_id=product_id, url=f"{URL}-2.jpg", position=1, is_main=True)])
    with pytest.raises(IntegrityError):    # partial unique index: one main per product
        db.commit()


def test_deleting_product_deletes_its_images(client, db, product_id):
    add(client, product_id, 1)
    add(client, product_id, 2)
    assert client.delete(f"/products/{product_id}").status_code == 204
    assert db.scalar(select(func.count()).select_from(ProductImage)) == 0

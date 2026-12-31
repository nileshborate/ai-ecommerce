"""Episode 049: ratings & reviews, the star breakdown and helpful votes."""
from decimal import Decimal

import pytest

from backend.app.core.security import create_access_token
from backend.app.models import Category, Product
from backend.app.services.user_service import create_user


def login(db, email, name="Asha Kulkarni"):
    user = create_user(db, email=email, full_name=name, password="secret pass 2026")
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture()
def product(db):
    category = Category(name="Audio", slug="audio")
    db.add(category)
    db.flush()
    item = Product(sku="EAR-1", name="Airdopes 141", brand="boAt", price=Decimal("999"), mrp=Decimal("1999"),
                   stock=5, rating=Decimal("4.9"), rating_count=900, category_id=category.id)   # old fake numbers
    db.add(item)
    db.commit()
    return item


@pytest.fixture()
def asha(db):
    return login(db, "asha@example.com", "Asha Kulkarni")


@pytest.fixture()
def ravi(db):
    return login(db, "ravi@example.com", "Ravi Shankar Patil")


GOOD = {"rating": 5, "title": "Great sound", "body": "Clear sound and the battery lasts all day."}


def write(client, product_id, headers, **changes):
    return client.post(f"/products/{product_id}/reviews", json={**GOOD, **changes}, headers=headers)


# ---------- writing ----------
def test_write_a_review(client, db, product, asha):
    r = write(client, product.id, asha)
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["author"] == "Asha K."                    # first name + initial, never the email
    assert body["is_verified_purchase"] is False          # real orders come in EP059
    assert body["helpful_count"] == 0
    db.refresh(product)
    assert (product.rating, product.rating_count) == (Decimal("5.0"), 1)   # the copy follows the reviews


def test_login_needed(client, product):
    assert client.post(f"/products/{product.id}/reviews", json=GOOD).status_code == 401


def test_one_review_per_customer(client, product, asha):
    assert write(client, product.id, asha).status_code == 201
    r = write(client, product.id, asha, rating=1)
    assert r.status_code == 409
    assert r.json()["code"] == "conflict" and "already reviewed" in r.json()["message"]


@pytest.mark.parametrize("changes", [
    {"rating": 0}, {"rating": 6}, {"rating": 4.5},
    {"title": "ok"}, {"title": "   "}, {"title": "x" * 101},
    {"body": "too short"}, {"body": "x" * 2001},
])
def test_review_validation(client, product, asha, changes):
    assert write(client, product.id, asha, **changes).status_code == 422


def test_spaces_are_trimmed(client, product, asha):
    body = write(client, product.id, asha, title="   Great sound   ").json()
    assert body["title"] == "Great sound"


def test_review_for_missing_product(client, asha):
    assert write(client, 999, asha).status_code == 404


# ---------- the product rating is recalculated ----------
def test_average_and_rounding(client, db, product, asha, ravi):
    write(client, product.id, asha, rating=5)
    write(client, product.id, ravi, rating=4)
    db.refresh(product)
    assert (product.rating, product.rating_count) == (Decimal("4.5"), 2)
    third = login(db, "meera@example.com", "Meera")
    write(client, product.id, third, rating=4)
    db.refresh(product)
    assert product.rating == Decimal("4.3")               # 13 / 3 = 4.333… → 4.3


def test_edit_and_delete_update_the_rating(client, db, product, asha, ravi):
    review = write(client, product.id, asha, rating=5).json()
    write(client, product.id, ravi, rating=3)
    r = client.patch(f"/reviews/{review['id']}", json={"rating": 1}, headers=asha)
    assert r.status_code == 200 and r.json()["rating"] == 1
    assert r.json()["title"] == GOOD["title"]             # fields not sent do not change
    db.refresh(product)
    assert product.rating == Decimal("2.0")
    assert client.delete(f"/reviews/{review['id']}", headers=asha).status_code == 204
    db.refresh(product)
    assert (product.rating, product.rating_count) == (Decimal("3.0"), 1)


def test_only_the_author_can_edit_or_delete(client, product, asha, ravi):
    review = write(client, product.id, asha).json()
    assert client.patch(f"/reviews/{review['id']}", json={"rating": 1}, headers=ravi).status_code == 403
    assert client.delete(f"/reviews/{review['id']}", headers=ravi).status_code == 403


def test_admin_can_delete_any_review(client, product, asha, admin_headers):
    review = write(client, product.id, asha).json()
    assert client.delete(f"/reviews/{review['id']}", headers=admin_headers).status_code == 204


def test_last_review_deleted_means_no_rating(client, db, product, asha):
    review = write(client, product.id, asha).json()
    client.delete(f"/reviews/{review['id']}", headers=asha)
    db.refresh(product)
    assert (product.rating, product.rating_count) == (Decimal("0.0"), 0)


# ---------- reading: list + summary ----------
def test_summary_has_five_bars(client, db, product, asha, ravi):
    write(client, product.id, asha, rating=5)
    write(client, product.id, ravi, rating=2)
    body = client.get(f"/products/{product.id}/reviews/summary").json()
    assert body["average"] == "3.5" and body["count"] == 2
    assert body["breakdown"] == [{"stars": 5, "count": 1}, {"stars": 4, "count": 0}, {"stars": 3, "count": 0},
                                 {"stars": 2, "count": 1}, {"stars": 1, "count": 0}]


def test_summary_without_reviews(client, product):
    body = client.get(f"/products/{product.id}/reviews/summary").json()
    assert body["average"] == "0.0" and body["count"] == 0
    assert [b["count"] for b in body["breakdown"]] == [0, 0, 0, 0, 0]


def test_list_sort_filter_and_pages(client, db, product):
    for k, stars in enumerate([5, 3, 4, 5, 1, 4]):
        write(client, product.id, login(db, f"user{k}@example.com", f"User {k}"), rating=stars)
    url = f"/products/{product.id}/reviews"
    newest = client.get(url).json()
    assert newest["total"] == 6 and newest["pages"] == 2 and len(newest["items"]) == 5
    assert newest["items"][0]["author"] == "User 5."       # the last one written is first
    assert [r["rating"] for r in client.get(f"{url}?sort=highest&size=6").json()["items"]] == [5, 5, 4, 4, 3, 1]
    assert [r["rating"] for r in client.get(f"{url}?sort=lowest&size=2").json()["items"]] == [1, 3]
    only4 = client.get(f"{url}?rating=4").json()
    assert only4["total"] == 2 and {r["rating"] for r in only4["items"]} == {4}
    assert client.get(f"{url}?rating=6").status_code == 422
    assert client.get(f"{url}?size=21").status_code == 422


# ---------- helpful votes ----------
def test_helpful_vote_counts_once(client, product, asha, ravi):
    review = write(client, product.id, asha).json()
    url = f"/reviews/{review['id']}/helpful"
    first = client.put(url, headers=ravi).json()
    again = client.put(url, headers=ravi).json()          # clicking 100 times = still one vote
    assert first == again == {"review_id": review["id"], "helpful_count": 1, "voted": True}
    assert client.delete(url, headers=ravi).json() == {"review_id": review["id"], "helpful_count": 0, "voted": False}
    assert client.delete(url, headers=ravi).json()["helpful_count"] == 0   # safe to repeat


def test_no_vote_for_your_own_review(client, product, asha):
    review = write(client, product.id, asha).json()
    assert client.put(f"/reviews/{review['id']}/helpful", headers=asha).status_code == 403


def test_vote_needs_login_and_a_real_review(client, product, asha):
    review = write(client, product.id, asha).json()
    assert client.put(f"/reviews/{review['id']}/helpful").status_code == 401
    assert client.put("/reviews/999/helpful", headers=asha).status_code == 404


def test_most_helpful_first(client, db, product, asha, ravi):
    a = write(client, product.id, asha).json()
    b = write(client, product.id, ravi).json()
    client.put(f"/reviews/{a['id']}/helpful", headers=login(db, "v1@example.com", "V One"))
    client.put(f"/reviews/{a['id']}/helpful", headers=login(db, "v2@example.com", "V Two"))
    client.put(f"/reviews/{b['id']}/helpful", headers=login(db, "v3@example.com", "V Three"))
    items = client.get(f"/products/{product.id}/reviews?sort=helpful").json()["items"]
    assert [(r["id"], r["helpful_count"]) for r in items] == [(a["id"], 2), (b["id"], 1)]

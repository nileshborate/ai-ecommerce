"""Episode 050: review photos — upload checks, moderation, gallery, cleanup."""
from decimal import Decimal
from io import BytesIO

import pytest
from PIL import Image

from backend.app.core.config import settings
from backend.app.core.security import create_access_token
from backend.app.core.storage import LocalStorage, get_storage
from backend.app.main import app
from backend.app.models import Category, Product
from backend.app.services import review_service
from backend.app.services.user_service import create_user


def login(db, email, name):
    user = create_user(db, email=email, full_name=name, password="secret pass 2026")
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


def image_bytes(fmt="JPEG", size=(64, 48), exif=None):
    out = BytesIO()
    kwargs = {"exif": exif} if exif else {}
    Image.new("RGB", size, (200, 30, 30)).save(out, format=fmt, **kwargs)
    return out.getvalue()


@pytest.fixture()
def storage(tmp_path, monkeypatch):
    """Every test gets its own empty folder instead of backend/media."""
    store = LocalStorage(str(tmp_path), "/media")
    app.dependency_overrides[get_storage] = lambda: store
    monkeypatch.setattr(review_service, "storage", store)
    return store


@pytest.fixture()
def review(client, db, storage):
    category = Category(name="Audio", slug="audio")
    db.add(category)
    db.flush()
    product = Product(sku="EAR-1", name="Airdopes 141", brand="boAt", price=Decimal("999"),
                      mrp=Decimal("1999"), stock=5, category_id=category.id)
    db.add(product)
    db.commit()
    asha = login(db, "asha@example.com", "Asha Kulkarni")
    body = {"rating": 5, "title": "Great sound", "body": "Clear sound and the battery lasts all day."}
    r = client.post(f"/products/{product.id}/reviews", json=body, headers=asha)
    return {"id": r.json()["id"], "product_id": product.id, "headers": asha}


def upload(client, review, data, name="photo.jpg", content_type="image/jpeg", headers=None):
    return client.post(f"/reviews/{review['id']}/photos", headers=headers or review["headers"],
                       files={"file": (name, data, content_type)})


# ---------- upload ----------
def test_upload_a_photo(client, review, storage):
    r = upload(client, review, image_bytes())
    assert r.status_code == 201, r.text
    photo = r.json()
    assert photo["status"] == "pending"                        # waits for an admin
    assert (photo["width"], photo["height"]) == (64, 48)
    assert photo["url"].startswith("/media/reviews/") and photo["url"].endswith(".jpg")
    assert "photo" not in photo["url"]                         # OUR random name, not the user's
    assert (storage.base_dir / photo["url"].removeprefix("/media/")).exists()


@pytest.mark.parametrize("fmt,ext", [("PNG", ".png"), ("WEBP", ".webp")])
def test_png_and_webp(client, review, fmt, ext):
    r = upload(client, review, image_bytes(fmt), name="x.bin", content_type="application/octet-stream")
    assert r.status_code == 201 and r.json()["url"].endswith(ext)   # the BYTES decide, not the name


def test_fake_image_is_refused(client, review):
    r = upload(client, review, b"MZ\x90\x00 this is a program, not a photo")   # called photo.jpg!
    assert r.status_code == 415
    assert r.json()["code"] == "unsupported_media_type" and r.json()["message"] == "The file is not a valid image"


def test_gif_is_refused(client, review):
    assert upload(client, review, image_bytes("GIF"), name="a.gif", content_type="image/gif").status_code == 415


def test_too_big(client, review, monkeypatch):
    monkeypatch.setattr(settings, "review_photo_max_bytes", 1000)
    r = upload(client, review, image_bytes(size=(400, 400)) + b"\x00" * 2000)
    assert r.status_code == 413


def test_too_many_pixels(client, review, monkeypatch):
    monkeypatch.setattr(settings, "review_photo_max_pixels", 1000)   # 64 x 48 = 3072 pixels
    assert upload(client, review, image_bytes()).status_code == 415


def test_gps_location_is_removed(client, review, storage):
    exif = Image.Exif()
    exif[0x010F] = "PhoneMaker"                  # camera maker
    exif[0x8825] = {1: "N", 2: (18.0, 37.0, 0.0)}  # GPS: a home near Pune
    r = upload(client, review, image_bytes(exif=exif.tobytes()))
    saved = Image.open(storage.base_dir / r.json()["url"].removeprefix("/media/"))
    assert len(saved.getexif()) == 0             # no camera, no location


def test_only_the_author_can_upload(client, db, review):
    ravi = login(db, "ravi@example.com", "Ravi Patil")
    assert upload(client, review, image_bytes(), headers=ravi).status_code == 403
    r = client.post(f"/reviews/{review['id']}/photos", files={"file": ("a.jpg", image_bytes(), "image/jpeg")})
    assert r.status_code == 401


def test_at_most_four_photos(client, review):
    for _ in range(4):
        assert upload(client, review, image_bytes()).status_code == 201
    r = upload(client, review, image_bytes())
    assert r.status_code == 409 and "at most 4" in r.json()["message"]


def test_upload_body_limit_is_only_for_uploads(client, review):
    big_json = {"rating": 5, "title": "x" * 10, "body": "y" * 2_000_000}   # 2 MB JSON: still refused
    assert client.patch(f"/reviews/{review['id']}", json=big_json, headers=review["headers"]).status_code == 413


# ---------- moderation + gallery ----------
def test_pending_photos_are_not_public(client, review, admin_headers):
    photo = upload(client, review, image_bytes()).json()
    assert client.get(f"/products/{review['product_id']}/review-photos").json() == []
    items = client.get(f"/products/{review['product_id']}/reviews").json()["items"]
    assert items[0]["photos"] == []

    queue = client.get("/admin/review-photos", headers=admin_headers).json()
    assert [p["id"] for p in queue] == [photo["id"]]
    r = client.patch(f"/admin/review-photos/{photo['id']}", json={"status": "approved"}, headers=admin_headers)
    assert r.status_code == 200 and r.json()["status"] == "approved"

    gallery = client.get(f"/products/{review['product_id']}/review-photos").json()
    assert gallery[0]["id"] == photo["id"] and gallery[0]["author"] == "Asha K." and gallery[0]["rating"] == 5
    items = client.get(f"/products/{review['product_id']}/reviews").json()["items"]
    assert [p["id"] for p in items[0]["photos"]] == [photo["id"]]
    assert client.get("/admin/review-photos", headers=admin_headers).json() == []   # queue is empty


def test_rejected_never_shown_and_do_not_count(client, review, admin_headers):
    photos = [upload(client, review, image_bytes()).json() for _ in range(4)]
    client.patch(f"/admin/review-photos/{photos[0]['id']}", json={"status": "rejected"}, headers=admin_headers)
    assert client.get(f"/products/{review['product_id']}/review-photos").json() == []
    assert upload(client, review, image_bytes()).status_code == 201   # a rejected photo frees a place


def test_moderation_is_admin_only(client, review):
    photo = upload(client, review, image_bytes()).json()
    assert client.get("/admin/review-photos", headers=review["headers"]).status_code == 403
    r = client.patch(f"/admin/review-photos/{photo['id']}", json={"status": "approved"}, headers=review["headers"])
    assert r.status_code == 403


def test_bad_moderation_status(client, review, admin_headers):
    photo = upload(client, review, image_bytes()).json()
    r = client.patch(f"/admin/review-photos/{photo['id']}", json={"status": "pending"}, headers=admin_headers)
    assert r.status_code == 422


# ---------- cleanup ----------
def test_delete_photo_removes_the_file(client, db, review, storage):
    photo = upload(client, review, image_bytes()).json()
    path = storage.base_dir / photo["url"].removeprefix("/media/")
    ravi = login(db, "ravi@example.com", "Ravi Patil")
    assert client.delete(f"/review-photos/{photo['id']}", headers=ravi).status_code == 403
    assert client.delete(f"/review-photos/{photo['id']}", headers=review["headers"]).status_code == 204
    assert not path.exists()
    assert client.delete(f"/review-photos/{photo['id']}", headers=review["headers"]).status_code == 404


def test_delete_review_removes_its_files(client, review, storage):
    photo = upload(client, review, image_bytes()).json()
    path = storage.base_dir / photo["url"].removeprefix("/media/")
    assert client.delete(f"/reviews/{review['id']}", headers=review["headers"]).status_code == 204
    assert not path.exists()


def test_storage_key_cannot_escape_the_folder(storage):
    with pytest.raises(ValueError):
        storage.save("../../evil.py", b"x")

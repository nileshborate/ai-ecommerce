"""User model and password hashing (Episode 027)."""
import bcrypt
import pytest
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend.app.core.security import hash_password, verify_and_update, verify_password
from backend.app.models import User
from backend.app.schemas.user import UserRead
from backend.app.services.user_service import authenticate, create_user

PASSWORD = "Shop@Sphere2026"


# ---------- hashing ----------

def test_hash_is_not_the_password():
    hashed = hash_password(PASSWORD)
    assert hashed != PASSWORD
    assert PASSWORD not in hashed
    assert hashed.startswith("$argon2id$")   # algorithm + settings are stored inside the hash


def test_same_password_gives_different_hashes():
    # A new random salt every time: equal passwords cannot be spotted in the table.
    first, second = hash_password(PASSWORD), hash_password(PASSWORD)
    assert first != second
    assert verify_password(PASSWORD, first) and verify_password(PASSWORD, second)


def test_wrong_password_fails():
    hashed = hash_password(PASSWORD)
    assert verify_password("shop@sphere2026", hashed) is False   # case matters
    assert verify_password("", hashed) is False


def test_broken_hash_is_a_failed_login_not_a_crash():
    assert verify_password(PASSWORD, "not-a-real-hash") is False
    assert verify_and_update(PASSWORD, "not-a-real-hash") == (False, None)


def test_old_bcrypt_hash_still_works_and_gets_upgraded():
    old = bcrypt.hashpw(PASSWORD.encode(), bcrypt.gensalt()).decode()   # e.g. imported from an old system
    valid, new_hash = verify_and_update(PASSWORD, old)
    assert valid is True
    assert new_hash is not None and new_hash.startswith("$argon2id$")


def test_current_hash_needs_no_upgrade():
    assert verify_and_update(PASSWORD, hash_password(PASSWORD)) == (True, None)


# ---------- users table ----------

def test_create_user_stores_only_the_hash(db):
    user = create_user(db, email="  Nilesh@Example.COM ", full_name="Nilesh Borate", password=PASSWORD)
    assert user.id is not None
    assert user.email == "nilesh@example.com"          # normalized
    assert user.password_hash != PASSWORD
    assert verify_password(PASSWORD, user.password_hash)
    assert user.is_active is True and user.last_login_at is None
    assert PASSWORD not in repr(user) and user.password_hash not in repr(user)


def test_duplicate_email_is_409_in_any_case(db):
    create_user(db, email="nilesh@example.com", full_name="Nilesh", password=PASSWORD)
    with pytest.raises(HTTPException) as err:
        create_user(db, email="NILESH@example.com", full_name="Copy", password=PASSWORD)
    assert err.value.status_code == 409


def test_database_unique_constraint_is_the_last_guard(db):
    db.add(User(email="a@example.com", full_name="A", password_hash="x"))
    db.commit()
    db.add(User(email="A@Example.com", full_name="B", password_hash="y"))   # skips the service check
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_many_users_without_mobile_but_mobile_is_unique(db):
    create_user(db, email="one@example.com", full_name="One", password=PASSWORD)
    create_user(db, email="two@example.com", full_name="Two", password=PASSWORD)   # both mobile = NULL
    create_user(db, email="three@example.com", full_name="Three", password=PASSWORD, mobile="9876543210")
    with pytest.raises(HTTPException) as err:
        create_user(db, email="four@example.com", full_name="Four", password=PASSWORD, mobile="9876543210")
    assert err.value.status_code == 409


def test_user_read_never_contains_the_hash(db):
    user = create_user(db, email="nilesh@example.com", full_name="Nilesh", password=PASSWORD)
    data = UserRead.model_validate(user).model_dump()
    assert "password_hash" not in data and "password" not in data
    assert data["email"] == "nilesh@example.com"


# ---------- authenticate (used by login in Episode 029) ----------

def test_authenticate_success_and_failures(db):
    create_user(db, email="nilesh@example.com", full_name="Nilesh", password=PASSWORD)
    user = authenticate(db, "NILESH@example.com", PASSWORD)
    assert user is not None and user.last_login_at is not None
    assert authenticate(db, "nilesh@example.com", "wrong") is None
    assert authenticate(db, "nobody@example.com", PASSWORD) is None


def test_inactive_user_cannot_authenticate(db):
    user = create_user(db, email="nilesh@example.com", full_name="Nilesh", password=PASSWORD)
    user.is_active = False
    db.commit()
    assert authenticate(db, "nilesh@example.com", PASSWORD) is None


def test_authenticate_upgrades_an_old_bcrypt_hash(db):
    old = bcrypt.hashpw(PASSWORD.encode(), bcrypt.gensalt()).decode()
    db.add(User(email="legacy@example.com", full_name="Legacy", password_hash=old))
    db.commit()
    assert authenticate(db, "legacy@example.com", PASSWORD) is not None
    stored = db.scalar(select(User.password_hash).where(User.email == "legacy@example.com"))
    assert stored.startswith("$argon2id$")
    assert verify_password(PASSWORD, stored)

"""Shared test fixtures: every test gets a fresh in-memory SQLite database.
    TEST_DATABASE_URL set (backend/.env) → tests run on a real PostgreSQL test database,
    built with our Alembic migrations. Not set → in-memory SQLite (quick, no server needed).
    Tests NEVER use the development database.
"""
from pathlib import Path
from datetime import datetime, timezone

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
 
from backend.app.core.config import settings
from backend.app.core.rate_limit import ALL_LIMITERS
from backend.app.db.base import Base
from backend.app.db.session import get_db
from backend.app.main import app
from backend.app.core.security import create_access_token
from backend.app.models import Role
from backend.app.services.user_service import create_user

TEST_URL = settings.test_database_url
ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"

def check_safe_test_database(url: str) -> None:
    """Refuse to run tests on any database that could hold real data."""
    if make_url(url) == make_url(settings.database_url):
        raise RuntimeError("TEST_DATABASE_URL must not be the same as DATABASE_URL")
    if not (make_url(url).database or "").endswith("_test"):
        raise RuntimeError("Test database name must end with '_test'")

if TEST_URL:
    check_safe_test_database(TEST_URL)
    test_engine = create_engine(TEST_URL)
else:
    # StaticPool: all sessions share the same in-memory database.
    test_engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

TestingSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)

@pytest.fixture(scope="session", autouse=True)
def database_schema():
    """Build the tables once for the whole test run."""
    if TEST_URL:
        config = Config(str(ALEMBIC_INI))
        config.set_main_option("sqlalchemy.url", TEST_URL.replace("%", "%%"))
        command.upgrade(config, "head")   # same migrations as production
    else:
        Base.metadata.create_all(bind=test_engine)
    yield
    if not TEST_URL:
        Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()

def clean_tables() -> None:
    # Every table our models know, so a new table (product_images) is never forgotten.
    # sorted_tables = parents first; reversed = children first (images before products).
    tables = [t.name for t in reversed(Base.metadata.sorted_tables)]
    with test_engine.begin() as conn:
        if TEST_URL:
            # Sequences (ids) are not rolled back by transactions, so we reset them here.
            conn.execute(text(f"TRUNCATE {', '.join(tables)} RESTART IDENTITY CASCADE"))
        else:
            for name in tables:
                conn.execute(text(f"DELETE FROM {name}"))

@pytest.fixture(autouse=True)
def fresh_rate_limits():
    """Episode 037: the rate limiters live in memory for the whole test run.
    Every test starts with no failures counted."""
    for limiter in ALL_LIMITERS:
        limiter.clear()
    yield

@pytest.fixture()
def db():
    clean_tables()   # every test starts with empty tables and ids from 1
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db):
    # The API uses our test session instead of the development database.
    app.dependency_overrides[get_db] = lambda: db
    #yield TestClient(app)
    yield TestClient(app, base_url=f"http://testserver{settings.api_prefix}")
    app.dependency_overrides.clear()

@pytest.fixture()
def admin_headers(db):
    """Authorization header of a fresh admin user (Episode 032)."""
    admin = create_user(db, email="admin@example.com", full_name="Store Admin",
                        password="admin pass 2026", role=Role.ADMIN)
    # Episode 036: admins need two-factor login. This test admin has it on.
    admin.totp_enabled_at = datetime.now(timezone.utc)
    db.commit()
    return {"Authorization": f"Bearer {create_access_token(admin.id)}"}

@pytest.fixture()
def admin_client(client, admin_headers):
    """A client logged in as an admin: catalog write endpoints need one."""
    client.headers.update(admin_headers)
    return client



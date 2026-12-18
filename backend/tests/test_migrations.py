"""Alembic migrations: one head, upgrade + downgrade on an empty database,
and the data migration from Episode 022. (Restored in Episode 033.)"""
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, inspect

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


def alembic_config(url: str | None = None) -> Config:
    config = Config(str(ALEMBIC_INI))
    if url:
        config.set_main_option("sqlalchemy.url", url)
    return config


def columns(engine, table: str) -> list[str]:
    return [c["name"] for c in inspect(engine).get_columns(table)]


def test_migrations_have_a_single_head():
    # Two heads means two developers created migrations in parallel: merge them first.
    heads = ScriptDirectory.from_config(alembic_config()).get_heads()
    assert len(heads) == 1


def test_upgrade_and_downgrade(tmp_path):
    # A temporary SQLite file: the real PostgreSQL database is never touched.
    url = f"sqlite:///{tmp_path / 'migrations.db'}"
    config = alembic_config(url)
    engine = create_engine(url)

    command.upgrade(config, "head")
    assert {"alembic_version", "categories", "products", "product_images", "refresh_tokens",
            "users", "password_reset_tokens", "email_verification_tokens", "oauth_accounts","backup_codes", "audit_logs"} <= set(inspect(engine).get_table_names())
    assert "brand" in columns(engine, "products")
    assert "parent_id" in columns(engine, "categories")
    assert "password_changed_at" in columns(engine, "users")   # Episode 031
    assert "role" in columns(engine, "users")                  # Episode 032
    assert "email_verified_at" in columns(engine, "users")     # Episode 034
    password = next(c for c in inspect(engine).get_columns("users") if c["name"] == "password_hash")
    assert password["nullable"] is True                         # Episode 035: Google-only accounts
    assert {"totp_secret", "totp_enabled_at", "totp_last_step"} <= set(columns(engine, "users"))   # Episode 036
    command.downgrade(config, "base")
    assert set(inspect(engine).get_table_names()) == {"alembic_version"}
    engine.dispose()


def test_mrp_migration_fills_existing_rows(tmp_path):
    # Data migration: rows that existed before the mrp migration get mrp = price.
    # We look the revision up by its message, so this works with any revision ids.
    script = ScriptDirectory.from_config(alembic_config())
    mrp = next((r for r in script.walk_revisions() if "mrp" in (r.doc or "").lower()), None)
    if mrp is None:
        pytest.skip("no mrp migration in this project")

    url = f"sqlite:///{tmp_path / 'data.db'}"
    config = alembic_config(url)
    engine = create_engine(url)
    command.upgrade(config, mrp.down_revision)       # the database just BEFORE the mrp migration
    with engine.begin() as conn:
        # SQLite has no now(), so the timestamps are given here.
        conn.exec_driver_sql("INSERT INTO categories (name, slug, created_at) VALUES ('Electronics', 'electronics', CURRENT_TIMESTAMP)")
        conn.exec_driver_sql(
            "INSERT INTO products (sku, name, price, stock, category_id, created_at, updated_at) "
            "VALUES ('MOUSE-001', 'Mouse', 799, 25, 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
        )
    command.upgrade(config, "head")
    with engine.connect() as conn:
        row = conn.exec_driver_sql("SELECT price, mrp, rating, rating_count FROM products").one()
    assert (float(row[0]), float(row[1]), float(row[2]), row[3]) == (799.0, 799.0, 0.0, 0)
    engine.dispose()

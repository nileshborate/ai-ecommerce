from pathlib import Path
 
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
    inspector = inspect(engine)
    assert {"alembic_version", "categories", "products", "product_images", "refresh_tokens", "users"} <= set(inspector.get_table_names())
    assert "brand" in [c["name"] for c in inspector.get_columns("products")]
    assert "parent_id" in [c["name"] for c in inspector.get_columns("categories")]
 
    command.downgrade(config, "base")
    assert set(inspect(engine).get_table_names()) == {"alembic_version"}
    engine.dispose()


def test_mrp_migration_fills_existing_rows(tmp_path):
    # Data migration: rows that existed before EP022 get mrp = price.
    url = f"sqlite:///{tmp_path / 'data.db'}"
    config = alembic_config(url)
    engine = create_engine(url)
    command.upgrade(config, "d36e2651c80f")  # the database as it was after Episode 020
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

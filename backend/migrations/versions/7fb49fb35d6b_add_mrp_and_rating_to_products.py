"""add mrp and rating to products

Revision ID: 7fb49fb35d6b
Revises: d36e2651c80f
Create Date: 2026-12-07 16:20:04.744442

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7fb49fb35d6b'
down_revision: Union[str, Sequence[str], None] = 'd36e2651c80f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # batch_alter_table: works on PostgreSQL and on SQLite (used by our tests).
    with op.batch_alter_table("products") as batch:
        # Step 1: add mrp as NULLABLE, so the existing rows are still valid.
        batch.add_column(sa.Column("mrp", sa.Numeric(precision=10, scale=2), nullable=True))
        # rating / rating_count: server_default fills every existing row with 0.
        batch.add_column(sa.Column("rating", sa.Numeric(precision=2, scale=1), server_default="0", nullable=False))
        batch.add_column(sa.Column("rating_count", sa.Integer(), server_default="0", nullable=False))

    # Step 2: fill mrp for existing products (no discount yet: mrp = price).
    op.execute("UPDATE products SET mrp = price WHERE mrp IS NULL")

    with op.batch_alter_table("products") as batch:
        # Step 3: now every row has a value, so mrp can be NOT NULL.
        batch.alter_column("mrp", existing_type=sa.Numeric(precision=10, scale=2), nullable=False)
        # Autogenerate does not detect CHECK constraints: we add them by hand.
        batch.create_check_constraint("ck_products_mrp_gte_price", "mrp >= price")
        batch.create_check_constraint("ck_products_rating_range", "rating >= 0 AND rating <= 5")
        batch.create_check_constraint("ck_products_rating_count_not_negative", "rating_count >= 0")


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("products") as batch:
        batch.drop_constraint("ck_products_rating_count_not_negative", type_="check")
        batch.drop_constraint("ck_products_rating_range", type_="check")
        batch.drop_constraint("ck_products_mrp_gte_price", type_="check")
        batch.drop_column("rating_count")
        batch.drop_column("rating")
        batch.drop_column("mrp")
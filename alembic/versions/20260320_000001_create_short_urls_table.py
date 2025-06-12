"""create short urls table

Revision ID: 20260320_000001
Revises:
Create Date: 2026-03-20 00:00:01
"""

from alembic import op
import sqlalchemy as sa


revision = "20260320_000001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "short_urls",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("original_url", sa.Text(), nullable=False),
        sa.Column("short_code", sa.String(length=64), nullable=False),
        sa.Column("click_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("short_code"),
    )
    op.create_index(op.f("ix_short_urls_id"), "short_urls", ["id"], unique=False)
    op.create_index(op.f("ix_short_urls_short_code"), "short_urls", ["short_code"], unique=True)


def downgrade() -> None:
    op.drop_index(op.f("ix_short_urls_short_code"), table_name="short_urls")
    op.drop_index(op.f("ix_short_urls_id"), table_name="short_urls")
    op.drop_table("short_urls")

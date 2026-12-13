"""create countries table

Revision ID: a2c4e6f8b0d1
Revises: f7b9d1e3a5c6
Create Date: 2026-12-13 10:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a2c4e6f8b0d1"
down_revision: str | Sequence[str] | None = "f7b9d1e3a5c6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the countries table: dial codes and contact number lengths."""
    op.create_table(
        "countries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("iso_code", sa.String(length=2), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("dial_code", sa.String(length=3), nullable=False),
        sa.Column("contact_number_min_digits", sa.SmallInteger(), nullable=False),
        sa.Column("contact_number_max_digits", sa.SmallInteger(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=True),
        sa.Column("updated_by", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "contact_number_min_digits >= 1 "
            "AND contact_number_min_digits <= contact_number_max_digits "
            "AND contact_number_max_digits <= 15",
            name="ck_countries_contact_number_digits",
        ),
        sa.ForeignKeyConstraint(["created_by"], ["usersreplica.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["usersreplica.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_countries_id"), "countries", ["id"], unique=False)
    op.create_index(op.f("ix_countries_guid"), "countries", ["guid"], unique=True)
    op.create_index(op.f("ix_countries_name"), "countries", ["name"], unique=False)
    op.create_index(op.f("ix_countries_dial_code"), "countries", ["dial_code"], unique=False)
    op.create_index(op.f("ix_countries_is_active"), "countries", ["is_active"], unique=False)
    op.create_index(op.f("ix_countries_created_by"), "countries", ["created_by"], unique=False)
    op.create_index(op.f("ix_countries_updated_by"), "countries", ["updated_by"], unique=False)
    # ISO codes are unique among active rows only, so a deleted country can be re-added.
    op.create_index(
        "uq_countries_active_iso_code",
        "countries",
        ["iso_code"],
        unique=True,
        postgresql_where=sa.text("is_active"),
    )


def downgrade() -> None:
    """Drop the countries table."""
    op.drop_index("uq_countries_active_iso_code", table_name="countries")
    op.drop_index(op.f("ix_countries_updated_by"), table_name="countries")
    op.drop_index(op.f("ix_countries_created_by"), table_name="countries")
    op.drop_index(op.f("ix_countries_is_active"), table_name="countries")
    op.drop_index(op.f("ix_countries_dial_code"), table_name="countries")
    op.drop_index(op.f("ix_countries_name"), table_name="countries")
    op.drop_index(op.f("ix_countries_guid"), table_name="countries")
    op.drop_index(op.f("ix_countries_id"), table_name="countries")
    op.drop_table("countries")

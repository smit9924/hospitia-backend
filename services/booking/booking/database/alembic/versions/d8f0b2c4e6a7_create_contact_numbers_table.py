"""create contact numbers table

Revision ID: d8f0b2c4e6a7
Revises: b5d7f9a1c3e2
Create Date: 2026-12-13 10:10:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d8f0b2c4e6a7"
down_revision: str | Sequence[str] | None = "b5d7f9a1c3e2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the contact numbers table."""
    op.create_table(
        "contact_numbers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("country_id", sa.Integer(), nullable=False),
        sa.Column("number", sa.String(length=15), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=True),
        sa.Column("updated_by", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["country_id"], ["countries.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["created_by"], ["usersreplica.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["usersreplica.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_contact_numbers_id"), "contact_numbers", ["id"], unique=False)
    op.create_index(op.f("ix_contact_numbers_guid"), "contact_numbers", ["guid"], unique=True)
    op.create_index(op.f("ix_contact_numbers_country_id"), "contact_numbers", ["country_id"], unique=False)
    op.create_index(op.f("ix_contact_numbers_number"), "contact_numbers", ["number"], unique=False)
    op.create_index(op.f("ix_contact_numbers_created_by"), "contact_numbers", ["created_by"], unique=False)
    op.create_index(op.f("ix_contact_numbers_updated_by"), "contact_numbers", ["updated_by"], unique=False)


def downgrade() -> None:
    """Drop the contact numbers table."""
    op.drop_index(op.f("ix_contact_numbers_updated_by"), table_name="contact_numbers")
    op.drop_index(op.f("ix_contact_numbers_created_by"), table_name="contact_numbers")
    op.drop_index(op.f("ix_contact_numbers_number"), table_name="contact_numbers")
    op.drop_index(op.f("ix_contact_numbers_country_id"), table_name="contact_numbers")
    op.drop_index(op.f("ix_contact_numbers_guid"), table_name="contact_numbers")
    op.drop_index(op.f("ix_contact_numbers_id"), table_name="contact_numbers")
    op.drop_table("contact_numbers")

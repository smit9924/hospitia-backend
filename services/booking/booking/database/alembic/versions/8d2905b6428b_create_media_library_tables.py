"""create media library, organization media mappings and guest media mappings tables

Revision ID: 8d2905b6428b
Revises: a8c0e2f4b6d8
Create Date: 2026-12-29 08:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "8d2905b6428b"
down_revision: str | Sequence[str] | None = "a8c0e2f4b6d8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _audit_columns() -> list[sa.Column]:
    """Return the `AuditMixin` columns shared by every table."""
    return [
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=True),
        sa.Column("updated_by", sa.Integer(), nullable=True),
    ]


def _create_common_indexes(table: str) -> None:
    """Create the id, guid and audit indexes every table has."""
    op.create_index(op.f(f"ix_{table}_id"), table, ["id"], unique=False)
    op.create_index(op.f(f"ix_{table}_guid"), table, ["guid"], unique=True)
    op.create_index(op.f(f"ix_{table}_created_by"), table, ["created_by"], unique=False)
    op.create_index(op.f(f"ix_{table}_updated_by"), table, ["updated_by"], unique=False)


def _drop_common_indexes(table: str) -> None:
    """Drop the indexes created by `_create_common_indexes`."""
    op.drop_index(op.f(f"ix_{table}_updated_by"), table_name=table)
    op.drop_index(op.f(f"ix_{table}_created_by"), table_name=table)
    op.drop_index(op.f(f"ix_{table}_guid"), table_name=table)
    op.drop_index(op.f(f"ix_{table}_id"), table_name=table)


def upgrade() -> None:
    """Create the media library and its organization and guest mappings, with their checks and indexes."""
    op.create_table(
        "media_library",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("storage_key", sa.String(length=300), nullable=False),
        sa.Column("original_file_name", sa.String(length=255), nullable=False),
        sa.Column("file_extension", sa.String(length=10), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("checksum_sha256", sa.String(length=64), nullable=False),
        sa.Column("source", sa.String(length=20), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.Column("deleted_by", sa.Integer(), nullable=True),
        *_audit_columns(),
        sa.CheckConstraint("source IN ('camera', 'upload')", name="ck_media_library_source"),
        sa.CheckConstraint("size_bytes > 0", name="ck_media_library_size_positive"),
        sa.ForeignKeyConstraint(["deleted_by"], ["usersreplica.id"]),
        sa.ForeignKeyConstraint(["created_by"], ["usersreplica.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["usersreplica.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("storage_key"),
    )
    _create_common_indexes("media_library")

    op.create_table(
        "organization_media_mappings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Integer(), nullable=False),
        sa.Column("media_id", sa.Integer(), nullable=False),
        sa.Column("category", sa.String(length=30), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        *_audit_columns(),
        sa.CheckConstraint(
            "category IN ('guest_photo', 'id_proof')",
            name="ck_organization_media_mappings_category",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'active', 'replaced', 'deleted')",
            name="ck_organization_media_mappings_status",
        ),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["media_id"], ["media_library.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["created_by"], ["usersreplica.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["usersreplica.id"]),
        sa.PrimaryKeyConstraint("id"),
        # A file is mapped to an organization at most once.
        sa.UniqueConstraint(
            "organization_id",
            "media_id",
            name="uq_organization_media_mappings_organization_media",
        ),
    )
    _create_common_indexes("organization_media_mappings")
    op.create_index(
        op.f("ix_organization_media_mappings_organization_id"),
        "organization_media_mappings",
        ["organization_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_organization_media_mappings_media_id"),
        "organization_media_mappings",
        ["media_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_organization_media_mappings_status"),
        "organization_media_mappings",
        ["status"],
        unique=False,
    )

    op.create_table(
        "guest_media_mappings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("guest_id", sa.Integer(), nullable=False),
        sa.Column("media_id", sa.Integer(), nullable=False),
        sa.Column("media_type", sa.String(length=30), nullable=False),
        sa.Column("is_current", sa.Boolean(), nullable=False),
        *_audit_columns(),
        sa.CheckConstraint(
            "media_type IN ('guest_photo', 'id_proof_front', 'id_proof_back')",
            name="ck_guest_media_mappings_media_type",
        ),
        sa.ForeignKeyConstraint(["guest_id"], ["guest_details.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["media_id"], ["media_library.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["created_by"], ["usersreplica.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["usersreplica.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    _create_common_indexes("guest_media_mappings")
    op.create_index(op.f("ix_guest_media_mappings_guest_id"), "guest_media_mappings", ["guest_id"], unique=False)
    op.create_index(op.f("ix_guest_media_mappings_media_id"), "guest_media_mappings", ["media_id"], unique=True)
    # One current file per guest and media type.
    op.create_index(
        "uq_guest_media_mappings_one_current",
        "guest_media_mappings",
        ["guest_id", "media_type"],
        unique=True,
        postgresql_where=sa.text("is_current"),
    )


def downgrade() -> None:
    """Drop the guest and organization media mappings and the media library with their indexes."""
    op.drop_index("uq_guest_media_mappings_one_current", table_name="guest_media_mappings")
    op.drop_index(op.f("ix_guest_media_mappings_media_id"), table_name="guest_media_mappings")
    op.drop_index(op.f("ix_guest_media_mappings_guest_id"), table_name="guest_media_mappings")
    _drop_common_indexes("guest_media_mappings")
    op.drop_table("guest_media_mappings")

    op.drop_index(op.f("ix_organization_media_mappings_status"), table_name="organization_media_mappings")
    op.drop_index(op.f("ix_organization_media_mappings_media_id"), table_name="organization_media_mappings")
    op.drop_index(
        op.f("ix_organization_media_mappings_organization_id"),
        table_name="organization_media_mappings",
    )
    _drop_common_indexes("organization_media_mappings")
    op.drop_table("organization_media_mappings")

    _drop_common_indexes("media_library")
    op.drop_table("media_library")

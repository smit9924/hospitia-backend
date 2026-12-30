"""create domain name and website tables, and reserve platform names

Revision ID: c1f3a5e7b9d2
Revises: 8d2905b6428b
Create Date: 2026-12-30 09:00:00.000000

"""
import uuid
from collections.abc import Sequence
from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

revision: str = "c1f3a5e7b9d2"
down_revision: str | Sequence[str] | None = "8d2905b6428b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Platform names nobody may use as an organization's subdomain. A copy of
# `DOMAIN_NAME_PLATFORM_RESERVED` at the time of this migration: migrations
# don't import application code, which keeps changing.
RESERVED_PLATFORM_NAMES: tuple[str, ...] = (
    "www", "api", "app", "admin", "auth", "booking", "dashboard", "payment",
    "notification", "files", "grafana", "mail", "smtp", "static", "cdn",
    "assets", "help", "support", "status", "docs", "blog", "main-client",
    "hospitia", "localhost",
)  # fmt: skip

domain_names_table = sa.table(
    "domain_names",
    sa.column("guid", sa.Uuid()),
    sa.column("name", sa.String(length=30)),
    sa.column("is_reserved", sa.Boolean()),
    sa.column("created_at", sa.DateTime()),
    sa.column("updated_at", sa.DateTime()),
    sa.column("created_by", sa.Integer()),
    sa.column("updated_by", sa.Integer()),
)


def _audit_columns() -> list[sa.Column]:
    """Return the `AuditMixin` columns every table has."""
    return [
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=True),
        sa.Column("updated_by", sa.Integer(), nullable=True),
    ]


def _audit_foreign_keys() -> list[sa.ForeignKeyConstraint]:
    """Return the foreign keys of the `AuditMixin` columns."""
    return [
        sa.ForeignKeyConstraint(["created_by"], ["usersreplica.id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["usersreplica.id"]),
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
    """Create domain names, their organization mapping, websites, website versions and assets; reserve platform names."""
    op.create_table(
        "domain_names",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=30), nullable=False),
        sa.Column("is_reserved", sa.Boolean(), nullable=False),
        *_audit_columns(),
        sa.CheckConstraint("name = lower(name)", name="ck_domain_names_name_lowercase"),
        *_audit_foreign_keys(),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    _create_common_indexes("domain_names")
    op.create_index(op.f("ix_domain_names_is_reserved"), "domain_names", ["is_reserved"], unique=False)

    op.create_table(
        "organization_domain_name_mappings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Integer(), nullable=False),
        sa.Column("domain_name_id", sa.Integer(), nullable=False),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["domain_name_id"], ["domain_names.id"], ondelete="RESTRICT"),
        *_audit_foreign_keys(),
        sa.PrimaryKeyConstraint("id"),
    )
    _create_common_indexes("organization_domain_name_mappings")
    op.create_index(
        op.f("ix_organization_domain_name_mappings_organization_id"),
        "organization_domain_name_mappings",
        ["organization_id"],
        unique=True,
    )
    op.create_index(
        op.f("ix_organization_domain_name_mappings_domain_name_id"),
        "organization_domain_name_mappings",
        ["domain_name_id"],
        unique=True,
    )

    op.create_table(
        "websites",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Integer(), nullable=False),
        sa.Column("has_unpublished_changes", sa.Boolean(), nullable=False),
        *_audit_columns(),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        *_audit_foreign_keys(),
        sa.PrimaryKeyConstraint("id"),
    )
    _create_common_indexes("websites")
    op.create_index(op.f("ix_websites_organization_id"), "websites", ["organization_id"], unique=True)

    op.create_table(
        "website_versions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("website_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=True),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("storage_key", sa.String(length=300), nullable=False),
        sa.Column("content_size", sa.Integer(), nullable=False),
        sa.Column("published_at", sa.DateTime(), nullable=True),
        sa.Column("published_by", sa.Integer(), nullable=True),
        *_audit_columns(),
        sa.CheckConstraint(
            "status IN ('draft', 'published', 'archived')",
            name="ck_website_versions_status",
        ),
        sa.CheckConstraint(
            "(status = 'draft') = (version_number IS NULL)",
            name="ck_website_versions_number_unless_draft",
        ),
        sa.ForeignKeyConstraint(["website_id"], ["websites.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["published_by"], ["usersreplica.id"]),
        *_audit_foreign_keys(),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("storage_key"),
    )
    _create_common_indexes("website_versions")
    op.create_index(op.f("ix_website_versions_website_id"), "website_versions", ["website_id"], unique=False)
    op.create_index(
        "uq_website_versions_number", "website_versions", ["website_id", "version_number"], unique=True
    )
    # One working draft and at most one published version per website.
    op.create_index(
        "uq_website_versions_one_draft",
        "website_versions",
        ["website_id"],
        unique=True,
        postgresql_where=sa.text("status = 'draft'"),
    )
    op.create_index(
        "uq_website_versions_one_published",
        "website_versions",
        ["website_id"],
        unique=True,
        postgresql_where=sa.text("status = 'published'"),
    )

    op.create_table(
        "website_assets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("guid", sa.Uuid(), nullable=False),
        sa.Column("website_id", sa.Integer(), nullable=False),
        sa.Column("original_file_name", sa.String(length=255), nullable=False),
        sa.Column("file_extension", sa.String(length=10), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("checksum_sha256", sa.String(length=64), nullable=False),
        sa.Column("storage_key", sa.String(length=300), nullable=False),
        *_audit_columns(),
        sa.CheckConstraint(
            "file_extension IN ('jpg', 'png', 'webp')", name="ck_website_assets_file_extension"
        ),
        sa.CheckConstraint("size_bytes > 0", name="ck_website_assets_size_positive"),
        sa.ForeignKeyConstraint(["website_id"], ["websites.id"], ondelete="RESTRICT"),
        *_audit_foreign_keys(),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("storage_key"),
    )
    _create_common_indexes("website_assets")
    op.create_index(op.f("ix_website_assets_website_id"), "website_assets", ["website_id"], unique=False)

    now = datetime.now(UTC)
    op.bulk_insert(
        domain_names_table,
        [
            {
                "guid": uuid.uuid4(),
                "name": name,
                "is_reserved": True,
                "created_at": now,
                "updated_at": now,
                # System-inserted rows have no authenticated actor.
                "created_by": None,
                "updated_by": None,
            }
            for name in RESERVED_PLATFORM_NAMES
        ],
    )


def downgrade() -> None:
    """Drop the website and domain name tables (the reserved names go with them). Stored files are kept."""
    op.drop_index(op.f("ix_website_assets_website_id"), table_name="website_assets")
    _drop_common_indexes("website_assets")
    op.drop_table("website_assets")

    op.drop_index("uq_website_versions_one_published", table_name="website_versions")
    op.drop_index("uq_website_versions_one_draft", table_name="website_versions")
    op.drop_index("uq_website_versions_number", table_name="website_versions")
    op.drop_index(op.f("ix_website_versions_website_id"), table_name="website_versions")
    _drop_common_indexes("website_versions")
    op.drop_table("website_versions")

    op.drop_index(op.f("ix_websites_organization_id"), table_name="websites")
    _drop_common_indexes("websites")
    op.drop_table("websites")

    op.drop_index(
        op.f("ix_organization_domain_name_mappings_domain_name_id"),
        table_name="organization_domain_name_mappings",
    )
    op.drop_index(
        op.f("ix_organization_domain_name_mappings_organization_id"),
        table_name="organization_domain_name_mappings",
    )
    _drop_common_indexes("organization_domain_name_mappings")
    op.drop_table("organization_domain_name_mappings")

    op.drop_index(op.f("ix_domain_names_is_reserved"), table_name="domain_names")
    _drop_common_indexes("domain_names")
    op.drop_table("domain_names")

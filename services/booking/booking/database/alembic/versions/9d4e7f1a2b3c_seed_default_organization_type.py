"""seed the default organization types

Revision ID: 9d4e7f1a2b3c
Revises: 8b4f6a2c1d90
Create Date: 2026-10-11 10:00:00.000000

"""
from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

import sqlalchemy as sa
from alembic import op

revision: str = "9d4e7f1a2b3c"
down_revision: str | Sequence[str] | None = "8b4f6a2c1d90"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# (guid, name, description).
# Fixed GUIDs keep the seeded rows identifiable across environments.
SEEDED_ORGANIZATION_TYPES: list[tuple[UUID, str, str]] = [
    (UUID("00000000-0000-0000-0000-000000000001"), "OTHER", "Default organization type."),
    (UUID("00000000-0000-0000-0000-000000000002"), "Guest House", "Small lodging that offers rooms to guests."),
    (UUID("00000000-0000-0000-0000-000000000003"), "Hotel", "Commercial lodging with rooms and guest services."),
    (UUID("00000000-0000-0000-0000-000000000004"), "Resort", "Lodging with on-site leisure and recreation facilities."),
]

organization_types_table = sa.table(
    "organization_types",
    sa.column("guid", sa.Uuid()),
    sa.column("name", sa.String(length=100)),
    sa.column("description", sa.String(length=500)),
    sa.column("created_at", sa.DateTime()),
    sa.column("updated_at", sa.DateTime()),
    sa.column("created_by", sa.Integer()),
    sa.column("updated_by", sa.Integer()),
)


def upgrade() -> None:
    """Insert the seeded organization types whose name does not exist yet."""
    bind = op.get_bind()
    existing_names = set(bind.execute(sa.select(organization_types_table.c.name)).scalars())

    now = datetime.now(UTC)
    rows_to_insert = [
        {
            "guid": guid,
            "name": name,
            "description": description,
            "created_at": now,
            "updated_at": now,
            # System-inserted rows have no authenticated actor.
            "created_by": None,
            "updated_by": None,
        }
        for guid, name, description in SEEDED_ORGANIZATION_TYPES
        if name not in existing_names
    ]
    if rows_to_insert:
        op.bulk_insert(organization_types_table, rows_to_insert)


def downgrade() -> None:
    """Remove the organization types inserted by this migration."""
    seeded_guids = [guid for guid, *_ in SEEDED_ORGANIZATION_TYPES]
    op.execute(
        organization_types_table.delete().where(organization_types_table.c.guid.in_(seeded_guids))
    )

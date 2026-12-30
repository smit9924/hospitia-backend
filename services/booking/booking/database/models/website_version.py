from datetime import datetime

from sqlalchemy import CheckConstraint, Index, String, text
from sqlmodel import Field, Relationship

from booking.types.enums import WebsiteVersionStatus

from .base import SQLModel
from .mixins import AuditMixin, GUIDMixin
from .users import UsersReplica
from .website import Website

WEBSITE_STORAGE_KEY_MAX_LENGTH = 300

_STATUS_VALUES = ", ".join(f"'{status.value}'" for status in WebsiteVersionStatus)


class WebsiteVersion(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model for one version of a website.

    The row holds metadata; the content (GrapesJS project data, HTML and
    CSS) is a JSON file in the file storage under `storage_key`. Each
    website has exactly one `draft`, overwritten on save, and at most one
    `published` version; publishing copies the draft into a new version and
    archives the previous one.

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier. Also the file name in the storage.
    website_id : int
        Foreign key to `websites.id`. Deletion is restricted.
    status : WebsiteVersionStatus
        `draft`, `published` or `archived`.
    version_number : int | None
        1, 2, 3, ... in publish order; None for the draft.
    revision : int
        Draft save counter, used to refuse saves from an outdated copy.
        Kept as-is on published versions.
    storage_key : str
        Key relative to the storage base path, e.g.
        `websites/<domain name guid>/<guid>.json`. Never sent to clients.
    content_size : int
        Size of the stored JSON in bytes.
    published_at : datetime | None
        When the version was published.
    published_by : int | None
        User replica that published the version.
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin` (`updated_*` = last draft save).
    published_user : UsersReplica | None
        The user who published the version.
    updated_user : UsersReplica | None
        The user who last saved the version.
    """

    __tablename__ = "website_versions"  # type: ignore
    __table_args__ = (
        CheckConstraint(f"status IN ({_STATUS_VALUES})", name="ck_website_versions_status"),
        CheckConstraint(
            "(status = 'draft') = (version_number IS NULL)",
            name="ck_website_versions_number_unless_draft",
        ),
        Index("uq_website_versions_number", "website_id", "version_number", unique=True),
        Index(
            "uq_website_versions_one_draft",
            "website_id",
            unique=True,
            postgresql_where=text("status = 'draft'"),
            sqlite_where=text("status = 'draft'"),
        ),
        Index(
            "uq_website_versions_one_published",
            "website_id",
            unique=True,
            postgresql_where=text("status = 'published'"),
            sqlite_where=text("status = 'published'"),
        ),
    )

    id: int | None = Field(default=None, primary_key=True, index=True)
    website_id: int = Field(foreign_key="websites.id", nullable=False, index=True, ondelete="RESTRICT")
    status: WebsiteVersionStatus = Field(sa_type=String(20), nullable=False)  # type: ignore[call-overload]
    version_number: int | None = Field(default=None)
    revision: int = Field(default=1, nullable=False)
    storage_key: str = Field(max_length=WEBSITE_STORAGE_KEY_MAX_LENGTH, nullable=False, unique=True)
    content_size: int = Field(nullable=False)
    published_at: datetime | None = Field(default=None)
    published_by: int | None = Field(default=None, foreign_key="usersreplica.id")

    website: Website = Relationship()
    # Several columns reference `usersreplica`, so each relationship names its own.
    published_user: UsersReplica | None = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[WebsiteVersion.published_by]"}
    )
    updated_user: UsersReplica | None = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[WebsiteVersion.updated_by]"}
    )


__all__ = [
    "WEBSITE_STORAGE_KEY_MAX_LENGTH",
    "WebsiteVersion",
]

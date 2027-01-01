from sqlalchemy import CheckConstraint, String, UniqueConstraint
from sqlmodel import Field, Relationship

from booking.types.enums import MediaCategory, MediaStatus

from .base import SQLModel
from .media_library import MediaLibrary
from .mixins import AuditMixin, GUIDMixin
from .organization import Organization

_CATEGORY_VALUES = ", ".join(f"'{category.value}'" for category in MediaCategory)
_STATUS_VALUES = ", ".join(f"'{status.value}'" for status in MediaStatus)


class OrganizationMediaMapping(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model linking a media file to an organization that uses it.

    It holds how the organization uses the file: what it is for and where it
    is in its lifecycle. Only members of a mapped organization (and admins)
    can read the file. Today an upload creates exactly one mapping, for the
    organization it was uploaded for; the table allows a file to be mapped to
    several organizations, at most once each.

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier of the mapping. Unique.
    organization_id : int
        Foreign key to `organizations.id`. Deletion of the organization is
        restricted (organizations are soft-deleted).
    media_id : int
        Foreign key to `media_library.id`. Unique together with
        `organization_id`. Deletion of the media row is restricted.
    category : MediaCategory
        What the file is for in this organization; decides the allowed file
        types at upload.
    status : MediaStatus
        `pending` until the organization links the file to a record, then
        `active`; `replaced` or `deleted` later. Only active and replaced
        files can be read.
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin`.
    organization : Organization
        The organization (via `organization_id`).
    media : MediaLibrary
        The file (via `media_id`).
    """

    __tablename__ = "organization_media_mappings"  # type: ignore
    __table_args__ = (
        CheckConstraint(f"category IN ({_CATEGORY_VALUES})", name="ck_organization_media_mappings_category"),
        CheckConstraint(f"status IN ({_STATUS_VALUES})", name="ck_organization_media_mappings_status"),
        UniqueConstraint("organization_id", "media_id", name="uq_organization_media_mappings_organization_media"),
    )

    id: int | None = Field(default=None, primary_key=True, index=True)
    organization_id: int = Field(foreign_key="organizations.id", nullable=False, index=True, ondelete="RESTRICT")
    media_id: int = Field(foreign_key="media_library.id", nullable=False, index=True, ondelete="RESTRICT")
    category: MediaCategory = Field(sa_type=String(30), nullable=False)  # type: ignore[call-overload]
    status: MediaStatus = Field(  # type: ignore[call-overload]
        default=MediaStatus.PENDING, sa_type=String(20), nullable=False, index=True
    )

    organization: Organization = Relationship()
    media: MediaLibrary = Relationship()


__all__ = [
    "OrganizationMediaMapping",
]

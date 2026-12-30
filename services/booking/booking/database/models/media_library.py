from datetime import datetime

from sqlalchemy import CheckConstraint, String
from sqlmodel import Field, Relationship

from booking.types.enums import MediaCategory, MediaSource, MediaStatus

from .base import SQLModel
from .mixins import AuditMixin, GUIDMixin
from .organization import Organization
from .users import UsersReplica

MEDIA_STORAGE_KEY_MAX_LENGTH = 300
MEDIA_ORIGINAL_FILE_NAME_MAX_LENGTH = 255
MEDIA_FILE_EXTENSION_MAX_LENGTH = 10
MEDIA_CONTENT_TYPE_MAX_LENGTH = 100
MEDIA_CHECKSUM_LENGTH = 64

_CATEGORY_VALUES = ", ".join(f"'{category.value}'" for category in MediaCategory)
_SOURCE_VALUES = ", ".join(f"'{source.value}'" for source in MediaSource)
_STATUS_VALUES = ", ".join(f"'{status.value}'" for status in MediaStatus)


class MediaLibrary(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model for one stored media file (a guest photo, an ID image, ...).

    The row holds the file's metadata; the content lives in the file storage
    under `storage_key`. Media is generic: other tables link to it (for
    example `guest_media_mappings`), and it never refers back to them.

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier. Also the object name in the storage.
    organization_id : int
        Foreign key to `organizations.id`: the organization the file belongs
        to. Only that organization's members (and admins) can read it.
        Deletion of the organization is restricted.
    storage_key : str
        Key relative to the storage base path, e.g.
        `guest-media/<organization guid>/<guid>.jpg`. Never sent to clients.
    original_file_name : str
        Sanitized file name from the upload (camera captures get a fixed
        name such as `guest-photo.jpg`). Used as the download name.
    file_extension : str
        Extension matching the detected type: `jpg`, `png`, `webp` or `pdf`.
    content_type : str
        MIME type detected from the file content.
    size_bytes : int
        Content size in bytes.
    checksum_sha256 : str
        Hex SHA-256 of the content, for integrity checks.
    category : MediaCategory
        What the file is for; decides the allowed file types.
    source : MediaSource
        Camera capture or file upload.
    status : MediaStatus
        `pending` until linked to a record, then `active`; `replaced` or
        `deleted` later. Only active and replaced files can be read.
    deleted_at : datetime | None
        When the file was soft-deleted.
    deleted_by : int | None
        User replica that soft-deleted the file.
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin` (`created_*` = uploaded at/by).
    created_user : UsersReplica | None
        The user who uploaded the file (via `created_by`).
    """

    __tablename__ = "media_library"  # type: ignore
    __table_args__ = (
        CheckConstraint(f"category IN ({_CATEGORY_VALUES})", name="ck_media_library_category"),
        CheckConstraint(f"source IN ({_SOURCE_VALUES})", name="ck_media_library_source"),
        CheckConstraint(f"status IN ({_STATUS_VALUES})", name="ck_media_library_status"),
        CheckConstraint("size_bytes > 0", name="ck_media_library_size_positive"),
    )

    id: int | None = Field(default=None, primary_key=True, index=True)
    organization_id: int = Field(foreign_key="organizations.id", nullable=False, index=True, ondelete="RESTRICT")
    storage_key: str = Field(max_length=MEDIA_STORAGE_KEY_MAX_LENGTH, nullable=False, unique=True)
    original_file_name: str = Field(max_length=MEDIA_ORIGINAL_FILE_NAME_MAX_LENGTH, nullable=False)
    file_extension: str = Field(max_length=MEDIA_FILE_EXTENSION_MAX_LENGTH, nullable=False)
    content_type: str = Field(max_length=MEDIA_CONTENT_TYPE_MAX_LENGTH, nullable=False)
    size_bytes: int = Field(nullable=False)
    checksum_sha256: str = Field(max_length=MEDIA_CHECKSUM_LENGTH, nullable=False)
    category: MediaCategory = Field(sa_type=String(30), nullable=False)  # type: ignore[call-overload]
    source: MediaSource = Field(sa_type=String(20), nullable=False)  # type: ignore[call-overload]
    status: MediaStatus = Field(  # type: ignore[call-overload]
        default=MediaStatus.PENDING, sa_type=String(20), nullable=False, index=True
    )
    deleted_at: datetime | None = Field(default=None)
    deleted_by: int | None = Field(default=None, foreign_key="usersreplica.id")

    organization: Organization = Relationship()
    # Several columns reference `usersreplica`, so the relationship names its own.
    created_user: UsersReplica | None = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[MediaLibrary.created_by]"}
    )


__all__ = [
    "MEDIA_ORIGINAL_FILE_NAME_MAX_LENGTH",
    "MediaLibrary",
]

from datetime import datetime

from sqlalchemy import CheckConstraint, String
from sqlmodel import Field, Relationship

from booking.types.enums import MediaSource

from .base import SQLModel
from .mixins import AuditMixin, GUIDMixin
from .users import UsersReplica

MEDIA_STORAGE_KEY_MAX_LENGTH = 300
MEDIA_ORIGINAL_FILE_NAME_MAX_LENGTH = 255
MEDIA_FILE_EXTENSION_MAX_LENGTH = 10
MEDIA_CONTENT_TYPE_MAX_LENGTH = 100
MEDIA_CHECKSUM_LENGTH = 64

_SOURCE_VALUES = ", ".join(f"'{source.value}'" for source in MediaSource)


class MediaLibrary(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model for one stored media file (a guest photo, an ID image, ...).

    The row holds only facts about the file itself; the content lives in the
    file storage under `storage_key`. Who owns the file, what it is for and
    whether it is in use are kept by mapping tables that link to it (for
    organizations, `organization_media_mappings`; for guests,
    `guest_media_mappings`). Media never refers back to them, so files that
    don't belong to an organization can use the same table.

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier. Also the object name in the storage.
    storage_key : str
        Key relative to the storage base path, e.g.
        `guest-media/<organization guid>/<guid>.jpg` (the organization it was
        uploaded for). Never sent to clients.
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
    source : MediaSource
        Camera capture or file upload.
    deleted_at : datetime | None
        When the file was soft-deleted: no mapping uses it any more. The
        stored object is kept. A soft-deleted file is never readable.
    deleted_by : int | None
        Foreign key to `usersreplica.id`: the user whose change soft-deleted
        the file.
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin` (`created_*` = uploaded at/by).
    created_user : UsersReplica | None
        The user who uploaded the file (via `created_by`).
    """

    __tablename__ = "media_library"  # type: ignore
    __table_args__ = (
        CheckConstraint(f"source IN ({_SOURCE_VALUES})", name="ck_media_library_source"),
        CheckConstraint("size_bytes > 0", name="ck_media_library_size_positive"),
    )

    id: int | None = Field(default=None, primary_key=True, index=True)
    storage_key: str = Field(max_length=MEDIA_STORAGE_KEY_MAX_LENGTH, nullable=False, unique=True)
    original_file_name: str = Field(max_length=MEDIA_ORIGINAL_FILE_NAME_MAX_LENGTH, nullable=False)
    file_extension: str = Field(max_length=MEDIA_FILE_EXTENSION_MAX_LENGTH, nullable=False)
    content_type: str = Field(max_length=MEDIA_CONTENT_TYPE_MAX_LENGTH, nullable=False)
    size_bytes: int = Field(nullable=False)
    checksum_sha256: str = Field(max_length=MEDIA_CHECKSUM_LENGTH, nullable=False)
    source: MediaSource = Field(sa_type=String(20), nullable=False)  # type: ignore[call-overload]
    deleted_at: datetime | None = Field(default=None)
    deleted_by: int | None = Field(default=None, foreign_key="usersreplica.id")

    # Several columns reference `usersreplica`, so the relationship names its own.
    created_user: UsersReplica | None = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[MediaLibrary.created_by]"}
    )


__all__ = [
    "MEDIA_ORIGINAL_FILE_NAME_MAX_LENGTH",
    "MediaLibrary",
]

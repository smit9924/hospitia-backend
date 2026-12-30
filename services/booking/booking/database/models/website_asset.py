from sqlalchemy import CheckConstraint, String
from sqlmodel import Field, Relationship

from booking.types.enums import WebsiteAssetFileType

from .base import SQLModel
from .mixins import AuditMixin, GUIDMixin
from .website import Website
from .website_version import WEBSITE_STORAGE_KEY_MAX_LENGTH

WEBSITE_ASSET_FILE_NAME_MAX_LENGTH = 255
WEBSITE_ASSET_CONTENT_TYPE_MAX_LENGTH = 100
WEBSITE_ASSET_CHECKSUM_LENGTH = 64

_FILE_TYPE_VALUES = ", ".join(f"'{file_type.value}'" for file_type in WebsiteAssetFileType)


class WebsiteAsset(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model for an image uploaded for a website.

    Assets are public: anyone can read them through the public asset
    endpoint once they know the website's subdomain and the asset GUID.
    They are kept apart from the private media library.

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier. Also the object name in the storage.
    website_id : int
        Foreign key to `websites.id`. Deletion is restricted.
    original_file_name : str
        Sanitized file name from the upload.
    file_extension : WebsiteAssetFileType
        `jpg`, `png` or `webp`, detected from the content.
    content_type : str
        MIME type detected from the content.
    size_bytes : int
        Content size in bytes.
    checksum_sha256 : str
        Hex SHA-256 of the content.
    storage_key : str
        Key relative to the storage base path, e.g.
        `websites/<domain name guid>/assets/<guid>.png`. Never sent to clients.
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin`.
    """

    __tablename__ = "website_assets"  # type: ignore
    __table_args__ = (
        CheckConstraint(f"file_extension IN ({_FILE_TYPE_VALUES})", name="ck_website_assets_file_extension"),
        CheckConstraint("size_bytes > 0", name="ck_website_assets_size_positive"),
    )

    id: int | None = Field(default=None, primary_key=True, index=True)
    website_id: int = Field(foreign_key="websites.id", nullable=False, index=True, ondelete="RESTRICT")
    original_file_name: str = Field(max_length=WEBSITE_ASSET_FILE_NAME_MAX_LENGTH, nullable=False)
    file_extension: WebsiteAssetFileType = Field(sa_type=String(10), nullable=False)  # type: ignore[call-overload]
    content_type: str = Field(max_length=WEBSITE_ASSET_CONTENT_TYPE_MAX_LENGTH, nullable=False)
    size_bytes: int = Field(nullable=False)
    checksum_sha256: str = Field(max_length=WEBSITE_ASSET_CHECKSUM_LENGTH, nullable=False)
    storage_key: str = Field(max_length=WEBSITE_STORAGE_KEY_MAX_LENGTH, nullable=False, unique=True)

    website: Website = Relationship()


__all__ = [
    "WEBSITE_ASSET_FILE_NAME_MAX_LENGTH",
    "WebsiteAsset",
]

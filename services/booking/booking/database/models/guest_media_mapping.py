from sqlalchemy import CheckConstraint, Index, String, text
from sqlmodel import Field, Relationship

from booking.types.enums import GuestMediaType

from .base import SQLModel
from .guest_detail import GuestDetail
from .media_library import MediaLibrary
from .mixins import AuditMixin, GUIDMixin

_MEDIA_TYPE_VALUES = ", ".join(f"'{media_type.value}'" for media_type in GuestMediaType)


class GuestMediaMapping(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model linking a booking guest to a media file (photo or ID image).

    A guest has at most one current file per media type; replaced files keep
    their mapping with `is_current` false, for history. The guest's booking
    is reached through `booking_guest_mappings` (a guest belongs to one booking).

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier of the mapping. Unique.
    guest_id : int
        Foreign key to `guest_details.id`. Deletion of the guest is
        restricted, so remove the guest's mappings first.
    media_id : int
        Foreign key to `media_library.id`. Unique: a file belongs to one
        guest. Deletion of the media row is restricted.
    media_type : GuestMediaType
        Guest photo, ID front or ID back.
    is_current : bool
        Whether this is the guest's file in use for `media_type`; at most
        one current mapping per guest and media type.
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin`.
    """

    __tablename__ = "guest_media_mappings"  # type: ignore
    __table_args__ = (
        CheckConstraint(f"media_type IN ({_MEDIA_TYPE_VALUES})", name="ck_guest_media_mappings_media_type"),
        Index(
            "uq_guest_media_mappings_one_current",
            "guest_id",
            "media_type",
            unique=True,
            postgresql_where=text("is_current"),
            sqlite_where=text("is_current"),
        ),
    )

    id: int | None = Field(default=None, primary_key=True, index=True)
    guest_id: int = Field(foreign_key="guest_details.id", nullable=False, index=True, ondelete="RESTRICT")
    media_id: int = Field(foreign_key="media_library.id", nullable=False, unique=True, index=True, ondelete="RESTRICT")
    media_type: GuestMediaType = Field(sa_type=String(30), nullable=False)  # type: ignore[call-overload]
    is_current: bool = Field(default=True, nullable=False)

    guest: GuestDetail = Relationship()
    media: MediaLibrary = Relationship()


__all__ = [
    "GuestMediaMapping",
]

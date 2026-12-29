from collections.abc import Sequence

from sqlalchemy.orm import selectinload
from sqlmodel import Session, col, select

from booking.database.models.guest_media_mapping import GuestMediaMapping
from booking.database.models.media_library import MediaLibrary
from booking.types.enums import GuestMediaType


def list_current_guest_media(*, session: Session, guest_ids: Sequence[int]) -> dict[int, list[GuestMediaMapping]]:
    """Fetch the current photo and ID images of several guests.

    Parameters
    ----------
    session : Session
        Active database session.
    guest_ids : Sequence[int]
        Internal IDs of the guests.

    Returns
    -------
    dict[int, list[GuestMediaMapping]]
        Current mappings (with their media and uploader loaded) keyed by
        guest ID; guests without media are absent.
    """
    if not guest_ids:
        return {}
    mappings = session.exec(
        select(GuestMediaMapping)
        .where(col(GuestMediaMapping.guest_id).in_(guest_ids), col(GuestMediaMapping.is_current))
        .options(selectinload(GuestMediaMapping.media).selectinload(MediaLibrary.created_user))  # type: ignore[arg-type]
        .order_by(col(GuestMediaMapping.id))
    ).all()
    by_guest: dict[int, list[GuestMediaMapping]] = {}
    for mapping in mappings:
        by_guest.setdefault(mapping.guest_id, []).append(mapping)
    return by_guest


def get_current_guest_media(
    *,
    session: Session,
    guest_id: int,
    media_type: GuestMediaType,
) -> GuestMediaMapping | None:
    """Fetch a guest's current mapping for one media type, if any.

    Parameters
    ----------
    session : Session
        Active database session.
    guest_id : int
        Internal ID of the guest.
    media_type : GuestMediaType
        Photo, ID front or ID back.

    Returns
    -------
    GuestMediaMapping | None
        The current mapping with its media loaded, or None.
    """
    return session.exec(
        select(GuestMediaMapping)
        .where(
            GuestMediaMapping.guest_id == guest_id,
            GuestMediaMapping.media_type == media_type,
            col(GuestMediaMapping.is_current),
        )
        .options(selectinload(GuestMediaMapping.media))  # type: ignore[arg-type]
    ).first()


def list_all_guest_media(*, session: Session, guest_ids: Sequence[int]) -> list[GuestMediaMapping]:
    """Fetch every mapping of several guests, current and replaced.

    Parameters
    ----------
    session : Session
        Active database session.
    guest_ids : Sequence[int]
        Internal IDs of the guests.

    Returns
    -------
    list[GuestMediaMapping]
        All their mappings, with media loaded.
    """
    if not guest_ids:
        return []
    return list(
        session.exec(
            select(GuestMediaMapping)
            .where(col(GuestMediaMapping.guest_id).in_(guest_ids))
            .options(selectinload(GuestMediaMapping.media))  # type: ignore[arg-type]
        ).all()
    )


def stage_guest_media(*, session: Session, mapping: GuestMediaMapping) -> None:
    """Stage a new or changed mapping without committing; the caller commits."""
    session.add(mapping)


def delete_guest_media(*, session: Session, mapping: GuestMediaMapping) -> None:
    """Stage a mapping's deletion without committing; the caller commits."""
    session.delete(mapping)


__all__ = [
    "delete_guest_media",
    "get_current_guest_media",
    "list_all_guest_media",
    "list_current_guest_media",
    "stage_guest_media",
]

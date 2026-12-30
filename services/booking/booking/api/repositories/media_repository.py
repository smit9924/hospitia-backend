from collections.abc import Sequence
from uuid import UUID

from sqlmodel import Session, col, select

from booking.database.models.media_library import MediaLibrary


def add_media(*, session: Session, media: MediaLibrary) -> MediaLibrary:
    """Insert a media row and commit it.

    Parameters
    ----------
    session : Session
        Active database session.
    media : MediaLibrary
        The media row to insert.

    Returns
    -------
    MediaLibrary
        The saved row, refreshed from the database.
    """
    session.add(media)
    session.commit()
    session.refresh(media)
    return media


def get_media_by_guid(*, session: Session, guid: UUID) -> MediaLibrary | None:
    """Fetch a media row by its GUID, whatever its status.

    Parameters
    ----------
    session : Session
        Active database session.
    guid : UUID
        The media GUID.

    Returns
    -------
    MediaLibrary | None
        The row, or None if no media has this GUID.
    """
    return session.exec(select(MediaLibrary).where(MediaLibrary.guid == guid)).first()


def get_media_by_guids(*, session: Session, guids: Sequence[UUID]) -> dict[UUID, MediaLibrary]:
    """Fetch several media rows by GUID, whatever their status.

    Parameters
    ----------
    session : Session
        Active database session.
    guids : Sequence[UUID]
        The media GUIDs.

    Returns
    -------
    dict[UUID, MediaLibrary]
        The rows found, keyed by GUID; unknown GUIDs are absent.
    """
    if not guids:
        return {}
    rows = session.exec(select(MediaLibrary).where(col(MediaLibrary.guid).in_(guids))).all()
    return {row.guid: row for row in rows}  # type: ignore[misc]


def stage_media(*, session: Session, media: MediaLibrary) -> None:
    """Stage a change to a media row without committing; the caller commits.

    Parameters
    ----------
    session : Session
        Active database session.
    media : MediaLibrary
        The changed row.
    """
    session.add(media)


__all__ = [
    "add_media",
    "get_media_by_guid",
    "get_media_by_guids",
    "stage_media",
]

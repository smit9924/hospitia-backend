from uuid import UUID

from sqlmodel import Session, select

from booking.database.models.media_library import MediaLibrary


def get_media_by_guid(*, session: Session, guid: UUID) -> MediaLibrary | None:
    """Fetch a media row by its GUID, soft-deleted or not.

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
    "get_media_by_guid",
    "stage_media",
]

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy.orm import selectinload
from sqlmodel import Session, col, select

from booking.database.models.media_library import MediaLibrary
from booking.database.models.organization_media_mapping import OrganizationMediaMapping


def add_organization_media(
    *,
    session: Session,
    media: MediaLibrary,
    mapping: OrganizationMediaMapping,
) -> OrganizationMediaMapping:
    """Insert a new media row and its organization mapping, and commit both.

    Parameters
    ----------
    session : Session
        Active database session.
    media : MediaLibrary
        The new media row.
    mapping : OrganizationMediaMapping
        The new mapping; its `media_id` is set from `media`.

    Returns
    -------
    OrganizationMediaMapping
        The saved mapping, refreshed, with its media loaded.
    """
    session.add(media)
    session.flush()  # assigns media.id without committing
    mapping.media_id = media.id  # type: ignore[assignment]
    session.add(mapping)
    session.commit()  # the file row and its mapping succeed or fail together
    session.refresh(mapping)
    return mapping


def get_organization_media(
    *,
    session: Session,
    organization_id: int,
    media_id: int,
) -> OrganizationMediaMapping | None:
    """Fetch an organization's mapping to a media file, whatever its status.

    Parameters
    ----------
    session : Session
        Active database session.
    organization_id : int
        Internal ID of the organization.
    media_id : int
        Internal ID of the media file.

    Returns
    -------
    OrganizationMediaMapping | None
        The mapping, or None if the organization doesn't use the file.
    """
    return session.exec(
        select(OrganizationMediaMapping).where(
            OrganizationMediaMapping.organization_id == organization_id,
            OrganizationMediaMapping.media_id == media_id,
        )
    ).first()


def get_organization_media_by_media_guids(
    *,
    session: Session,
    organization_id: int,
    media_guids: Sequence[UUID],
) -> dict[UUID, OrganizationMediaMapping]:
    """Fetch an organization's mappings to several media files, whatever their status.

    Parameters
    ----------
    session : Session
        Active database session.
    organization_id : int
        Internal ID of the organization.
    media_guids : Sequence[UUID]
        GUIDs of the media files.

    Returns
    -------
    dict[UUID, OrganizationMediaMapping]
        The mappings (with their media loaded) keyed by media GUID; files
        the organization doesn't use, and unknown GUIDs, are absent.
    """
    if not media_guids:
        return {}
    mappings = session.exec(
        select(OrganizationMediaMapping)
        .join(MediaLibrary, col(MediaLibrary.id) == col(OrganizationMediaMapping.media_id))
        .where(
            OrganizationMediaMapping.organization_id == organization_id,
            col(MediaLibrary.guid).in_(media_guids),
        )
        .options(selectinload(OrganizationMediaMapping.media))  # type: ignore[arg-type]
    ).all()
    return {mapping.media.guid: mapping for mapping in mappings}  # type: ignore[misc]


def list_media_organizations(*, session: Session, media_id: int) -> list[OrganizationMediaMapping]:
    """Fetch every organization mapping of a media file, whatever their status.

    Parameters
    ----------
    session : Session
        Active database session.
    media_id : int
        Internal ID of the media file.

    Returns
    -------
    list[OrganizationMediaMapping]
        The file's mappings, oldest first.
    """
    return list(
        session.exec(
            select(OrganizationMediaMapping)
            .where(OrganizationMediaMapping.media_id == media_id)
            .order_by(col(OrganizationMediaMapping.id))
        ).all()
    )


def stage_organization_media(*, session: Session, mapping: OrganizationMediaMapping) -> None:
    """Stage a change to a mapping without committing; the caller commits.

    Parameters
    ----------
    session : Session
        Active database session.
    mapping : OrganizationMediaMapping
        The changed mapping.
    """
    session.add(mapping)


__all__ = [
    "add_organization_media",
    "get_organization_media",
    "get_organization_media_by_media_guids",
    "list_media_organizations",
    "stage_organization_media",
]

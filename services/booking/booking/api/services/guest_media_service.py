"""
Guest photos and ID images: links media library files to booking guests.

The files themselves are stored and served by the media module
(`media_service`); this module only decides which file is a guest's photo,
ID front or ID back. Every function stages its changes and leaves the
commit to the calling booking action, so a check-in or replacement is saved
all at once or not at all.
"""

from collections.abc import Sequence
from uuid import UUID

from sqlmodel import Session

from booking.api.repositories.guest_media_repository import (
    delete_guest_media,
    get_current_guest_media,
    list_all_guest_media,
    list_current_guest_media,
    stage_guest_media,
)
from booking.api.services import booking_rules_service
from booking.api.services.media_service import (
    activate_media,
    get_pending_media,
    retire_media,
)
from booking.database.models.guest_detail import GuestDetail
from booking.database.models.guest_media_mapping import GuestMediaMapping
from booking.database.models.organization_media_mapping import OrganizationMediaMapping
from booking.exceptions.definitions.validation_exceptions import (
    BookingCheckInMediaMissingException,
    BookingGuestNotInBookingException,
    GuestMediaNotUsableException,
)
from booking.schemas.booking_schemas import (
    GuestMediaInput,
    GuestMediaResponse,
    UserReference,
)
from booking.types.enums import GuestMediaType, MediaStatus


def _has_id_proof(guest: GuestDetail) -> bool:
    """Whether the guest's ID proof type and number are recorded."""
    return guest.id_proof_type is not None and guest.id_proof_number is not None


def _ensure_media_fits_guest(
    *,
    guest: GuestDetail,
    media_type: GuestMediaType,
    organization_media: OrganizationMediaMapping,
) -> None:
    """Check that an organization's file can be the guest's photo, ID front or ID back.

    Raises
    ------
    GuestMediaNotUsableException
        If the guest can't have this media type (ID images need ID proof
        details) or the file was uploaded for another category.
    """
    if media_type not in booking_rules_service.allowed_guest_media_types(has_id_proof=_has_id_proof(guest)):
        raise GuestMediaNotUsableException(message="ID images need the guest's ID proof details.")
    if organization_media.category != booking_rules_service.GUEST_MEDIA_CATEGORIES[media_type]:
        raise GuestMediaNotUsableException(message="The file was uploaded for another purpose.")


def _link(
    *,
    session: Session,
    guest: GuestDetail,
    media_type: GuestMediaType,
    organization_media: OrganizationMediaMapping,
    actor_id: int,
) -> None:
    """Stage a new current mapping for the guest and mark the organization's file as in use."""
    stage_guest_media(
        session=session,
        mapping=GuestMediaMapping(
            guest_id=guest.id,  # type: ignore[arg-type]
            media_id=organization_media.media_id,
            media_type=media_type,
            is_current=True,
            created_by=actor_id,  # type: ignore[call-arg]
            updated_by=actor_id,  # type: ignore[call-arg]
        ),
    )
    activate_media(session=session, mapping=organization_media, actor_id=actor_id)


def bind_check_in_media(
    *,
    session: Session,
    organization_id: int,
    guests: Sequence[GuestDetail],
    media_inputs: Sequence[GuestMediaInput],
    actor_id: int,
) -> None:
    """Validate the files sent with a check-in and stage them as the guests' media.

    Everything is checked before anything is staged: each file must be a
    pending upload of the booking's organization, of the right category, for
    a guest of the booking, and every guest must get the files they need (a
    photo, plus the ID front when they have ID proof details).

    Parameters
    ----------
    session : Session
        Active database session; the caller commits.
    organization_id : int
        The booking's organization.
    guests : Sequence[GuestDetail]
        The booking's guests.
    media_inputs : Sequence[GuestMediaInput]
        The files sent with the check-in.
    actor_id : int
        Internal ID of the user checking the guests in.

    Raises
    ------
    BookingGuestNotInBookingException
        If a file is sent for a guest outside the booking.
    GuestMediaNotUsableException
        If a file is unknown, not pending, of another organization or
        category, sent twice, or two files are sent for the same slot.
    BookingCheckInMediaMissingException
        If a guest lacks a required file.
    """
    media_guids = [item.media_guid for item in media_inputs]
    slots = [(item.guest_guid, item.media_type) for item in media_inputs]
    if len(set(media_guids)) != len(media_guids) or len(set(slots)) != len(slots):
        raise GuestMediaNotUsableException(message="Each file and each guest's photo or ID image can be sent only once.")

    guests_by_guid = {guest.guid: guest for guest in guests}
    pending_media = get_pending_media(session=session, guids=media_guids, organization_id=organization_id)
    resolved: list[tuple[GuestDetail, GuestMediaType, OrganizationMediaMapping]] = []
    for item in media_inputs:
        guest = guests_by_guid.get(item.guest_guid)
        if guest is None:
            raise BookingGuestNotInBookingException()
        organization_media = pending_media.get(item.media_guid)
        if organization_media is None:
            raise GuestMediaNotUsableException()
        _ensure_media_fits_guest(guest=guest, media_type=item.media_type, organization_media=organization_media)
        resolved.append((guest, item.media_type, organization_media))

    sent_types: dict[UUID, set[GuestMediaType]] = {}
    for guest, media_type, _ in resolved:
        sent_types.setdefault(guest.guid, set()).add(media_type)  # type: ignore[arg-type]
    for guest in guests:
        required = booking_rules_service.required_guest_media_types(has_id_proof=_has_id_proof(guest))
        if not required <= sent_types.get(guest.guid, set()):  # type: ignore[arg-type]
            raise BookingCheckInMediaMissingException()

    for guest, media_type, organization_media in resolved:
        _link(
            session=session,
            guest=guest,
            media_type=media_type,
            organization_media=organization_media,
            actor_id=actor_id,
        )


def replace_guest_media_file(
    *,
    session: Session,
    organization_id: int,
    guest: GuestDetail,
    media_type: GuestMediaType,
    media_guid: UUID,
    actor_id: int,
) -> None:
    """Stage a newly uploaded file as the guest's photo, ID front or ID back.

    The previous file, if any, stays stored and is marked `replaced`.

    Parameters
    ----------
    session : Session
        Active database session; the caller commits.
    organization_id : int
        The booking's organization.
    guest : GuestDetail
        A guest of the booking.
    media_type : GuestMediaType
        Which of the guest's files to replace or add.
    media_guid : UUID
        The pending upload to use.
    actor_id : int
        Internal ID of the user making the change.

    Raises
    ------
    GuestMediaNotUsableException
        If the file is unknown, not pending, of another organization or
        category, or the guest can't have this media type.
    """
    organization_media = get_pending_media(session=session, guids=[media_guid], organization_id=organization_id).get(
        media_guid
    )
    if organization_media is None:
        raise GuestMediaNotUsableException()
    _ensure_media_fits_guest(guest=guest, media_type=media_type, organization_media=organization_media)

    current = get_current_guest_media(session=session, guest_id=guest.id, media_type=media_type)  # type: ignore[arg-type]
    if current is not None:
        current.is_current = False
        current.updated_by = actor_id
        stage_guest_media(session=session, mapping=current)
        retire_media(
            session=session,
            organization_id=organization_id,
            media=current.media,
            status=MediaStatus.REPLACED,
            actor_id=actor_id,
        )
        # Retire the old mapping first: only one current file per guest and type.
        session.flush()
    _link(
        session=session,
        guest=guest,
        media_type=media_type,
        organization_media=organization_media,
        actor_id=actor_id,
    )


def release_guest_media(
    *,
    session: Session,
    organization_id: int,
    guest_ids: Sequence[int],
    actor_id: int,
) -> None:
    """Stage the removal of guests' media links before the guests are deleted.

    The mappings are deleted (a guest row can't be deleted while mapped) and
    the organization's use of each file is marked `deleted` (see
    `retire_media`); the stored objects are kept.

    Parameters
    ----------
    session : Session
        Active database session; the caller commits.
    organization_id : int
        The booking's organization.
    guest_ids : Sequence[int]
        Internal IDs of the guests being removed.
    actor_id : int
        Internal ID of the user making the change.
    """
    for mapping in list_all_guest_media(session=session, guest_ids=guest_ids):
        retire_media(
            session=session,
            organization_id=organization_id,
            media=mapping.media,
            status=MediaStatus.DELETED,
            actor_id=actor_id,
        )
        delete_guest_media(session=session, mapping=mapping)
    session.flush()


def get_guest_media_responses(*, session: Session, guest_ids: Sequence[int]) -> dict[int, list[GuestMediaResponse]]:
    """Build the current photo and ID images of several guests for API responses.

    Parameters
    ----------
    session : Session
        Active database session.
    guest_ids : Sequence[int]
        Internal IDs of the guests.

    Returns
    -------
    dict[int, list[GuestMediaResponse]]
        Each guest's current media (photo, ID front, ID back order), keyed
        by guest ID; guests without media are absent.
    """
    order = list(GuestMediaType)
    responses: dict[int, list[GuestMediaResponse]] = {}
    for guest_id, mappings in list_current_guest_media(session=session, guest_ids=guest_ids).items():
        responses[guest_id] = [
            _to_media_response(mapping) for mapping in sorted(mappings, key=lambda mapping: order.index(mapping.media_type))
        ]
    return responses


def _to_media_response(mapping: GuestMediaMapping) -> GuestMediaResponse:
    """Build one guest media item; never includes a storage key or URL."""
    media = mapping.media
    uploader = media.created_user
    return GuestMediaResponse(
        guid=media.guid,  # type: ignore[arg-type]
        media_type=mapping.media_type,
        original_file_name=media.original_file_name,
        content_type=media.content_type,
        size_bytes=media.size_bytes,
        uploaded_at=media.created_at,
        uploaded_by=(
            UserReference(guid=uploader.guid, first_name=uploader.first_name, last_name=uploader.last_name)  # type: ignore[arg-type]
            if uploader is not None
            else None
        ),
    )


__all__ = [
    "bind_check_in_media",
    "get_guest_media_responses",
    "release_guest_media",
    "replace_guest_media_file",
]

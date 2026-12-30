"""
Media library: stores files (guest photos, ID images, ...) and serves them
only to authorized staff of the file's organization.

The module is independent of bookings: other features upload files here,
then link them to their own records (for example `guest_media_mappings`)
with `get_pending_media`, `activate_media` and `retire_media`.

Files are never exposed by URL. Clients read them through the authorized
media content endpoint, which streams them (`open_media_content`).
"""

import hashlib
import logging
import uuid
from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from sqlmodel import Session

from booking.api.repositories.media_repository import (
    add_media,
    get_media_by_guid,
    get_media_by_guids,
    stage_media,
)
from booking.api.services import media_rules
from booking.api.services.organization_service import (
    get_active_organization_or_raise,
    get_member_active_organization_id,
)
from booking.database.models.media_library import MediaLibrary
from booking.exceptions.definitions.media_exceptions import (
    MediaNotFoundException,
    MediaOrganizationRequiredException,
)
from booking.schemas.media_schemas import MediaUploadResponse
from booking.schemas.organization_schemas import OrganizationScopedActor
from booking.storage.general import get_file_storage
from booking.storage.utils import ChunkIterator
from booking.types.enums import MediaCategory, MediaSource, MediaStatus

log = logging.getLogger(__name__)

# Statuses whose files can be read: in use, or kept as history after a replacement.
_READABLE_STATUSES = (MediaStatus.ACTIVE, MediaStatus.REPLACED)


def _resolve_upload_organization(
    *,
    session: Session,
    actor: OrganizationScopedActor,
    organization_guid: UUID | None,
) -> tuple[int, UUID]:
    """Decide which organization an uploaded file belongs to.

    Owners and managers upload to their active organization; admins must
    choose one.

    Returns
    -------
    tuple[int, UUID]
        Internal ID and GUID of the organization.

    Raises
    ------
    MediaOrganizationRequiredException
        If an admin does not choose an organization.
    OrganizationNotFoundException
        If an admin chooses a missing or inactive organization.
    """
    if not actor.is_admin:
        assert actor.active_organization is not None
        return actor.active_organization.id, actor.active_organization.guid
    if organization_guid is None:
        raise MediaOrganizationRequiredException()
    organization = get_active_organization_or_raise(session=session, guid=organization_guid)
    return organization.id, organization.guid  # type: ignore[return-value]


def upload_media(
    *,
    session: Session,
    actor: OrganizationScopedActor,
    content: bytes,
    uploaded_name: str | None,
    category: MediaCategory,
    source: MediaSource,
    organization_guid: UUID | None,
) -> MediaUploadResponse:
    """Validate and store an uploaded file as `pending` media.

    The type is detected from the content, never from the name or the
    declared content type. The file is stored under its media GUID; if the
    database insert fails, the stored file is removed again.

    Parameters
    ----------
    session : Session
        Active database session.
    actor : OrganizationScopedActor
        The uploading admin, owner or manager.
    content : bytes
        The file content (the route reads at most one byte over the limit).
    uploaded_name : str | None
        File name sent by the browser.
    category : MediaCategory
        What the file is for; decides the allowed types.
    source : MediaSource
        Camera capture or file upload.
    organization_guid : UUID | None
        Organization chosen by an admin; ignored for owners and managers.

    Returns
    -------
    MediaUploadResponse
        The new media's public details.

    Raises
    ------
    MediaFileEmptyException, MediaFileTooLargeException, MediaFileTypeNotAllowedException
        If the content is empty, too large or of a type the category does not allow.
    MediaOrganizationRequiredException, OrganizationNotFoundException
        If an admin does not choose a valid organization.
    StorageOperationException, StorageUnavailableException
        If the file storage fails.
    """
    media_rules.ensure_valid_size(len(content))
    file_type = media_rules.resolve_file_type(category=category, content=content)
    organization_id, organization_guid = _resolve_upload_organization(
        session=session, actor=actor, organization_guid=organization_guid
    )

    media_guid = uuid.uuid4()
    storage_key = media_rules.build_storage_key(
        organization_guid=organization_guid, media_guid=media_guid, file_type=file_type
    )
    storage = get_file_storage()
    storage.upload(storage_key, content, content_type=file_type.content_type)

    media = MediaLibrary(
        guid=media_guid,
        organization_id=organization_id,
        storage_key=storage_key,
        original_file_name=media_rules.build_original_file_name(
            uploaded_name=uploaded_name, category=category, source=source, file_type=file_type
        ),
        file_extension=file_type.extension,
        content_type=file_type.content_type,
        size_bytes=len(content),
        checksum_sha256=hashlib.sha256(content).hexdigest(),
        category=category,
        source=source,
        status=MediaStatus.PENDING,
        created_by=actor.user_id,  # type: ignore[call-arg]
        updated_by=actor.user_id,  # type: ignore[call-arg]
    )
    try:
        media = add_media(session=session, media=media)
    except Exception:
        session.rollback()
        storage.delete(storage_key)
        raise

    log.info("Media uploaded guid=%s category=%s source=%s", media.guid, category.value, source.value)
    return MediaUploadResponse.model_validate(media, from_attributes=True)


def get_readable_media(*, session: Session, actor: OrganizationScopedActor, guid: UUID) -> MediaLibrary:
    """Fetch a media file the actor may read.

    Admins read any organization's files; owners and managers only their
    active organization's. Pending and deleted files are never readable.

    Raises
    ------
    MediaNotFoundException
        If the media does not exist, is not readable in its status, or
        belongs to another organization.
    """
    media = get_media_by_guid(session=session, guid=guid)
    if media is None or media.status not in _READABLE_STATUSES:
        raise MediaNotFoundException()
    if not actor.is_admin and media.organization_id != get_member_active_organization_id(actor):
        raise MediaNotFoundException()
    log.info("Media read guid=%s actor_id=%s", media.guid, actor.user_id)
    return media


def open_media_content(media: MediaLibrary) -> ChunkIterator:
    """Open a stored media file for streaming.

    Raises
    ------
    StoredFileNotFoundException
        If the stored object is missing.
    StorageOperationException, StorageUnavailableException
        If the file storage fails.
    """
    return get_file_storage().stream(media.storage_key)


def get_pending_media(
    *,
    session: Session,
    guids: Sequence[UUID],
    organization_id: int,
) -> dict[UUID, MediaLibrary]:
    """Fetch pending media of an organization, for a feature about to link it.

    Parameters
    ----------
    session : Session
        Active database session.
    guids : Sequence[UUID]
        GUIDs sent by the client.
    organization_id : int
        Organization the files must belong to.

    Returns
    -------
    dict[UUID, MediaLibrary]
        The pending media of the organization, keyed by GUID. Unknown,
        already used and other organizations' GUIDs are absent.
    """
    found = get_media_by_guids(session=session, guids=guids)
    return {
        guid: media
        for guid, media in found.items()
        if media.status == MediaStatus.PENDING and media.organization_id == organization_id
    }


def activate_media(*, session: Session, media: MediaLibrary, actor_id: int) -> None:
    """Stage a pending media file as in use (`active`); the caller commits."""
    media.status = MediaStatus.ACTIVE
    media.updated_by = actor_id
    stage_media(session=session, media=media)


def retire_media(*, session: Session, media: MediaLibrary, status: MediaStatus, actor_id: int) -> None:
    """Stage a media file as `replaced` or soft-`deleted`; the caller commits.

    The stored object is kept in both cases.

    Raises
    ------
    ValueError
        If `status` is not `replaced` or `deleted`.
    """
    if status not in (MediaStatus.REPLACED, MediaStatus.DELETED):
        raise ValueError(f"Media can't be retired as {status}.")
    media.status = status
    media.updated_by = actor_id
    if status == MediaStatus.DELETED:
        media.deleted_at = datetime.now(UTC)
        media.deleted_by = actor_id
    stage_media(session=session, media=media)


__all__ = [
    "activate_media",
    "get_pending_media",
    "get_readable_media",
    "open_media_content",
    "retire_media",
    "upload_media",
]

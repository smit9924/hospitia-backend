"""
Organization websites: a working draft edited in the website builder, and
the published versions visitors see.

Each website has one draft, overwritten on every save, and a history of
published versions. Publishing copies the draft into a new version and
archives the previous one; restoring copies an earlier version back into
the draft. Content (GrapesJS project data, HTML and CSS) is stored as one
JSON file per version under the organization's domain-name folder
(see `website_rules.build_version_storage_key`); rows hold the metadata.

Owners and managers manage the website of their active organization;
admins manage any organization's website (`resolve_website_scope`).
"""

import hashlib
import logging
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from booking.api.repositories.domain_name_repository import get_organization_domain_name
from booking.api.repositories.organization_repository import (
    get_organization_by_guid,
    user_display_name,
)
from booking.api.repositories.room_repository import count_active_rooms_by_room_type
from booking.api.repositories.room_type_repository import (
    get_active_amenities_by_room_type_id,
    list_active_room_types_of_organization,
)
from booking.api.repositories.website_repository import (
    get_next_version_number,
    get_version_by_guid,
    get_version_by_status,
    get_website_by_organization_id,
    list_published_history,
    list_websites_for_admin,
    stage,
)
from booking.api.services import website_rules
from booking.api.services.domain_name_rules import build_site_url
from booking.api.services.organization_service import get_active_organization_or_raise
from booking.database.models.domain_name import DomainName
from booking.database.models.organization import Organization
from booking.database.models.website import Website
from booking.database.models.website_asset import WebsiteAsset
from booking.database.models.website_version import WebsiteVersion
from booking.exceptions.definitions.not_found_exceptions import (
    OrganizationNotFoundException,
)
from booking.exceptions.definitions.website_exceptions import (
    OrganizationSubdomainMissingException,
    WebsiteAlreadyExistsException,
    WebsiteDraftConflictException,
    WebsiteNotFoundException,
    WebsiteNothingToPublishException,
    WebsiteOrganizationRequiredException,
    WebsiteVersionNotFoundException,
)
from booking.schemas.organization_schemas import (
    OrganizationReference,
    OrganizationScopedActor,
)
from booking.schemas.website_schemas import (
    WebsiteAddress,
    WebsiteAssetUploadResponse,
    WebsiteContent,
    WebsiteCreateRequest,
    WebsiteDraftResponse,
    WebsiteDraftSaveRequest,
    WebsiteDraftSaveResponse,
    WebsiteDraftSummary,
    WebsiteListItem,
    WebsiteListQueryParams,
    WebsiteListResponse,
    WebsiteLiveData,
    WebsiteOrganizationData,
    WebsiteOverviewResponse,
    WebsiteRoomTypeData,
    WebsiteVersionResponse,
    WebsiteVersionSummary,
)
from booking.storage.general import get_file_storage
from booking.storage.utils import sanitize_download_name
from booking.types.enums import WebsiteStatus, WebsiteVersionStatus

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class WebsiteScope:
    """
    The organization a website request acts on, with its domain name.

    Attributes
    ----------
    organization : Organization
        The organization whose website is managed.
    domain_name : DomainName
        Its domain name; the website's address and storage folder.
    """

    organization: Organization
    domain_name: DomainName

    @property
    def organization_id(self) -> int:
        assert self.organization.id is not None
        return self.organization.id


def resolve_website_scope(
    *,
    session: Session,
    actor: OrganizationScopedActor,
    organization_guid: UUID | None,
) -> WebsiteScope:
    """Decide whose website a request manages.

    Owners and managers always act on their active organization (a sent
    `organization_guid` is ignored); admins must choose an organization.

    Raises
    ------
    WebsiteOrganizationRequiredException
        If an admin does not choose an organization.
    OrganizationNotFoundException
        If the organization is missing or inactive.
    OrganizationSubdomainMissingException
        If the organization has no domain name (created before domain names existed).
    """
    if actor.is_admin:
        if organization_guid is None:
            raise WebsiteOrganizationRequiredException()
        organization = get_active_organization_or_raise(session=session, guid=organization_guid)
    else:
        assert actor.active_organization is not None
        found = get_organization_by_guid(session=session, guid=actor.active_organization.guid)
        if found is None or not found.is_active:
            raise OrganizationNotFoundException()
        organization = found
    assert organization.id is not None

    domain_name = get_organization_domain_name(session=session, organization_id=organization.id)
    if domain_name is None:
        raise OrganizationSubdomainMissingException()
    return WebsiteScope(organization=organization, domain_name=domain_name)


def _get_website_or_raise(*, session: Session, scope: WebsiteScope, for_update: bool = False) -> Website:
    """The scope's website, raising when it has not been created yet."""
    website = get_website_by_organization_id(
        session=session, organization_id=scope.organization_id, for_update=for_update
    )
    if website is None or website.id is None:
        raise WebsiteNotFoundException()
    return website


def _get_draft(*, session: Session, website: Website) -> WebsiteVersion:
    """The website's draft, which always exists once the website does."""
    assert website.id is not None
    draft = get_version_by_status(session=session, website_id=website.id, status=WebsiteVersionStatus.DRAFT)
    if draft is None:
        raise RuntimeError(f"Website {website.guid} has no draft.")
    return draft


def _read_content(version: WebsiteVersion) -> WebsiteContent:
    """Load a version's stored content.

    Raises
    ------
    StoredFileNotFoundException, StorageOperationException, StorageUnavailableException
        If the file storage fails or the file is missing.
    """
    return website_rules.parse_content(get_file_storage().get_bytes(version.storage_key))


def _to_version_summary(version: WebsiteVersion) -> WebsiteVersionSummary:
    assert version.guid is not None and version.version_number is not None and version.published_at is not None
    return WebsiteVersionSummary(
        guid=version.guid,
        version_number=version.version_number,
        status=version.status,
        published_at=version.published_at,
        published_by_display_name=user_display_name(version.published_user),
    )


def _prepare_content(content: WebsiteContent) -> bytes:
    """Check page content and build its stored JSON.

    Raises
    ------
    WebsiteContentNotAllowedException
        If the page contains scripts or other active markup.
    WebsiteContentTooLargeException
        If the content is too large.
    """
    website_rules.ensure_safe_content(html=content.html, css=content.css)
    return website_rules.serialize_content(project_data=content.project_data, html=content.html, css=content.css)


def get_website_overview(*, session: Session, scope: WebsiteScope) -> WebsiteOverviewResponse:
    """The website's address, draft, live version and published history."""
    organization = scope.organization
    assert organization.guid is not None
    overview = WebsiteOverviewResponse(
        organization=OrganizationReference(guid=organization.guid, name=organization.name),
        subdomain=scope.domain_name.name,
        website_url=build_site_url(scope.domain_name.name),
        has_website=False,
        has_unpublished_changes=False,
        draft=None,
        published=None,
        history=[],
    )
    website = get_website_by_organization_id(session=session, organization_id=scope.organization_id)
    if website is None or website.id is None:
        return overview

    draft = _get_draft(session=session, website=website)
    assert draft.guid is not None
    history = [_to_version_summary(version) for version in list_published_history(session=session, website_id=website.id)]
    overview.has_website = True
    overview.has_unpublished_changes = website.has_unpublished_changes
    overview.draft = WebsiteDraftSummary(
        guid=draft.guid,
        revision=draft.revision,
        updated_at=draft.updated_at,
        updated_by_display_name=user_display_name(draft.updated_user),
    )
    overview.published = next((item for item in history if item.status == WebsiteVersionStatus.PUBLISHED), None)
    overview.history = history
    return overview


def create_website(
    *,
    session: Session,
    scope: WebsiteScope,
    payload: WebsiteCreateRequest,
    actor_user_id: int,
) -> WebsiteOverviewResponse:
    """Create the organization's website with its first draft.

    Raises
    ------
    WebsiteAlreadyExistsException
        If the organization already has a website.
    WebsiteContentNotAllowedException, WebsiteContentTooLargeException
        If the content can't be saved.
    StorageOperationException, StorageUnavailableException
        If the file storage fails.
    """
    if get_website_by_organization_id(session=session, organization_id=scope.organization_id) is not None:
        raise WebsiteAlreadyExistsException()
    content = _prepare_content(payload)
    assert scope.domain_name.guid is not None

    draft_guid = uuid.uuid4()
    storage_key = website_rules.build_version_storage_key(
        domain_name_guid=scope.domain_name.guid, version_guid=draft_guid
    )
    storage = get_file_storage()
    storage.upload(storage_key, content, content_type=website_rules.WEBSITE_CONTENT_TYPE)
    try:
        website = Website(
            organization_id=scope.organization_id,
            has_unpublished_changes=True,
            created_by=actor_user_id,  # type: ignore[call-arg]
            updated_by=actor_user_id,  # type: ignore[call-arg]
        )
        stage(session=session, row=website)
        assert website.id is not None
        stage(
            session=session,
            row=WebsiteVersion(
                guid=draft_guid,
                website_id=website.id,
                status=WebsiteVersionStatus.DRAFT,
                revision=1,
                storage_key=storage_key,
                content_size=len(content),
                created_by=actor_user_id,  # type: ignore[call-arg]
                updated_by=actor_user_id,  # type: ignore[call-arg]
            ),
        )
        session.commit()
    except IntegrityError as error:
        # A concurrent request created the website first.
        session.rollback()
        storage.delete(storage_key)
        raise WebsiteAlreadyExistsException() from error
    except Exception:
        session.rollback()
        storage.delete(storage_key)
        raise

    log.info("Website created guid=%s organization_id=%s actor_id=%s", website.guid, scope.organization_id, actor_user_id)
    return get_website_overview(session=session, scope=scope)


def get_website_draft(*, session: Session, scope: WebsiteScope) -> WebsiteDraftResponse:
    """The draft's content, revision and last save.

    Raises
    ------
    WebsiteNotFoundException
        If the website has not been created yet.
    """
    draft = _get_draft(session=session, website=_get_website_or_raise(session=session, scope=scope))
    content = _read_content(draft)
    assert draft.guid is not None
    return WebsiteDraftResponse(
        guid=draft.guid,
        revision=draft.revision,
        updated_at=draft.updated_at,
        updated_by_display_name=user_display_name(draft.updated_user),
        project_data=content.project_data,
        html=content.html,
        css=content.css,
    )


def save_website_draft(
    *,
    session: Session,
    scope: WebsiteScope,
    payload: WebsiteDraftSaveRequest,
    actor_user_id: int,
) -> WebsiteDraftSaveResponse:
    """Overwrite the draft with new content.

    The website row is locked while saving, so two saves of the same
    website never interleave; a save from an outdated revision is refused.

    Raises
    ------
    WebsiteNotFoundException
        If the website has not been created yet.
    WebsiteDraftConflictException
        If someone saved the draft after `base_revision`.
    WebsiteContentNotAllowedException, WebsiteContentTooLargeException
        If the content can't be saved.
    """
    content = _prepare_content(payload)
    website = _get_website_or_raise(session=session, scope=scope, for_update=True)
    draft = _get_draft(session=session, website=website)
    if draft.revision != payload.base_revision:
        session.rollback()
        raise WebsiteDraftConflictException()

    get_file_storage().upload(
        draft.storage_key, content, content_type=website_rules.WEBSITE_CONTENT_TYPE, overwrite=True
    )
    draft.revision += 1
    draft.content_size = len(content)
    draft.updated_by = actor_user_id
    draft.updated_at = datetime.now(UTC)
    website.has_unpublished_changes = True
    website.updated_by = actor_user_id
    stage(session=session, row=draft)
    stage(session=session, row=website)
    session.commit()
    session.refresh(draft)
    return WebsiteDraftSaveResponse(revision=draft.revision, updated_at=draft.updated_at)


def publish_website(*, session: Session, scope: WebsiteScope, actor_user_id: int) -> WebsiteOverviewResponse:
    """Publish the draft as a new version; the previous live version is archived.

    Raises
    ------
    WebsiteNotFoundException
        If the website has not been created yet.
    WebsiteNothingToPublishException
        If the draft did not change since the last publish.
    StoredFileNotFoundException, StorageOperationException, StorageUnavailableException
        If the file storage fails.
    """
    website = _get_website_or_raise(session=session, scope=scope, for_update=True)
    assert website.id is not None and scope.domain_name.guid is not None
    if not website.has_unpublished_changes:
        session.rollback()
        raise WebsiteNothingToPublishException()
    draft = _get_draft(session=session, website=website)

    version_guid = uuid.uuid4()
    storage_key = website_rules.build_version_storage_key(
        domain_name_guid=scope.domain_name.guid, version_guid=version_guid
    )
    storage = get_file_storage()
    storage.copy(draft.storage_key, storage_key)
    try:
        previous = get_version_by_status(
            session=session, website_id=website.id, status=WebsiteVersionStatus.PUBLISHED
        )
        if previous is not None:
            previous.status = WebsiteVersionStatus.ARCHIVED
            previous.updated_by = actor_user_id
            # Flushed first: only one published version may exist at a time.
            stage(session=session, row=previous)

        now = datetime.now(UTC)
        version = WebsiteVersion(
            guid=version_guid,
            website_id=website.id,
            status=WebsiteVersionStatus.PUBLISHED,
            version_number=get_next_version_number(session=session, website_id=website.id),
            revision=draft.revision,
            storage_key=storage_key,
            content_size=draft.content_size,
            published_at=now,
            published_by=actor_user_id,
            created_by=actor_user_id,  # type: ignore[call-arg]
            updated_by=actor_user_id,  # type: ignore[call-arg]
        )
        stage(session=session, row=version)
        website.has_unpublished_changes = False
        website.updated_by = actor_user_id
        stage(session=session, row=website)
        session.commit()
    except Exception:
        session.rollback()
        storage.delete(storage_key)
        raise

    log.info(
        "Website published website_guid=%s version_guid=%s version_number=%s actor_id=%s",
        website.guid,
        version_guid,
        version.version_number,
        actor_user_id,
    )
    return get_website_overview(session=session, scope=scope)


def get_website_version(*, session: Session, scope: WebsiteScope, guid: UUID) -> WebsiteVersionResponse:
    """A version's content (the draft or a published one), for preview.

    Raises
    ------
    WebsiteNotFoundException
        If the website has not been created yet.
    WebsiteVersionNotFoundException
        If the version does not belong to the website.
    """
    website = _get_website_or_raise(session=session, scope=scope)
    assert website.id is not None
    version = get_version_by_guid(session=session, website_id=website.id, guid=guid)
    if version is None or version.guid is None:
        raise WebsiteVersionNotFoundException()
    content = _read_content(version)
    return WebsiteVersionResponse(
        guid=version.guid,
        status=version.status,
        version_number=version.version_number,
        project_data=content.project_data,
        html=content.html,
        css=content.css,
    )


def restore_website_version(
    *,
    session: Session,
    scope: WebsiteScope,
    guid: UUID,
    actor_user_id: int,
) -> WebsiteDraftSaveResponse:
    """Replace the draft with a published or archived version. Nothing is published.

    Raises
    ------
    WebsiteNotFoundException
        If the website has not been created yet.
    WebsiteVersionNotFoundException
        If the version does not belong to the website or is the draft itself.
    """
    website = _get_website_or_raise(session=session, scope=scope, for_update=True)
    assert website.id is not None
    version = get_version_by_guid(session=session, website_id=website.id, guid=guid)
    if version is None or version.status == WebsiteVersionStatus.DRAFT:
        session.rollback()
        raise WebsiteVersionNotFoundException()
    draft = _get_draft(session=session, website=website)

    get_file_storage().copy(version.storage_key, draft.storage_key, overwrite=True)
    draft.revision += 1
    draft.content_size = version.content_size
    draft.updated_by = actor_user_id
    draft.updated_at = datetime.now(UTC)
    # Restoring the live version makes the draft equal to it again.
    website.has_unpublished_changes = version.status != WebsiteVersionStatus.PUBLISHED
    website.updated_by = actor_user_id
    stage(session=session, row=draft)
    stage(session=session, row=website)
    session.commit()
    session.refresh(draft)

    log.info(
        "Website version restored to draft website_guid=%s version_guid=%s actor_id=%s",
        website.guid,
        guid,
        actor_user_id,
    )
    return WebsiteDraftSaveResponse(revision=draft.revision, updated_at=draft.updated_at)


def upload_website_asset(
    *,
    session: Session,
    scope: WebsiteScope,
    content: bytes,
    uploaded_name: str | None,
    actor_user_id: int,
) -> WebsiteAssetUploadResponse:
    """Store an image for the website and return its public link.

    Raises
    ------
    WebsiteNotFoundException
        If the website has not been created yet.
    WebsiteAssetEmptyException, WebsiteAssetTooLargeException, WebsiteAssetTypeNotAllowedException
        If the file is empty, too large or not a JPEG, PNG or WebP image.
    StorageOperationException, StorageUnavailableException
        If the file storage fails.
    """
    website = _get_website_or_raise(session=session, scope=scope)
    assert website.id is not None and scope.domain_name.guid is not None
    file_type, asset_file_type = website_rules.resolve_asset_file_type(content)

    asset_guid = uuid.uuid4()
    storage_key = website_rules.build_asset_storage_key(
        domain_name_guid=scope.domain_name.guid, asset_guid=asset_guid, file_type=asset_file_type
    )
    storage = get_file_storage()
    storage.upload(storage_key, content, content_type=file_type.content_type)
    asset = WebsiteAsset(
        guid=asset_guid,
        website_id=website.id,
        original_file_name=sanitize_download_name(uploaded_name) or f"image.{asset_file_type.value}",
        file_extension=asset_file_type,
        content_type=file_type.content_type,
        size_bytes=len(content),
        checksum_sha256=hashlib.sha256(content).hexdigest(),
        storage_key=storage_key,
        created_by=actor_user_id,  # type: ignore[call-arg]
        updated_by=actor_user_id,  # type: ignore[call-arg]
    )
    try:
        stage(session=session, row=asset)
        session.commit()
    except Exception:
        session.rollback()
        storage.delete(storage_key)
        raise

    log.info("Website asset uploaded guid=%s website_guid=%s", asset_guid, website.guid)
    return WebsiteAssetUploadResponse(
        guid=asset_guid,
        url=website_rules.build_asset_url(subdomain=scope.domain_name.name, asset_guid=asset_guid),
    )


def build_live_data(*, session: Session, organization: Organization) -> WebsiteLiveData:
    """Current data for a page's live blocks: the organization and its active room types.

    Uses one query per data set (room types, amenities, room counts).
    """
    assert organization.id is not None
    room_types = list_active_room_types_of_organization(session=session, organization_id=organization.id)
    room_type_ids = [room_type.id for room_type in room_types if room_type.id is not None]
    amenities = get_active_amenities_by_room_type_id(session=session, room_type_ids=room_type_ids)
    room_counts = count_active_rooms_by_room_type(session=session, organization_id=organization.id)

    return WebsiteLiveData(
        organization=WebsiteOrganizationData(
            name=organization.name,
            description=organization.description,
            address=WebsiteAddress.model_validate(organization.address, from_attributes=True),
        ),
        room_types=[
            WebsiteRoomTypeData(
                guid=room_type.guid,  # type: ignore[arg-type]
                name=room_type.name,
                description=room_type.description,
                capacity=room_type.capacity,
                cost_per_night=room_type.cost_per_night,
                currency_code=room_type.currency_unit.currency_code,
                amenities=[amenity.name for amenity in amenities.get(room_type.id or 0, [])],
                active_room_count=room_counts.get(room_type.id or 0, 0),
            )
            for room_type in room_types
        ],
    )


def _website_status(website: Website | None, has_published: bool) -> WebsiteStatus:
    if website is None:
        return WebsiteStatus.NONE
    if not has_published:
        return WebsiteStatus.DRAFT_ONLY
    return WebsiteStatus.PUBLISHED_WITH_CHANGES if website.has_unpublished_changes else WebsiteStatus.PUBLISHED


def list_websites_as_admin(*, session: Session, query: WebsiteListQueryParams) -> WebsiteListResponse:
    """List active organizations with their web address and website state."""
    rows, total_count = list_websites_for_admin(session=session, query=query)
    return WebsiteListResponse(
        items=[
            WebsiteListItem(
                guid=organization.guid,  # type: ignore[arg-type]
                name=organization.name,
                is_active=organization.is_active,
                subdomain=domain_name.name if domain_name else None,
                website_url=build_site_url(domain_name.name) if domain_name else None,
                website_status=_website_status(website, has_published),
            )
            for organization, domain_name, website, has_published in rows
        ],
        total_count=total_count,
        page_number=query.page_number,
        page_size=query.page_size,
    )


__all__ = [
    "WebsiteScope",
    "build_live_data",
    "create_website",
    "get_website_draft",
    "get_website_overview",
    "get_website_version",
    "list_websites_as_admin",
    "publish_website",
    "resolve_website_scope",
    "restore_website_version",
    "save_website_draft",
    "upload_website_asset",
]

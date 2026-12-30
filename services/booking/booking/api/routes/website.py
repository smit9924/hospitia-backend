from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from fastapi.concurrency import run_in_threadpool

from booking.api.dependencies import (
    OrganizationScopedActorDep,
    RoleValidationDep,
    SessionDep,
)
from booking.api.services.website_service import (
    WebsiteScope,
    build_live_data,
    create_website,
    get_website_draft,
    get_website_overview,
    get_website_version,
    list_websites_as_admin,
    publish_website,
    resolve_website_scope,
    restore_website_version,
    save_website_draft,
    upload_website_asset,
)
from booking.doc.not_found_exceptions_doc import NOT_FOUND_EXCEPTIONS_DOC
from booking.doc.security_exceptions_doc import SECURITY_EXCEPTION_DOC
from booking.doc.validation_exception_doc import VALIDATION_EXCEPTION_DOC
from booking.doc.website_exceptions_doc import WEBSITE_EXCEPTIONS_DOC
from booking.schemas.auth_schemas import ParsedJWTPayload
from booking.schemas.organization_schemas import OrganizationScopedActor
from booking.schemas.website_schemas import (
    WebsiteAssetUploadResponse,
    WebsiteCreateRequest,
    WebsiteDraftResponse,
    WebsiteDraftSaveRequest,
    WebsiteDraftSaveResponse,
    WebsiteListQueryParams,
    WebsiteListResponse,
    WebsiteLiveData,
    WebsiteOverviewResponse,
    WebsiteVersionResponse,
    WebsiteVersionRestoreRequest,
)
from booking.types.constants import WEBSITE_ASSET_MAX_FILE_SIZE_BYTES
from booking.types.enums import UserType

_ADMIN_OWNER_MANAGER = [UserType.ADMIN, UserType.OWNER, UserType.MANAGER]
_ADMIN_ONLY = [UserType.ADMIN]

# Admins act on any organization; owners and managers are scoped to the
# active organization sent in the X-Active-Organization-Guid header.
_WebsiteActorDep = Annotated[OrganizationScopedActor, Depends(OrganizationScopedActorDep(_ADMIN_OWNER_MANAGER))]
# Organization chosen by an admin; ignored for owners and managers.
_OrganizationGuidQuery = Annotated[UUID | None, Query(alias="organizationGuid")]

router = APIRouter(tags=["website"])

_AUTH_RESPONSES = {
    **SECURITY_EXCEPTION_DOC["UserUnauthorizedException"],
    **SECURITY_EXCEPTION_DOC["InvalidTokenException"],
}

_SCOPE_RESPONSES = {
    **_AUTH_RESPONSES,
    **NOT_FOUND_EXCEPTIONS_DOC["UserNotFoundException"],
    **NOT_FOUND_EXCEPTIONS_DOC["OrganizationNotFoundException"],
    **VALIDATION_EXCEPTION_DOC["ActiveOrganizationRequiredException"],
    **SECURITY_EXCEPTION_DOC["ActiveOrganizationInvalidException"],
    **WEBSITE_EXCEPTIONS_DOC["WebsiteOrganizationRequiredException"],
    **WEBSITE_EXCEPTIONS_DOC["OrganizationSubdomainMissingException"],
}

_CONTENT_RESPONSES = {
    **WEBSITE_EXCEPTIONS_DOC["WebsiteContentNotAllowedException"],
    **WEBSITE_EXCEPTIONS_DOC["WebsiteContentTooLargeException"],
}


def _scope(session: SessionDep, actor: _WebsiteActorDep, organization_guid: _OrganizationGuidQuery = None) -> WebsiteScope:
    """Resolve whose website the request manages (see `resolve_website_scope`)."""
    return resolve_website_scope(session=session, actor=actor, organization_guid=organization_guid)


_ScopeDep = Annotated[WebsiteScope, Depends(_scope)]


@router.get("/list-for-admin", responses={**_AUTH_RESPONSES})
async def list_websites_admin_route(
    session: SessionDep,
    query: Annotated[WebsiteListQueryParams, Query()],
    _token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> WebsiteListResponse:
    """
    List active organizations with their web address and website state.
    """
    return list_websites_as_admin(session=session, query=query)


@router.get("", responses={**_SCOPE_RESPONSES})
async def get_website_overview_route(session: SessionDep, scope: _ScopeDep) -> WebsiteOverviewResponse:
    """
    The organization's web address, draft, live version and published
    history. `hasWebsite` is false until the website is created.
    """
    return get_website_overview(session=session, scope=scope)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={**_SCOPE_RESPONSES, **_CONTENT_RESPONSES, **WEBSITE_EXCEPTIONS_DOC["WebsiteAlreadyExistsException"]},
)
async def create_website_route(
    session: SessionDep,
    scope: _ScopeDep,
    actor: _WebsiteActorDep,
    payload: WebsiteCreateRequest,
) -> WebsiteOverviewResponse:
    """
    Create the organization's website with its first draft (a starter
    template). Nothing is published.
    """
    return await run_in_threadpool(
        create_website, session=session, scope=scope, payload=payload, actor_user_id=actor.user_id
    )


@router.get("/draft", responses={**_SCOPE_RESPONSES, **WEBSITE_EXCEPTIONS_DOC["WebsiteNotFoundException"]})
async def get_website_draft_route(session: SessionDep, scope: _ScopeDep) -> WebsiteDraftResponse:
    """
    The draft's content and revision, to open it in the website builder.
    """
    return await run_in_threadpool(get_website_draft, session=session, scope=scope)


@router.put(
    "/draft",
    responses={
        **_SCOPE_RESPONSES,
        **_CONTENT_RESPONSES,
        **WEBSITE_EXCEPTIONS_DOC["WebsiteNotFoundException"],
        **WEBSITE_EXCEPTIONS_DOC["WebsiteDraftConflictException"],
    },
)
async def save_website_draft_route(
    session: SessionDep,
    scope: _ScopeDep,
    actor: _WebsiteActorDep,
    payload: WebsiteDraftSaveRequest,
) -> WebsiteDraftSaveResponse:
    """
    Overwrite the draft. Refused when someone saved it after `baseRevision`.
    Visitors keep seeing the published version.
    """
    return await run_in_threadpool(
        save_website_draft, session=session, scope=scope, payload=payload, actor_user_id=actor.user_id
    )


@router.post(
    "/publish",
    responses={
        **_SCOPE_RESPONSES,
        **WEBSITE_EXCEPTIONS_DOC["WebsiteNotFoundException"],
        **WEBSITE_EXCEPTIONS_DOC["WebsiteNothingToPublishException"],
    },
)
async def publish_website_route(
    session: SessionDep,
    scope: _ScopeDep,
    actor: _WebsiteActorDep,
) -> WebsiteOverviewResponse:
    """
    Publish the draft as a new version. Visitors see it right away; the
    previous version is archived.
    """
    return await run_in_threadpool(publish_website, session=session, scope=scope, actor_user_id=actor.user_id)


@router.get(
    "/version",
    responses={
        **_SCOPE_RESPONSES,
        **WEBSITE_EXCEPTIONS_DOC["WebsiteNotFoundException"],
        **WEBSITE_EXCEPTIONS_DOC["WebsiteVersionNotFoundException"],
    },
)
async def get_website_version_route(
    session: SessionDep,
    scope: _ScopeDep,
    guid: Annotated[UUID, Query()],
) -> WebsiteVersionResponse:
    """
    A version's content (the draft or a published one), for preview.
    """
    return await run_in_threadpool(get_website_version, session=session, scope=scope, guid=guid)


@router.post(
    "/version/restore",
    responses={
        **_SCOPE_RESPONSES,
        **WEBSITE_EXCEPTIONS_DOC["WebsiteNotFoundException"],
        **WEBSITE_EXCEPTIONS_DOC["WebsiteVersionNotFoundException"],
    },
)
async def restore_website_version_route(
    session: SessionDep,
    scope: _ScopeDep,
    actor: _WebsiteActorDep,
    payload: WebsiteVersionRestoreRequest,
) -> WebsiteDraftSaveResponse:
    """
    Replace the draft with a published or archived version. Nothing is published.
    """
    return await run_in_threadpool(
        restore_website_version, session=session, scope=scope, guid=payload.guid, actor_user_id=actor.user_id
    )


@router.post(
    "/asset/upload",
    status_code=status.HTTP_201_CREATED,
    responses={
        **_SCOPE_RESPONSES,
        **WEBSITE_EXCEPTIONS_DOC["WebsiteNotFoundException"],
        **WEBSITE_EXCEPTIONS_DOC["WebsiteAssetEmptyException"],
        **WEBSITE_EXCEPTIONS_DOC["WebsiteAssetTooLargeException"],
        **WEBSITE_EXCEPTIONS_DOC["WebsiteAssetTypeNotAllowedException"],
    },
)
async def upload_website_asset_route(
    session: SessionDep,
    scope: _ScopeDep,
    actor: _WebsiteActorDep,
    file: Annotated[UploadFile, File()],
) -> WebsiteAssetUploadResponse:
    """
    Store a JPEG, PNG or WebP image for the website and return its public
    link. The type is detected from the content.
    """
    # Read one byte past the limit, so an oversized file is refused without
    # reading all of it.
    content = await file.read(WEBSITE_ASSET_MAX_FILE_SIZE_BYTES + 1)
    return await run_in_threadpool(
        upload_website_asset,
        session=session,
        scope=scope,
        content=content,
        uploaded_name=file.filename,
        actor_user_id=actor.user_id,
    )


@router.get("/live-data", responses={**_SCOPE_RESPONSES})
async def get_website_live_data_route(session: SessionDep, scope: _ScopeDep) -> WebsiteLiveData:
    """
    Current organization data for the live blocks, as visitors will see it.
    Used by the website builder and previews.
    """
    return build_live_data(session=session, organization=scope.organization)

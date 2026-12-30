from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse

from booking.api.dependencies import OrganizationScopedActorDep, SessionDep
from booking.api.services.media_service import (
    get_readable_media,
    open_media_content,
    upload_media,
)
from booking.doc.not_found_exceptions_doc import NOT_FOUND_EXCEPTIONS_DOC
from booking.doc.security_exceptions_doc import SECURITY_EXCEPTION_DOC
from booking.doc.validation_exception_doc import VALIDATION_EXCEPTION_DOC
from booking.schemas.media_schemas import MediaUploadResponse
from booking.schemas.organization_schemas import OrganizationScopedActor
from booking.storage.utils import build_attachment_content_disposition
from booking.types.constants import MEDIA_MAX_FILE_SIZE_BYTES
from booking.types.enums import MediaCategory, MediaSource, UserType

_ADMIN_OWNER_MANAGER = [UserType.ADMIN, UserType.OWNER, UserType.MANAGER]

# Admins act on any organization; owners and managers are scoped to the
# active organization sent in the X-Active-Organization-Guid header.
_MediaActorDep = Annotated[OrganizationScopedActor, Depends(OrganizationScopedActorDep(_ADMIN_OWNER_MANAGER))]

router = APIRouter(tags=["media"])

_AUTH_RESPONSES = {
    **SECURITY_EXCEPTION_DOC["UserUnauthorizedException"],
    **SECURITY_EXCEPTION_DOC["InvalidTokenException"],
    **NOT_FOUND_EXCEPTIONS_DOC["UserNotFoundException"],
    **VALIDATION_EXCEPTION_DOC["ActiveOrganizationRequiredException"],
    **SECURITY_EXCEPTION_DOC["ActiveOrganizationInvalidException"],
}

# Sensitive files must never be cached by the browser or a proxy.
_PRIVATE_FILE_HEADERS = {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
}


@router.post(
    "/upload",
    status_code=status.HTTP_201_CREATED,
    responses={
        **_AUTH_RESPONSES,
        **NOT_FOUND_EXCEPTIONS_DOC["OrganizationNotFoundException"],
        **VALIDATION_EXCEPTION_DOC["MediaFileEmptyException"],
        **VALIDATION_EXCEPTION_DOC["MediaFileTooLargeException"],
        **VALIDATION_EXCEPTION_DOC["MediaFileTypeNotAllowedException"],
        **VALIDATION_EXCEPTION_DOC["MediaOrganizationRequiredException"],
    },
)
async def upload_media_route(
    session: SessionDep,
    actor: _MediaActorDep,
    file: Annotated[UploadFile, File()],
    category: Annotated[MediaCategory, Form()],
    source: Annotated[MediaSource, Form()],
    organization_guid: Annotated[UUID | None, Form(alias="organizationGuid")] = None,
) -> MediaUploadResponse:
    """
    Store a file as pending media. It is shown nowhere until a feature links
    it to a record (e.g. a guest at check-in). The file type is detected
    from the content; admins choose the organization with `organizationGuid`.
    """
    # Read one byte past the limit, so an oversized file is refused without
    # reading all of it.
    content = await file.read(MEDIA_MAX_FILE_SIZE_BYTES + 1)
    return await run_in_threadpool(
        upload_media,
        session=session,
        actor=actor,
        content=content,
        uploaded_name=file.filename,
        category=category,
        source=source,
        organization_guid=organization_guid,
    )


@router.get(
    "/content",
    response_class=StreamingResponse,
    responses={**_AUTH_RESPONSES, **NOT_FOUND_EXCEPTIONS_DOC["MediaNotFoundException"]},
)
async def get_media_content_route(
    session: SessionDep,
    guid: Annotated[UUID, Query()],
    actor: _MediaActorDep,
    download: Annotated[bool, Query()] = False,
) -> StreamingResponse:
    """
    Stream a media file to an authorized admin, owner or manager of its
    organization. With `download=true` the browser saves it under its
    original name. Responses are never cached.
    """
    media = get_readable_media(session=session, actor=actor, guid=guid)
    chunks = await run_in_threadpool(open_media_content, media)
    disposition = build_attachment_content_disposition(media.original_file_name) if download else "inline"
    return StreamingResponse(
        chunks,
        media_type=media.content_type,
        headers={**_PRIVATE_FILE_HEADERS, "Content-Disposition": disposition},
    )

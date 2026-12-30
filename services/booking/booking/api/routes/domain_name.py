from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from booking.api.dependencies import RoleValidationDep, SessionDep
from booking.api.services.domain_name_service import (
    add_reserved_domain_name,
    ensure_domain_name_available,
    list_domain_names_as_admin,
    remove_reserved_domain_name,
)
from booking.api.services.organization_service import get_user_id_from_user_guid
from booking.doc.security_exceptions_doc import SECURITY_EXCEPTION_DOC
from booking.doc.website_exceptions_doc import WEBSITE_EXCEPTIONS_DOC
from booking.schemas.auth_schemas import ParsedJWTPayload
from booking.schemas.domain_name_schemas import (
    DomainNameListQueryParams,
    DomainNameListResponse,
    DomainNameResponse,
    ReservedDomainNameCreateRequest,
)
from booking.types.enums import UserType

# Only admins and owners create organizations (and so choose names).
_ADMIN_OWNER = [UserType.ADMIN, UserType.OWNER]
_ADMIN_ONLY = [UserType.ADMIN]

router = APIRouter(tags=["domain-name"])

_AUTH_RESPONSES = {
    **SECURITY_EXCEPTION_DOC["UserUnauthorizedException"],
    **SECURITY_EXCEPTION_DOC["InvalidTokenException"],
}

_UNAVAILABLE_RESPONSES = {
    **WEBSITE_EXCEPTIONS_DOC["DomainNameInvalidException"],
    **WEBSITE_EXCEPTIONS_DOC["DomainNameTakenException"],
    **WEBSITE_EXCEPTIONS_DOC["DomainNameReservedException"],
}


@router.get(
    "/check-availability",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**_AUTH_RESPONSES, **_UNAVAILABLE_RESPONSES},
)
async def check_domain_name_availability_route(
    session: SessionDep,
    name: Annotated[str, Query(max_length=100)],
    _token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_OWNER))],
) -> None:
    """
    Check whether a subdomain can be given to a new organization. Returns
    204 when it can; otherwise an error code says whether it is invalid,
    taken or reserved.
    """
    ensure_domain_name_available(session=session, name=name)


@router.get("/list", responses={**_AUTH_RESPONSES})
async def list_domain_names_route(
    session: SessionDep,
    query: Annotated[DomainNameListQueryParams, Query()],
    _token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> DomainNameListResponse:
    """
    List all domain names with the organization each is assigned to.
    Reserved names have no organization.
    """
    return list_domain_names_as_admin(session=session, query=query)


@router.post("/reserved", status_code=status.HTTP_201_CREATED, responses={**_AUTH_RESPONSES, **_UNAVAILABLE_RESPONSES})
async def add_reserved_domain_name_route(
    session: SessionDep,
    payload: ReservedDomainNameCreateRequest,
    token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> DomainNameResponse:
    """
    Reserve a name so no organization can use it.
    """
    actor_user_id = get_user_id_from_user_guid(session=session, guid=token.parsed_subject.user_guid)
    return add_reserved_domain_name(session=session, name=payload.name, actor_user_id=actor_user_id)


@router.delete(
    "/reserved",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        **_AUTH_RESPONSES,
        **WEBSITE_EXCEPTIONS_DOC["DomainNameNotFoundException"],
        **WEBSITE_EXCEPTIONS_DOC["DomainNameNotReservedException"],
        **WEBSITE_EXCEPTIONS_DOC["DomainNameAssignedException"],
    },
)
async def remove_reserved_domain_name_route(
    session: SessionDep,
    guid: Annotated[UUID, Query()],
    token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> None:
    """
    Remove a reservation so the name becomes available. Names assigned to
    organizations can't be removed.
    """
    actor_user_id = get_user_id_from_user_guid(session=session, guid=token.parsed_subject.user_guid)
    remove_reserved_domain_name(session=session, guid=guid, actor_user_id=actor_user_id)

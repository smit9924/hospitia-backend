from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from booking.api.dependencies import RoleValidationDep, SessionDep
from booking.api.services.country_service import (
    create_country,
    delete_country,
    get_country,
    list_countries,
    list_country_options,
    update_country,
)
from booking.api.services.organization_service import get_user_id_from_user_guid
from booking.doc.not_found_exceptions_doc import NOT_FOUND_EXCEPTIONS_DOC
from booking.doc.security_exceptions_doc import SECURITY_EXCEPTION_DOC
from booking.doc.validation_exception_doc import VALIDATION_EXCEPTION_DOC
from booking.schemas.auth_schemas import ParsedJWTPayload
from booking.schemas.country_schemas import (
    CountryCreateRequest,
    CountryDetailResponse,
    CountryListQueryParams,
    CountryListResponse,
    CountryOption,
    CountryResponse,
    CountryUpdateRequest,
)
from booking.types.enums import UserType

_ADMIN_ONLY = [UserType.ADMIN]
_ADMIN_OWNER_MANAGER = [UserType.ADMIN, UserType.OWNER, UserType.MANAGER]

router = APIRouter(tags=["country"])

_AUTH_RESPONSES = {
    **SECURITY_EXCEPTION_DOC["UserUnauthorizedException"],
    **SECURITY_EXCEPTION_DOC["InvalidTokenException"],
}


@router.post("/create", responses={**_AUTH_RESPONSES, **NOT_FOUND_EXCEPTIONS_DOC["UserNotFoundException"], **VALIDATION_EXCEPTION_DOC["CountryAlreadyExistsException"]})
async def create_country_route(
    session: SessionDep,
    payload: CountryCreateRequest,
    token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> CountryResponse:
    """
    Create a new country. Admin-only.
    """
    actor_user_id = get_user_id_from_user_guid(session=session, guid=token.parsed_subject.user_guid)
    return create_country(session=session, payload=payload, actor_user_id=actor_user_id)


@router.put("/update", responses={**_AUTH_RESPONSES, **NOT_FOUND_EXCEPTIONS_DOC["UserNotFoundException"], **NOT_FOUND_EXCEPTIONS_DOC["CountryNotFoundException"], **VALIDATION_EXCEPTION_DOC["CountryAlreadyExistsException"], **VALIDATION_EXCEPTION_DOC["CountryCodesLockedException"]})
async def update_country_route(
    session: SessionDep,
    payload: CountryUpdateRequest,
    token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> CountryResponse:
    """
    Update the country identified by `guid`. Admin-only.
    """
    actor_user_id = get_user_id_from_user_guid(session=session, guid=token.parsed_subject.user_guid)
    return update_country(session=session, payload=payload, actor_user_id=actor_user_id)


@router.delete("/delete", status_code=204, responses={**_AUTH_RESPONSES, **NOT_FOUND_EXCEPTIONS_DOC["UserNotFoundException"], **NOT_FOUND_EXCEPTIONS_DOC["CountryNotFoundException"], **VALIDATION_EXCEPTION_DOC["CountryInUseException"]})
async def delete_country_route(
    session: SessionDep,
    guid: Annotated[UUID, Query()],
    token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> None:
    """
    Soft-delete a country identified by `guid`. Rejected while a
    contact number uses it. Admin-only.
    """
    actor_user_id = get_user_id_from_user_guid(session=session, guid=token.parsed_subject.user_guid)
    delete_country(session=session, guid=guid, actor_user_id=actor_user_id)


@router.get("", responses={**_AUTH_RESPONSES})
async def list_countries_route(
    session: SessionDep,
    query: Annotated[CountryListQueryParams, Query()],
    _token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> CountryListResponse:
    """
    Return a paginated, sortable, searchable list of active countries. Admin-only.
    """
    return list_countries(session=session, query=query)


@router.get("/options", responses={**_AUTH_RESPONSES})
async def list_country_options_route(
    session: SessionDep,
    _token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_OWNER_MANAGER))],
) -> list[CountryOption]:
    """
    Return every active country, ordered by name, for country code
    drop-downs. Not paginated. Admin, Owner and Manager.
    """
    return list_country_options(session=session)


@router.get("/detail", responses={**_AUTH_RESPONSES, **NOT_FOUND_EXCEPTIONS_DOC["CountryNotFoundException"]})
async def get_country_route(
    session: SessionDep,
    guid: Annotated[UUID, Query()],
    _token: Annotated[ParsedJWTPayload, Depends(RoleValidationDep(_ADMIN_ONLY))],
) -> CountryDetailResponse:
    """
    Fetch a single active country by guid. Admin-only.
    """
    return get_country(session=session, guid=guid)

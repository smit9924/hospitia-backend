"""
Business rules for countries: the reference data behind contact numbers.

Admins manage the countries. While a contact number uses a country, the
country can't be deleted and its ISO and dial codes can't change, because
that would silently change the saved numbers. Its name and number lengths
stay editable; a new length applies only to numbers added or changed later.
"""

from collections.abc import Collection
from uuid import UUID

from sqlmodel import Session

from booking.api.repositories.country_repository import (
    create_country as create_country_repo,
)
from booking.api.repositories.country_repository import (
    get_active_country_by_guid,
    get_active_country_by_iso_code,
    is_country_used_by_contact_numbers,
    list_active_countries_sorted_by_name,
    list_countries_page,
    lock_active_countries_by_guids,
    soft_delete_country,
)
from booking.api.repositories.country_repository import (
    update_country as update_country_repo,
)
from booking.database.models.country import Country
from booking.exceptions.definitions.not_found_exceptions import (
    CountryNotFoundException,
)
from booking.exceptions.definitions.validation_exceptions import (
    ContactNumberInvalidLengthException,
    CountryAlreadyExistsException,
    CountryCodesLockedException,
    CountryInUseException,
)
from booking.schemas.country_schemas import (
    CountryCreateRequest,
    CountryDetailResponse,
    CountryListQueryParams,
    CountryListResponse,
    CountryOption,
    CountryResponse,
    CountryUpdateRequest,
)


def _get_active_country_or_raise(*, session: Session, guid: UUID, for_update: bool = False) -> Country:
    """Fetch an active country, optionally locking it.

    Raises
    ------
    CountryNotFoundException
        If no active country has this GUID.
    """
    country = get_active_country_by_guid(session=session, guid=guid, for_update=for_update)
    if country is None:
        raise CountryNotFoundException()
    return country


def _ensure_iso_code_is_free(*, session: Session, iso_code: str, country_id_being_updated: int | None) -> None:
    """Make sure no other active country uses the ISO code.

    Raises
    ------
    CountryAlreadyExistsException
        If another active country already uses it.
    """
    owner = get_active_country_by_iso_code(session=session, iso_code=iso_code)
    if owner is not None and owner.id != country_id_being_updated:
        raise CountryAlreadyExistsException()


def create_country(*, session: Session, payload: CountryCreateRequest, actor_user_id: int) -> CountryResponse:
    """Create a country.

    Parameters
    ----------
    session : Session
        Active database session.
    payload : CountryCreateRequest
        Validated country fields.
    actor_user_id : int
        Internal ID of the admin creating the country.

    Returns
    -------
    CountryResponse
        The created country.

    Raises
    ------
    CountryAlreadyExistsException
        If an active country already uses the ISO code.
    """
    _ensure_iso_code_is_free(session=session, iso_code=payload.iso_code, country_id_being_updated=None)
    country = create_country_repo(session=session, data=payload, actor_id=actor_user_id)
    return CountryResponse.model_validate(country, from_attributes=True)


def update_country(*, session: Session, payload: CountryUpdateRequest, actor_user_id: int) -> CountryResponse:
    """Update the country identified by `payload.guid`.

    When the number length changes, contact numbers already saved are kept, but
    the new length applies to them the next time their record is saved.

    Parameters
    ----------
    session : Session
        Active database session.
    payload : CountryUpdateRequest
        GUID of the country and its new field values.
    actor_user_id : int
        Internal ID of the admin updating the country.

    Returns
    -------
    CountryResponse
        The updated country.

    Raises
    ------
    CountryNotFoundException
        If `payload.guid` does not match an active country.
    CountryCodesLockedException
        If the ISO or dial code changes while a contact number uses the country.
    CountryAlreadyExistsException
        If another active country already uses the ISO code.
    """
    country = _get_active_country_or_raise(session=session, guid=payload.guid, for_update=True)
    codes_changed = payload.iso_code != country.iso_code or payload.dial_code != country.dial_code
    if codes_changed and is_country_used_by_contact_numbers(session=session, country_id=country.id):  # type: ignore[arg-type]
        raise CountryCodesLockedException()
    _ensure_iso_code_is_free(session=session, iso_code=payload.iso_code, country_id_being_updated=country.id)
    country = update_country_repo(session=session, country=country, data=payload, actor_id=actor_user_id)
    return CountryResponse.model_validate(country, from_attributes=True)


def get_country(*, session: Session, guid: UUID) -> CountryDetailResponse:
    """Return a single active country and whether contact numbers use it.

    Parameters
    ----------
    session : Session
        Active database session.
    guid : UUID
        Country GUID to look up.

    Returns
    -------
    CountryDetailResponse
        The country.

    Raises
    ------
    CountryNotFoundException
        If no active country has this GUID.
    """
    country = _get_active_country_or_raise(session=session, guid=guid)
    return CountryDetailResponse(
        **CountryResponse.model_validate(country, from_attributes=True).model_dump(),
        is_in_use=is_country_used_by_contact_numbers(session=session, country_id=country.id),  # type: ignore[arg-type]
    )


def delete_country(*, session: Session, guid: UUID, actor_user_id: int) -> None:
    """Soft-delete a country that no contact number uses.

    Parameters
    ----------
    session : Session
        Active database session.
    guid : UUID
        Country GUID to delete.
    actor_user_id : int
        Internal ID of the admin performing the deletion.

    Raises
    ------
    CountryNotFoundException
        If no active country has this GUID.
    CountryInUseException
        If a contact number uses the country.
    """
    country = _get_active_country_or_raise(session=session, guid=guid, for_update=True)
    if is_country_used_by_contact_numbers(session=session, country_id=country.id):  # type: ignore[arg-type]
        raise CountryInUseException()
    soft_delete_country(session=session, country=country, actor_id=actor_user_id)


def list_countries(*, session: Session, query: CountryListQueryParams) -> CountryListResponse:
    """Return a paginated, sortable, searchable list of active countries.

    Parameters
    ----------
    session : Session
        Active database session.
    query : CountryListQueryParams
        Search, sorting and pagination options.

    Returns
    -------
    CountryListResponse
        The requested page of countries and the total matching count.
    """
    countries, total_count = list_countries_page(session=session, query=query)
    return CountryListResponse(
        items=[CountryResponse.model_validate(country, from_attributes=True) for country in countries],
        total_count=total_count,
        page_number=query.page_number,
        page_size=query.page_size,
    )


def list_country_options(*, session: Session) -> list[CountryOption]:
    """Return every active country in drop-down form, ordered by name.

    Parameters
    ----------
    session : Session
        Active database session.

    Returns
    -------
    list[CountryOption]
        Active countries ordered by name.
    """
    return [
        CountryOption.model_validate(country, from_attributes=True)
        for country in list_active_countries_sorted_by_name(session=session)
    ]


def lock_contact_number_countries(*, session: Session, guids: Collection[UUID]) -> dict[UUID, Country]:
    """Fetch the countries of contact numbers about to be saved, locked until the save commits.

    Parameters
    ----------
    session : Session
        Active database session.
    guids : Collection[UUID]
        GUIDs of the chosen countries.

    Returns
    -------
    dict[UUID, Country]
        Every requested country, by GUID.

    Raises
    ------
    CountryNotFoundException
        If one of the countries does not exist or was deleted.
    """
    countries = lock_active_countries_by_guids(session=session, guids=guids)
    if any(guid not in countries for guid in guids):
        raise CountryNotFoundException(message="The selected country is no longer available. Choose another country.")
    return countries


def ensure_contact_number_length(*, country: Country, number: str) -> None:
    """Check a contact number against its country's length rule.

    Parameters
    ----------
    country : Country
        The number's country.
    number : str
        Digits of the number, without the dial code.

    Raises
    ------
    ContactNumberInvalidLengthException
        If the number is too short or too long for the country. The message
        never contains the number, which is personal data.
    """
    minimum, maximum = country.contact_number_min_digits, country.contact_number_max_digits
    if minimum <= len(number) <= maximum:
        return
    digits = f"{minimum}" if minimum == maximum else f"{minimum} to {maximum}"
    raise ContactNumberInvalidLengthException(message=f"Contact numbers for {country.name} must have {digits} digits.")

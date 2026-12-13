from collections.abc import Collection
from uuid import UUID

from sqlalchemy import Integer, cast
from sqlmodel import Session, col, func, or_, select

from booking.database.models.contact_number import ContactNumber
from booking.database.models.country import Country
from booking.schemas.country_schemas import (
    CountryCreateRequest,
    CountryListQueryParams,
)

_SORT_COLUMNS = {
    "name": col(Country.name),
    "isoCode": col(Country.iso_code),
    # Dial codes are text; sort them as numbers (1, 7, 20, 91, 211).
    "dialCode": cast(col(Country.dial_code), Integer),
    "createdAt": col(Country.created_at),
    "updatedAt": col(Country.updated_at),
}


def get_active_country_by_guid(*, session: Session, guid: UUID, for_update: bool = False) -> Country | None:
    """Fetch an active country by its public identifier.

    Parameters
    ----------
    session : Session
        Active database session.
    guid : UUID
        Country GUID to look up.
    for_update : bool
        Lock the row until the transaction ends, so no contact number can
        start using the country while it is being changed or deleted.

    Returns
    -------
    Country | None
        Matching active country, or ``None`` if it does not exist or was deleted.
    """
    statement = select(Country).where(Country.guid == guid, Country.is_active == True)  # noqa: E712
    if for_update:
        statement = statement.with_for_update().execution_options(populate_existing=True)
    return session.exec(statement).first()


def get_active_country_by_iso_code(*, session: Session, iso_code: str) -> Country | None:
    """Fetch the active country that uses an ISO 3166-1 alpha-2 code.

    Parameters
    ----------
    session : Session
        Active database session.
    iso_code : str
        Uppercase ISO code (e.g. "IN").

    Returns
    -------
    Country | None
        Matching active country, or ``None`` if the code is free.
    """
    return session.exec(
        select(Country).where(Country.iso_code == iso_code, Country.is_active == True)  # noqa: E712
    ).first()


def lock_active_countries_by_guids(*, session: Session, guids: Collection[UUID]) -> dict[UUID, Country]:
    """Fetch active countries and hold a shared lock on them until the transaction ends.

    The lock keeps the countries from being changed or deleted while contact
    numbers that use them are checked and saved. Saves don't block each other.

    Parameters
    ----------
    session : Session
        Active database session.
    guids : Collection[UUID]
        Country GUIDs to look up.

    Returns
    -------
    dict[UUID, Country]
        The active countries found, by GUID.
    """
    if not guids:
        return {}
    countries = session.exec(
        select(Country)
        .where(col(Country.guid).in_(guids), Country.is_active == True)  # noqa: E712
        .order_by(col(Country.id))
        .with_for_update(read=True)
        .execution_options(populate_existing=True)
    ).all()
    return {country.guid: country for country in countries}  # type: ignore[misc]


def is_country_used_by_contact_numbers(*, session: Session, country_id: int) -> bool:
    """Check whether any contact number uses a country.

    Parameters
    ----------
    session : Session
        Active database session.
    country_id : int
        Internal ID of the country.

    Returns
    -------
    bool
        Whether at least one contact number references the country.
    """
    return session.exec(select(ContactNumber.id).where(ContactNumber.country_id == country_id).limit(1)).first() is not None


def create_country(*, session: Session, data: CountryCreateRequest, actor_id: int) -> Country:
    """Create and commit a country.

    Parameters
    ----------
    session : Session
        Active database session.
    data : CountryCreateRequest
        Validated country fields.
    actor_id : int
        Internal ID of the user creating the country.

    Returns
    -------
    Country
        Newly created and refreshed country.
    """
    country = Country(
        iso_code=data.iso_code,
        name=data.name,
        dial_code=data.dial_code,
        contact_number_min_digits=data.contact_number_min_digits,
        contact_number_max_digits=data.contact_number_max_digits,
        # Pylance does not recognize inherited properties from AuditMixin.
        created_by=actor_id,  # type: ignore[call-arg]
        updated_by=actor_id,  # type: ignore[call-arg]
    )
    session.add(country)
    session.commit()
    session.refresh(country)
    return country


def update_country(*, session: Session, country: Country, data: CountryCreateRequest, actor_id: int) -> Country:
    """Update and commit a country.

    Parameters
    ----------
    session : Session
        Active database session.
    country : Country
        Country to update.
    data : CountryCreateRequest
        Replacement values.
    actor_id : int
        Internal ID of the user performing the update.

    Returns
    -------
    Country
        Updated and refreshed country.
    """
    country.iso_code = data.iso_code
    country.name = data.name
    country.dial_code = data.dial_code
    country.contact_number_min_digits = data.contact_number_min_digits
    country.contact_number_max_digits = data.contact_number_max_digits
    country.updated_by = actor_id
    session.add(country)
    session.commit()
    session.refresh(country)
    return country


def soft_delete_country(*, session: Session, country: Country, actor_id: int) -> None:
    """Soft-delete a country by marking it inactive, and commit.

    Parameters
    ----------
    session : Session
        Active database session.
    country : Country
        Country to deactivate.
    actor_id : int
        Internal ID of the user performing the deletion.
    """
    country.is_active = False
    country.updated_by = actor_id
    session.add(country)
    session.commit()


def list_active_countries_sorted_by_name(*, session: Session) -> list[Country]:
    """List every active country ordered by name, for drop-downs (not paginated).

    Parameters
    ----------
    session : Session
        Active database session.

    Returns
    -------
    list[Country]
        Active countries ordered by name.
    """
    return list(
        session.exec(
            select(Country)
            .where(Country.is_active == True)  # noqa: E712
            .order_by(col(Country.name), col(Country.iso_code))
        ).all()
    )


def list_countries_page(*, session: Session, query: CountryListQueryParams) -> tuple[list[Country], int]:
    """List active countries with search, sorting and pagination.

    Parameters
    ----------
    session : Session
        Active database session.
    query : CountryListQueryParams
        Search, sorting and pagination options.

    Returns
    -------
    tuple[list[Country], int]
        The page of countries and the total matching count.
    """
    filters = [col(Country.is_active).is_(True)]
    search_term = (query.search_term or "").strip()
    if search_term:
        matches = [
            col(Country.name).icontains(search_term, autoescape=True),
            col(Country.iso_code).icontains(search_term, autoescape=True),
        ]
        # Dial codes are stored without "+".
        dial_code_term = search_term.removeprefix("+")
        if dial_code_term:
            matches.append(col(Country.dial_code).contains(dial_code_term, autoescape=True))
        filters.append(or_(*matches))

    sort_column = _SORT_COLUMNS[query.sort_by]
    statement = (
        select(Country)
        .where(*filters)
        # Secondary order by ISO code keeps pages stable for shared dial codes.
        .order_by(sort_column.desc() if query.sort_direction == "desc" else sort_column.asc(), col(Country.iso_code))
        .offset((query.page_number - 1) * query.page_size)
        .limit(query.page_size)
    )
    total_count = session.exec(select(func.count(col(Country.id))).where(*filters)).one()
    return list(session.exec(statement).all()), total_count

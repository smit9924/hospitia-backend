from uuid import UUID

from sqlalchemy import func
from sqlmodel import Session, col, select

from booking.database.models.domain_name import DomainName
from booking.database.models.organization import Organization
from booking.database.models.organization_domain_name_mapping import (
    OrganizationDomainNameMapping,
)
from booking.schemas.domain_name_schemas import (
    DomainNameListItem,
    DomainNameListQueryParams,
    DomainNameListResponse,
)
from booking.schemas.organization_schemas import OrganizationReference

_SORT_COLUMNS = {
    "name": DomainName.name,
    "createdAt": DomainName.created_at,
}


def get_domain_name_by_name(*, session: Session, name: str) -> DomainName | None:
    """Fetch a domain name by its (normalized) label."""
    return session.exec(select(DomainName).where(DomainName.name == name)).first()


def get_domain_name_by_guid(*, session: Session, guid: UUID) -> DomainName | None:
    """Fetch a domain name by its GUID."""
    return session.exec(select(DomainName).where(DomainName.guid == guid)).first()


def is_domain_name_assigned(*, session: Session, domain_name_id: int) -> bool:
    """Whether an organization uses the domain name."""
    statement = select(OrganizationDomainNameMapping.id).where(
        OrganizationDomainNameMapping.domain_name_id == domain_name_id
    )
    return session.exec(statement).first() is not None


def get_organization_domain_name(*, session: Session, organization_id: int) -> DomainName | None:
    """The domain name assigned to an organization, or None if it has none."""
    statement = (
        select(DomainName)
        .join(OrganizationDomainNameMapping, OrganizationDomainNameMapping.domain_name_id == DomainName.id)  # pyright: ignore[reportArgumentType]
        .where(OrganizationDomainNameMapping.organization_id == organization_id)
    )
    return session.exec(statement).first()


def get_organization_by_domain_name(*, session: Session, name: str) -> Organization | None:
    """The organization a domain name is assigned to, whatever its active state."""
    statement = (
        select(Organization)
        .join(OrganizationDomainNameMapping, OrganizationDomainNameMapping.organization_id == Organization.id)  # pyright: ignore[reportArgumentType]
        .join(DomainName, DomainName.id == OrganizationDomainNameMapping.domain_name_id)  # pyright: ignore[reportArgumentType]
        .where(DomainName.name == name)
    )
    return session.exec(statement).first()


def stage_domain_name(*, session: Session, domain_name: DomainName) -> DomainName:
    """Add a domain name to the session and flush it, without committing.

    Raises
    ------
    IntegrityError
        If the name already exists.
    """
    session.add(domain_name)
    session.flush()
    return domain_name


def stage_organization_domain_name_mapping(
    *, session: Session, mapping: OrganizationDomainNameMapping
) -> OrganizationDomainNameMapping:
    """Add an organization's domain-name mapping and flush it, without committing.

    Raises
    ------
    IntegrityError
        If the organization or the name is already mapped.
    """
    session.add(mapping)
    session.flush()
    return mapping


def delete_domain_name(*, session: Session, domain_name: DomainName) -> None:
    """Delete a domain name and commit."""
    session.delete(domain_name)
    session.commit()


def list_domain_names(*, session: Session, query: DomainNameListQueryParams) -> DomainNameListResponse:
    """List domain names with the organization each is assigned to.

    Parameters
    ----------
    session : Session
        Active database session.
    query : DomainNameListQueryParams
        Search (on the name or the organization's name), reserved filter,
        sorting and pagination.

    Returns
    -------
    DomainNameListResponse
        One page of domain names and the total matching count.
    """
    statement = (
        select(DomainName, Organization)
        .outerjoin(OrganizationDomainNameMapping, OrganizationDomainNameMapping.domain_name_id == DomainName.id)  # pyright: ignore[reportArgumentType]
        .outerjoin(Organization, Organization.id == OrganizationDomainNameMapping.organization_id)  # pyright: ignore[reportArgumentType]
    )
    if query.search_term:
        pattern = f"%{query.search_term.strip()}%"
        statement = statement.where(
            col(DomainName.name).ilike(pattern) | col(Organization.name).ilike(pattern)
        )
    if query.is_reserved is not None:
        statement = statement.where(DomainName.is_reserved == query.is_reserved)

    count_statement = select(func.count()).select_from(statement.subquery())
    sort_column = col(_SORT_COLUMNS[query.sort_by])
    statement = (
        statement.order_by(sort_column.desc() if query.sort_direction == "desc" else sort_column.asc(), col(DomainName.id))
        .offset((query.page_number - 1) * query.page_size)
        .limit(query.page_size)
    )

    total_count = session.exec(count_statement).one()
    items = [
        DomainNameListItem(
            guid=domain_name.guid,
            name=domain_name.name,
            is_reserved=domain_name.is_reserved,
            organization=(
                OrganizationReference(guid=organization.guid, name=organization.name) if organization else None
            ),
        )
        for domain_name, organization in session.exec(statement).all()
    ]
    return DomainNameListResponse(
        items=items, total_count=total_count, page_number=query.page_number, page_size=query.page_size
    )

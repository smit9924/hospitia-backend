from uuid import UUID

from sqlalchemy import exists, func
from sqlmodel import Session, col, select

from booking.database.models.domain_name import DomainName
from booking.database.models.organization import Organization
from booking.database.models.organization_domain_name_mapping import (
    OrganizationDomainNameMapping,
)
from booking.database.models.website import Website
from booking.database.models.website_asset import WebsiteAsset
from booking.database.models.website_version import WebsiteVersion
from booking.schemas.website_schemas import WebsiteListQueryParams
from booking.types.enums import WebsiteVersionStatus

_SORT_COLUMNS = {
    "name": Organization.name,
    "createdAt": Organization.created_at,
}

# Row of the admin website listing: organization, its domain name (if any),
# its website (if any) and whether a version is published.
WebsiteListRow = tuple[Organization, DomainName | None, Website | None, bool]


def get_website_by_organization_id(
    *, session: Session, organization_id: int, for_update: bool = False
) -> Website | None:
    """Fetch an organization's website.

    Parameters
    ----------
    session : Session
        Active database session.
    organization_id : int
        Internal ID of the organization.
    for_update : bool
        Lock the row until the transaction ends, so concurrent saves and
        publishes of the same website run one after another.
    """
    statement = select(Website).where(Website.organization_id == organization_id)
    if for_update:
        statement = statement.with_for_update()
    return session.exec(statement).first()


def get_version_by_status(
    *, session: Session, website_id: int, status: WebsiteVersionStatus
) -> WebsiteVersion | None:
    """The website's draft or published version (each is unique per website)."""
    statement = select(WebsiteVersion).where(
        WebsiteVersion.website_id == website_id, WebsiteVersion.status == status
    )
    return session.exec(statement).first()


def get_version_by_guid(*, session: Session, website_id: int, guid: UUID) -> WebsiteVersion | None:
    """A version of the website by GUID; None if it belongs to another website."""
    statement = select(WebsiteVersion).where(WebsiteVersion.website_id == website_id, WebsiteVersion.guid == guid)
    return session.exec(statement).first()


def list_published_history(*, session: Session, website_id: int) -> list[WebsiteVersion]:
    """The website's published and archived versions, newest first."""
    statement = (
        select(WebsiteVersion)
        .where(
            WebsiteVersion.website_id == website_id,
            WebsiteVersion.status != WebsiteVersionStatus.DRAFT,
        )
        .order_by(col(WebsiteVersion.version_number).desc())
    )
    return list(session.exec(statement).all())


def get_next_version_number(*, session: Session, website_id: int) -> int:
    """The number the next published version gets (1 for the first)."""
    statement = select(func.max(WebsiteVersion.version_number)).where(WebsiteVersion.website_id == website_id)
    return (session.exec(statement).one() or 0) + 1


def stage(*, session: Session, row: Website | WebsiteVersion | WebsiteAsset) -> None:
    """Add a row to the session and flush it, without committing (the caller commits)."""
    session.add(row)
    session.flush()


def get_website_asset(*, session: Session, website_id: int, guid: UUID) -> WebsiteAsset | None:
    """An image of the website by GUID."""
    statement = select(WebsiteAsset).where(WebsiteAsset.website_id == website_id, WebsiteAsset.guid == guid)
    return session.exec(statement).first()


def list_websites_for_admin(
    *, session: Session, query: WebsiteListQueryParams
) -> tuple[list[WebsiteListRow], int]:
    """List active organizations with their domain name and website state.

    Returns
    -------
    tuple[list[WebsiteListRow], int]
        One page of rows and the total matching count.
    """
    has_published = exists().where(
        WebsiteVersion.website_id == Website.id,
        WebsiteVersion.status == WebsiteVersionStatus.PUBLISHED,
    )
    statement = (
        select(Organization, DomainName, Website, has_published)
        .outerjoin(OrganizationDomainNameMapping, OrganizationDomainNameMapping.organization_id == Organization.id)  # pyright: ignore[reportArgumentType]
        .outerjoin(DomainName, DomainName.id == OrganizationDomainNameMapping.domain_name_id)  # pyright: ignore[reportArgumentType]
        .outerjoin(Website, Website.organization_id == Organization.id)  # pyright: ignore[reportArgumentType]
        .where(Organization.is_active == True)  # noqa: E712
    )
    if query.search_term:
        pattern = f"%{query.search_term.strip()}%"
        statement = statement.where(col(Organization.name).ilike(pattern) | col(DomainName.name).ilike(pattern))

    count_statement = select(func.count()).select_from(statement.subquery())
    sort_column = col(_SORT_COLUMNS[query.sort_by])
    statement = (
        statement.order_by(
            sort_column.desc() if query.sort_direction == "desc" else sort_column.asc(), col(Organization.id)
        )
        .offset((query.page_number - 1) * query.page_size)
        .limit(query.page_size)
    )
    total_count = session.exec(count_statement).one()
    rows = [
        (organization, domain_name, website, bool(published))
        for organization, domain_name, website, published in session.exec(statement).all()
    ]
    return rows, total_count

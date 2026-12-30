"""
Domain names: the permanent subdomain of each organization's website and
the names the platform reserves.

An organization gets its name when it is created
(`assign_domain_name_to_organization`, called inside the organization's
create transaction) and keeps it forever. Admins reserve and release
names that no organization may use.
"""

import logging
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from booking.api.repositories.domain_name_repository import (
    delete_domain_name,
    get_domain_name_by_guid,
    get_domain_name_by_name,
    get_organization_domain_name,
    is_domain_name_assigned,
    list_domain_names,
    stage_domain_name,
    stage_organization_domain_name_mapping,
)
from booking.api.services import domain_name_rules
from booking.database.models.domain_name import DomainName
from booking.database.models.organization_domain_name_mapping import (
    OrganizationDomainNameMapping,
)
from booking.exceptions.definitions.domain_name_exceptions import (
    DomainNameAssignedException,
    DomainNameNotFoundException,
    DomainNameNotReservedException,
    DomainNameRequiredException,
    DomainNameReservedException,
    DomainNameTakenException,
)
from booking.schemas.domain_name_schemas import (
    DomainNameListQueryParams,
    DomainNameListResponse,
    DomainNameResponse,
)

log = logging.getLogger(__name__)


def ensure_domain_name_available(*, session: Session, name: str) -> str:
    """Check that a subdomain is valid and nobody uses or reserves it.

    Reserved names are unavailable to everyone, admins included.

    Returns
    -------
    str
        The normalized name.

    Raises
    ------
    DomainNameInvalidException
        If the name breaks the naming rules.
    DomainNameReservedException
        If the platform reserves the name.
    DomainNameTakenException
        If the name already exists (assigned to an organization).
    """
    normalized = domain_name_rules.ensure_valid_domain_name(name)
    existing = get_domain_name_by_name(session=session, name=normalized)
    if existing is not None:
        if existing.is_reserved:
            raise DomainNameReservedException()
        raise DomainNameTakenException()
    return normalized


def assign_domain_name_to_organization(
    *,
    session: Session,
    organization_id: int,
    name: str | None,
    actor_user_id: int,
) -> DomainName:
    """Create an organization's domain name and its mapping, without committing.

    Call it inside the organization's create transaction, so the
    organization never exists without its name. A name taken by a
    concurrent request is reported as taken, not as a server error.

    Raises
    ------
    DomainNameRequiredException
        If no name is given.
    DomainNameInvalidException, DomainNameReservedException, DomainNameTakenException
        If the name can't be used (see `ensure_domain_name_available`).
    """
    if name is None or not name.strip():
        raise DomainNameRequiredException()
    normalized = ensure_domain_name_available(session=session, name=name)

    domain_name = DomainName(
        name=normalized,
        is_reserved=False,
        created_by=actor_user_id,  # type: ignore[call-arg]
        updated_by=actor_user_id,  # type: ignore[call-arg]
    )
    try:
        stage_domain_name(session=session, domain_name=domain_name)
        assert domain_name.id is not None
        stage_organization_domain_name_mapping(
            session=session,
            mapping=OrganizationDomainNameMapping(
                organization_id=organization_id,
                domain_name_id=domain_name.id,
                created_by=actor_user_id,  # type: ignore[call-arg]
                updated_by=actor_user_id,  # type: ignore[call-arg]
            ),
        )
    except IntegrityError as error:
        # Another request created the same name after our check.
        session.rollback()
        raise DomainNameTakenException() from error
    return domain_name


def get_organization_subdomain(*, session: Session, organization_id: int) -> str | None:
    """The subdomain of an organization, or None for organizations created before domain names existed."""
    domain_name = get_organization_domain_name(session=session, organization_id=organization_id)
    return domain_name.name if domain_name else None


def list_domain_names_as_admin(*, session: Session, query: DomainNameListQueryParams) -> DomainNameListResponse:
    """List all domain names with the organizations they are assigned to."""
    return list_domain_names(session=session, query=query)


def add_reserved_domain_name(*, session: Session, name: str, actor_user_id: int) -> DomainNameResponse:
    """Reserve a name so no organization can use it.

    Raises
    ------
    DomainNameInvalidException, DomainNameReservedException, DomainNameTakenException
        If the name is invalid, already reserved or already assigned.
    """
    normalized = ensure_domain_name_available(session=session, name=name)
    domain_name = DomainName(
        name=normalized,
        is_reserved=True,
        created_by=actor_user_id,  # type: ignore[call-arg]
        updated_by=actor_user_id,  # type: ignore[call-arg]
    )
    try:
        stage_domain_name(session=session, domain_name=domain_name)
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise DomainNameTakenException() from error
    session.refresh(domain_name)
    log.info("Domain name reserved guid=%s name=%s actor_id=%s", domain_name.guid, normalized, actor_user_id)
    return DomainNameResponse.model_validate(domain_name, from_attributes=True)


def remove_reserved_domain_name(*, session: Session, guid: UUID, actor_user_id: int) -> None:
    """Release a reserved name, making it available again.

    Raises
    ------
    DomainNameNotFoundException
        If no domain name has this GUID.
    DomainNameNotReservedException
        If the name is not reserved (organization names are never removed).
    DomainNameAssignedException
        If the reserved name is assigned to an organization.
    """
    domain_name = get_domain_name_by_guid(session=session, guid=guid)
    if domain_name is None or domain_name.id is None:
        raise DomainNameNotFoundException()
    if not domain_name.is_reserved:
        raise DomainNameNotReservedException()
    if is_domain_name_assigned(session=session, domain_name_id=domain_name.id):
        raise DomainNameAssignedException()
    delete_domain_name(session=session, domain_name=domain_name)
    log.info("Domain name reservation removed guid=%s name=%s actor_id=%s", guid, domain_name.name, actor_user_id)

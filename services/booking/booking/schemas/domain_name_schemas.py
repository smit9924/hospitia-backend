from typing import Literal
from uuid import UUID

from pydantic import Field

from booking.types.constants import DOMAIN_NAME_MAX_LENGTH

from .base_schemas import BaseSchema
from .organization_schemas import OrganizationReference


class DomainNameListQueryParams(BaseSchema):
    """
    Query parameters of the admin domain-name listing.
    """

    search_term: str | None = None
    is_reserved: bool | None = None
    page_size: int = Field(default=10, ge=1, le=100)
    sort_by: Literal["name", "createdAt"] = "name"
    sort_direction: Literal["asc", "desc"] = "asc"
    page_number: int = Field(default=1, ge=1)


class DomainNameListItem(BaseSchema):
    """
    A domain name in the admin listing. `organization` is the organization
    it is assigned to, or None (reserved names are never assigned).
    """

    guid: UUID
    name: str
    is_reserved: bool
    organization: OrganizationReference | None


class DomainNameListResponse(BaseSchema):
    items: list[DomainNameListItem]
    total_count: int
    page_number: int
    page_size: int


class ReservedDomainNameCreateRequest(BaseSchema):
    """
    Reserve a name so no organization can use it. Admin-only.
    """

    name: str = Field(min_length=1, max_length=DOMAIN_NAME_MAX_LENGTH * 2)


class DomainNameResponse(BaseSchema):
    guid: UUID
    name: str
    is_reserved: bool

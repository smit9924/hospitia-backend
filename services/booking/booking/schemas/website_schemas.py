from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import Field

from booking.types.enums import WebsiteStatus, WebsiteVersionStatus

from .base_schemas import BaseSchema
from .organization_schemas import OrganizationReference

# Page HTML and CSS are limited in total by `WEBSITE_CONTENT_MAX_BYTES`;
# these per-field limits only stop absurd requests before that check.
_FIELD_MAX_LENGTH = 4 * 1024 * 1024


class WebsiteContent(BaseSchema):
    """
    Content of a website version: the GrapesJS project (to reopen it in the
    editor) and the exported HTML and CSS (to show it). Live blocks are
    placeholders in the HTML, filled with current data when shown.
    """

    project_data: dict[str, Any]
    html: str = Field(max_length=_FIELD_MAX_LENGTH)
    css: str = Field(max_length=_FIELD_MAX_LENGTH)


class WebsiteCreateRequest(WebsiteContent):
    """Create the organization's website with its first draft (usually a starter template)."""


class WebsiteDraftSaveRequest(WebsiteContent):
    """
    Save the draft. `base_revision` is the draft revision the editor loaded;
    the save is refused when someone saved since.
    """

    base_revision: int = Field(ge=1)


class WebsiteVersionRestoreRequest(BaseSchema):
    """Copy a published or archived version into the draft."""

    guid: UUID


class WebsiteDraftSaveResponse(BaseSchema):
    revision: int
    updated_at: datetime


class WebsiteDraftResponse(WebsiteContent):
    guid: UUID
    revision: int
    updated_at: datetime
    updated_by_display_name: str | None


class WebsiteVersionSummary(BaseSchema):
    """A published or archived version in the website's history."""

    guid: UUID
    version_number: int
    status: WebsiteVersionStatus
    published_at: datetime
    published_by_display_name: str | None


class WebsiteDraftSummary(BaseSchema):
    guid: UUID
    revision: int
    updated_at: datetime
    updated_by_display_name: str | None


class WebsiteOverviewResponse(BaseSchema):
    """
    The organization's website at a glance. `has_website` is false (and the
    other website fields empty) until the website is created.
    """

    organization: OrganizationReference
    subdomain: str
    website_url: str
    has_website: bool
    has_unpublished_changes: bool
    draft: WebsiteDraftSummary | None
    published: WebsiteVersionSummary | None
    history: list[WebsiteVersionSummary]


class WebsiteVersionResponse(WebsiteContent):
    guid: UUID
    status: WebsiteVersionStatus
    version_number: int | None


class WebsiteAssetUploadResponse(BaseSchema):
    guid: UUID
    url: str


class WebsiteListQueryParams(BaseSchema):
    """Query parameters of the admin website listing."""

    search_term: str | None = None
    page_size: int = Field(default=10, ge=1, le=100)
    sort_by: Literal["name", "createdAt"] = "name"
    sort_direction: Literal["asc", "desc"] = "asc"
    page_number: int = Field(default=1, ge=1)


class WebsiteListItem(BaseSchema):
    """An organization in the admin website listing; `guid` is the organization's."""

    guid: UUID
    name: str
    is_active: bool
    subdomain: str | None
    website_url: str | None
    website_status: WebsiteStatus


class WebsiteListResponse(BaseSchema):
    items: list[WebsiteListItem]
    total_count: int
    page_number: int
    page_size: int


class WebsiteAddress(BaseSchema):
    address_line_1: str
    address_line_2: str | None
    landmark: str | None
    city: str
    state: str
    country: str
    postal_code: int


class WebsiteOrganizationData(BaseSchema):
    name: str
    description: str | None
    address: WebsiteAddress


class WebsiteRoomTypeData(BaseSchema):
    """An active room type shown by the website's live blocks."""

    guid: UUID
    name: str
    description: str | None
    capacity: int
    cost_per_night: Decimal
    currency_code: str
    amenities: list[str]
    active_room_count: int


class WebsiteLiveData(BaseSchema):
    """Current organization data that fills a page's live blocks."""

    organization: WebsiteOrganizationData
    room_types: list[WebsiteRoomTypeData]


class PublicWebsiteResponse(WebsiteLiveData):
    """A published website as a visitor sees it: its page and the data for its live blocks."""

    html: str
    css: str

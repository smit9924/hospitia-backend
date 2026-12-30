"""
Public organization websites, served without login to anyone who opens
`<subdomain>.<site suffix>`.

Only published content and current, public organization data (name,
address and active room types) are ever returned: never drafts, users,
bookings or guests.
"""

import logging
from uuid import UUID

from sqlmodel import Session

from booking.api.repositories.domain_name_repository import (
    get_domain_name_by_name,
    get_organization_by_domain_name,
)
from booking.api.repositories.website_repository import (
    get_version_by_status,
    get_website_asset,
    get_website_by_organization_id,
)
from booking.api.services import domain_name_rules, website_rules
from booking.api.services.website_service import build_live_data
from booking.database.models.organization import Organization
from booking.database.models.website import Website
from booking.database.models.website_asset import WebsiteAsset
from booking.exceptions.definitions.domain_name_exceptions import (
    DomainNameInvalidException,
)
from booking.exceptions.definitions.storage_exceptions import (
    StoredFileNotFoundException,
)
from booking.exceptions.definitions.website_exceptions import (
    PublicSiteAssetNotFoundException,
    PublicSiteNotFoundException,
    PublicSiteNotPublishedException,
)
from booking.schemas.website_schemas import PublicWebsiteResponse
from booking.storage.general import get_file_storage
from booking.storage.utils import ChunkIterator
from booking.types.enums import WebsiteVersionStatus

log = logging.getLogger(__name__)


def _find_site_organization(*, session: Session, subdomain: str) -> Organization:
    """The active organization a subdomain belongs to.

    Raises
    ------
    PublicSiteNotFoundException
        If the subdomain is invalid, unknown or reserved, or its
        organization is inactive.
    """
    try:
        name = domain_name_rules.ensure_valid_domain_name(subdomain)
    except DomainNameInvalidException as error:
        raise PublicSiteNotFoundException() from error
    domain_name = get_domain_name_by_name(session=session, name=name)
    if domain_name is None or domain_name.is_reserved:
        raise PublicSiteNotFoundException()
    organization = get_organization_by_domain_name(session=session, name=name)
    if organization is None or organization.id is None or not organization.is_active:
        raise PublicSiteNotFoundException()
    return organization


def _find_site_website(*, session: Session, organization: Organization) -> Website:
    """The organization's website, raising as not published when there is none."""
    assert organization.id is not None
    website = get_website_by_organization_id(session=session, organization_id=organization.id)
    if website is None or website.id is None:
        raise PublicSiteNotPublishedException()
    return website


def get_public_website(*, session: Session, subdomain: str) -> PublicWebsiteResponse:
    """The live published page of a subdomain with the data for its live blocks.

    Raises
    ------
    PublicSiteNotFoundException
        If no active organization has the subdomain.
    PublicSiteNotPublishedException
        If the organization has not published its website (or its file is missing).
    """
    organization = _find_site_organization(session=session, subdomain=subdomain)
    website = _find_site_website(session=session, organization=organization)
    assert website.id is not None
    published = get_version_by_status(
        session=session, website_id=website.id, status=WebsiteVersionStatus.PUBLISHED
    )
    if published is None:
        raise PublicSiteNotPublishedException()
    try:
        content = website_rules.parse_content(get_file_storage().get_bytes(published.storage_key))
    except StoredFileNotFoundException as error:
        log.error("Published website file is missing version_guid=%s", published.guid)
        raise PublicSiteNotPublishedException() from error

    live_data = build_live_data(session=session, organization=organization)
    return PublicWebsiteResponse(
        organization=live_data.organization,
        room_types=live_data.room_types,
        html=content.html,
        css=content.css,
    )


def get_public_website_asset(*, session: Session, subdomain: str, guid: UUID) -> WebsiteAsset:
    """An image of a public website.

    Raises
    ------
    PublicSiteAssetNotFoundException
        If the subdomain has no active website or the image is not one of its images.
    """
    try:
        organization = _find_site_organization(session=session, subdomain=subdomain)
        website = _find_site_website(session=session, organization=organization)
    except (PublicSiteNotFoundException, PublicSiteNotPublishedException) as error:
        raise PublicSiteAssetNotFoundException() from error
    assert website.id is not None
    asset = get_website_asset(session=session, website_id=website.id, guid=guid)
    if asset is None:
        raise PublicSiteAssetNotFoundException()
    return asset


def open_public_website_asset(asset: WebsiteAsset) -> ChunkIterator:
    """Open a website image for streaming.

    Raises
    ------
    StoredFileNotFoundException, StorageOperationException, StorageUnavailableException
        If the file storage fails or the file is missing.
    """
    return get_file_storage().stream(asset.storage_key)

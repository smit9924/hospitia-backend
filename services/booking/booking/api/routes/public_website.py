from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse

from booking.api.dependencies import SessionDep
from booking.api.services.public_website_service import (
    get_public_website,
    get_public_website_asset,
    open_public_website_asset,
)
from booking.doc.website_exceptions_doc import WEBSITE_EXCEPTIONS_DOC
from booking.schemas.website_schemas import PublicWebsiteResponse
from booking.types.constants import DOMAIN_NAME_MAX_LENGTH, WEBSITE_ASSET_CACHE_CONTROL

# Public, unauthenticated endpoints: they serve only published website
# content and public organization data.
router = APIRouter(tags=["public-website"])

_SubdomainQuery = Annotated[str, Query(min_length=1, max_length=DOMAIN_NAME_MAX_LENGTH * 2)]


@router.get(
    "",
    responses={
        **WEBSITE_EXCEPTIONS_DOC["PublicSiteNotFoundException"],
        **WEBSITE_EXCEPTIONS_DOC["PublicSiteNotPublishedException"],
    },
)
async def get_public_website_route(session: SessionDep, subdomain: _SubdomainQuery) -> PublicWebsiteResponse:
    """
    The published website of a subdomain, with current data (organization,
    address, active room types) for its live blocks. No login needed.
    """
    return await run_in_threadpool(get_public_website, session=session, subdomain=subdomain)


@router.get(
    "/asset",
    response_class=StreamingResponse,
    responses={**WEBSITE_EXCEPTIONS_DOC["PublicSiteAssetNotFoundException"]},
)
async def get_public_website_asset_route(
    session: SessionDep,
    subdomain: _SubdomainQuery,
    guid: Annotated[UUID, Query()],
) -> StreamingResponse:
    """
    An image of a website. Images never change under the same GUID, so
    responses may be cached for a year. No login needed.
    """
    asset = get_public_website_asset(session=session, subdomain=subdomain, guid=guid)
    chunks = await run_in_threadpool(open_public_website_asset, asset)
    return StreamingResponse(
        chunks,
        media_type=asset.content_type,
        headers={"Cache-Control": WEBSITE_ASSET_CACHE_CONTROL, "X-Content-Type-Options": "nosniff"},
    )

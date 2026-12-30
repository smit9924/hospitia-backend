from fastapi import Request, status
from fastapi.responses import JSONResponse

from booking.exceptions.definitions.website_exceptions import (
    OrganizationSubdomainMissingException,
    PublicSiteAssetNotFoundException,
    PublicSiteNotFoundException,
    PublicSiteNotPublishedException,
    WebsiteAlreadyExistsException,
    WebsiteAssetEmptyException,
    WebsiteAssetTooLargeException,
    WebsiteAssetTypeNotAllowedException,
    WebsiteContentNotAllowedException,
    WebsiteContentTooLargeException,
    WebsiteDraftConflictException,
    WebsiteNotFoundException,
    WebsiteNothingToPublishException,
    WebsiteOrganizationRequiredException,
    WebsiteVersionNotFoundException,
)
from booking.schemas.common_schemas import ApiErrorResponse


def organization_subdomain_missing_exception_handler(
    _request: Request,
    exc: OrganizationSubdomainMissingException,
) -> JSONResponse:
    """
    Handle organization subdomain missing exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a website action is used for an organization without a subdomain.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : OrganizationSubdomainMissingException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 409 Conflict response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=response.model_dump(),
    )


def website_not_found_exception_handler(
    _request: Request,
    exc: WebsiteNotFoundException,
) -> JSONResponse:
    """
    Handle website not found exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a website action is used before the website is created.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteNotFoundException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 404 Not Found response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=response.model_dump(),
    )


def website_already_exists_exception_handler(
    _request: Request,
    exc: WebsiteAlreadyExistsException,
) -> JSONResponse:
    """
    Handle website already exists exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a website is created for an organization that already has one.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteAlreadyExistsException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 409 Conflict response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=response.model_dump(),
    )


def website_draft_conflict_exception_handler(
    _request: Request,
    exc: WebsiteDraftConflictException,
) -> JSONResponse:
    """
    Handle website draft conflict exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a draft is saved from an outdated revision.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteDraftConflictException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 409 Conflict response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=response.model_dump(),
    )


def website_nothing_to_publish_exception_handler(
    _request: Request,
    exc: WebsiteNothingToPublishException,
) -> JSONResponse:
    """
    Handle website nothing to publish exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a website is published without changes since the last publish.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteNothingToPublishException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 409 Conflict response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=response.model_dump(),
    )


def website_version_not_found_exception_handler(
    _request: Request,
    exc: WebsiteVersionNotFoundException,
) -> JSONResponse:
    """
    Handle website version not found exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a version GUID does not belong to the website.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteVersionNotFoundException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 404 Not Found response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=response.model_dump(),
    )


def website_content_too_large_exception_handler(
    _request: Request,
    exc: WebsiteContentTooLargeException,
) -> JSONResponse:
    """
    Handle website content too large exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when saved website content is larger than `WEBSITE_CONTENT_MAX_BYTES`.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteContentTooLargeException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 413 Content Too Large response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        content=response.model_dump(),
    )


def website_content_not_allowed_exception_handler(
    _request: Request,
    exc: WebsiteContentNotAllowedException,
) -> JSONResponse:
    """
    Handle website content not allowed exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when saved website HTML contains scripts, `javascript:` URLs or inline event handlers.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteContentNotAllowedException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 400 Bad Request response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=response.model_dump(),
    )


def website_asset_type_not_allowed_exception_handler(
    _request: Request,
    exc: WebsiteAssetTypeNotAllowedException,
) -> JSONResponse:
    """
    Handle website asset type not allowed exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an uploaded website asset is not a JPEG, PNG or WebP image.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteAssetTypeNotAllowedException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 400 Bad Request response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=response.model_dump(),
    )


def website_asset_too_large_exception_handler(
    _request: Request,
    exc: WebsiteAssetTooLargeException,
) -> JSONResponse:
    """
    Handle website asset too large exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an uploaded website asset is larger than `WEBSITE_ASSET_MAX_FILE_SIZE_BYTES`.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteAssetTooLargeException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 413 Content Too Large response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        content=response.model_dump(),
    )


def website_asset_empty_exception_handler(
    _request: Request,
    exc: WebsiteAssetEmptyException,
) -> JSONResponse:
    """
    Handle website asset empty exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an uploaded website asset has no content.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteAssetEmptyException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 400 Bad Request response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=response.model_dump(),
    )


def public_site_not_found_exception_handler(
    _request: Request,
    exc: PublicSiteNotFoundException,
) -> JSONResponse:
    """
    Handle public site not found exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a public site is requested for an unknown or reserved subdomain or an inactive organization.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : PublicSiteNotFoundException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 404 Not Found response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=response.model_dump(),
    )


def public_site_not_published_exception_handler(
    _request: Request,
    exc: PublicSiteNotPublishedException,
) -> JSONResponse:
    """
    Handle public site not published exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a public site is requested for an organization without a published version.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : PublicSiteNotPublishedException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 404 Not Found response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=response.model_dump(),
    )


def public_site_asset_not_found_exception_handler(
    _request: Request,
    exc: PublicSiteAssetNotFoundException,
) -> JSONResponse:
    """
    Handle public site asset not found exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a public website asset does not exist for the subdomain.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : PublicSiteAssetNotFoundException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 404 Not Found response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=response.model_dump(),
    )


def website_organization_required_exception_handler(
    _request: Request,
    exc: WebsiteOrganizationRequiredException,
) -> JSONResponse:
    """
    Handle website organization required exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an admin uses a website action without choosing the organization.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : WebsiteOrganizationRequiredException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 400 Bad Request response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=response.model_dump(),
    )

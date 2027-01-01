from fastapi import Request, status
from fastapi.responses import JSONResponse

from booking.exceptions.definitions.media_exceptions import (
    MediaFileEmptyException,
    MediaFileTooLargeException,
    MediaFileTypeNotAllowedException,
    MediaNotFoundException,
    MediaOrganizationRequiredException,
)
from booking.schemas.common_schemas import ApiErrorResponse


def media_file_too_large_exception_handler(
    _request: Request,
    exc: MediaFileTooLargeException,
) -> JSONResponse:
    """
    Handle media file too large exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an uploaded media file is larger than `MEDIA_MAX_FILE_SIZE_BYTES`.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : MediaFileTooLargeException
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


def media_file_type_not_allowed_exception_handler(
    _request: Request,
    exc: MediaFileTypeNotAllowedException,
) -> JSONResponse:
    """
    Handle media file type not allowed exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an uploaded file's content is not one of the types allowed for its media category.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : MediaFileTypeNotAllowedException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 415 Unsupported Media Type response with a structured error payload.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
        content=response.model_dump(),
    )


def media_file_empty_exception_handler(
    _request: Request,
    exc: MediaFileEmptyException,
) -> JSONResponse:
    """
    Handle media file empty exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an uploaded media file has no content.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : MediaFileEmptyException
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


def media_not_found_exception_handler(
    _request: Request,
    exc: MediaNotFoundException,
) -> JSONResponse:
    """
    Handle media not found exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a media file does not exist, belongs to another organization, or can't be read in its current status.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : MediaNotFoundException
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


def media_organization_required_exception_handler(
    _request: Request,
    exc: MediaOrganizationRequiredException,
) -> JSONResponse:
    """
    Handle media organization required exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an admin uploads a media file without choosing its organization.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : MediaOrganizationRequiredException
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

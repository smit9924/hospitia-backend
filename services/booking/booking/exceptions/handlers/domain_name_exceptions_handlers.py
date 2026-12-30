from fastapi import Request, status
from fastapi.responses import JSONResponse

from booking.exceptions.definitions.domain_name_exceptions import (
    DomainNameAssignedException,
    DomainNameInvalidException,
    DomainNameNotFoundException,
    DomainNameNotReservedException,
    DomainNameRequiredException,
    DomainNameReservedException,
    DomainNameTakenException,
)
from booking.schemas.common_schemas import ApiErrorResponse


def domain_name_invalid_exception_handler(
    _request: Request,
    exc: DomainNameInvalidException,
) -> JSONResponse:
    """
    Handle domain name invalid exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a subdomain does not follow the naming rules.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : DomainNameInvalidException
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


def domain_name_taken_exception_handler(
    _request: Request,
    exc: DomainNameTakenException,
) -> JSONResponse:
    """
    Handle domain name taken exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a subdomain is already assigned to an organization or already exists.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : DomainNameTakenException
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


def domain_name_reserved_exception_handler(
    _request: Request,
    exc: DomainNameReservedException,
) -> JSONResponse:
    """
    Handle domain name reserved exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a subdomain is reserved by the platform.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : DomainNameReservedException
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


def domain_name_required_exception_handler(
    _request: Request,
    exc: DomainNameRequiredException,
) -> JSONResponse:
    """
    Handle domain name required exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an organization is created without a subdomain.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : DomainNameRequiredException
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


def domain_name_not_found_exception_handler(
    _request: Request,
    exc: DomainNameNotFoundException,
) -> JSONResponse:
    """
    Handle domain name not found exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a domain name GUID does not exist.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : DomainNameNotFoundException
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


def domain_name_not_reserved_exception_handler(
    _request: Request,
    exc: DomainNameNotReservedException,
) -> JSONResponse:
    """
    Handle domain name not reserved exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an admin removes a reservation from a name that is not reserved.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : DomainNameNotReservedException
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


def domain_name_assigned_exception_handler(
    _request: Request,
    exc: DomainNameAssignedException,
) -> JSONResponse:
    """
    Handle domain name assigned exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an admin removes a reserved name that is assigned to an organization.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : DomainNameAssignedException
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

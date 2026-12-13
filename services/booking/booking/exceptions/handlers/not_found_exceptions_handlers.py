from fastapi import Request, status
from fastapi.responses import JSONResponse

from booking.exceptions.definitions.not_found_exceptions import (
    AddressNotFoundException,
    BookingNotFoundException,
    CountryNotFoundException,
    CurrencyUnitNotFoundException,
    OrganizationNotFoundException,
    OrganizationTypeNotFoundException,
    OrganizationUserMappingNotFoundException,
    RoomAmenityNotFoundException,
    RoomNotFoundException,
    RoomTypeNotFoundException,
    UserNotFoundException,
)
from booking.schemas.common_schemas import ApiErrorResponse


def user_not_found_exception_handler(
    _request: Request,
    exc: UserNotFoundException,
) -> JSONResponse:
    """
    Handle user not found exceptions.

    Description
    -----------
    Generates a standardized API error response when a requested user
    resource cannot be found in the database.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : UserNotFoundException
        Exception containing details about the user not found error, including
        the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 404 Not Found response with a structured error payload describing
        the missing user resource.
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


def organization_type_not_found_exception_handler(
    _request: Request,
    exc: OrganizationTypeNotFoundException,
) -> JSONResponse:
    """
    Handle organization type not found exceptions.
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


def address_not_found_exception_handler(
    _request: Request,
    exc: AddressNotFoundException,
) -> JSONResponse:
    """
    Handle address not found exceptions.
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


def organization_not_found_exception_handler(
    _request: Request,
    exc: OrganizationNotFoundException,
) -> JSONResponse:
    """
    Handle organization not found exceptions.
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


def organization_user_mapping_not_found_exception_handler(
    _request: Request,
    exc: OrganizationUserMappingNotFoundException,
) -> JSONResponse:
    """
    Handle organization-user mapping not found exceptions.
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


def currency_unit_not_found_exception_handler(
    _request: Request,
    exc: CurrencyUnitNotFoundException,
) -> JSONResponse:
    """
    Handle currency unit not found exceptions.

    Description
    -----------
    Generates a standardized API error response when the requested
    currency unit does not exist or was deleted.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : CurrencyUnitNotFoundException
        Exception describing the missing currency unit.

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


def room_amenity_not_found_exception_handler(
    _request: Request,
    exc: RoomAmenityNotFoundException,
) -> JSONResponse:
    """
    Handle room amenity not found exceptions.

    Description
    -----------
    Generates a standardized API error response when the requested room
    amenity does not exist, was deleted, or belongs to another organization
    (reported as missing so its existence is never revealed).

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomAmenityNotFoundException
        Exception describing the missing room amenity.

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


def room_type_not_found_exception_handler(
    _request: Request,
    exc: RoomTypeNotFoundException,
) -> JSONResponse:
    """
    Handle room type not found exceptions.

    Description
    -----------
    Generates a standardized API error response when the requested room
    type does not exist, was deleted, or belongs to another organization
    (reported as missing so its existence is never revealed).

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomTypeNotFoundException
        Exception describing the missing room type.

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


def room_not_found_exception_handler(
    _request: Request,
    exc: RoomNotFoundException,
) -> JSONResponse:
    """
    Handle room not found exceptions.

    Description
    -----------
    Generates a standardized API error response when the requested room does not exist, was deleted, or belongs to another
    organization (reported as missing so its existence is never revealed).

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomNotFoundException
        Exception describing the missing room.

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


def booking_not_found_exception_handler(
    _request: Request,
    exc: BookingNotFoundException,
) -> JSONResponse:
    """
    Handle booking not found exceptions.

    Description
    -----------
    Generates a standardized API error response when the requested booking does not exist or belongs to another organization (reported as missing so its
    existence is never revealed).

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingNotFoundException
        Exception describing the error.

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


def country_not_found_exception_handler(
    _request: Request,
    exc: CountryNotFoundException,
) -> JSONResponse:
    """
    Handle country not found exceptions.

    Description
    -----------
    Generates a standardized API error response when
    the requested country does not exist or was deleted.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : CountryNotFoundException
        Exception describing the error.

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

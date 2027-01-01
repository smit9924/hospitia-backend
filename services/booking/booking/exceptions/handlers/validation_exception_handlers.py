from fastapi import Request, status
from fastapi.responses import JSONResponse

from booking.exceptions.definitions.validation_exceptions import (
    ActiveOrganizationRequiredException,
    BookingCheckedInStayLockedException,
    BookingCheckInMediaMissingException,
    BookingCheckInTooEarlyException,
    BookingCheckInTooFarAheadException,
    BookingCheckOutTooEarlyException,
    BookingCompletedStayNotEndedException,
    BookingGuestCapacityExceededException,
    BookingGuestIdProofMissingException,
    BookingGuestNotInBookingException,
    BookingInvalidDatesException,
    BookingInvalidStatusTransitionException,
    BookingNotEditableException,
    BookingOrganizationRequiredException,
    BookingPrimaryGuestDetailsMissingException,
    BookingPrimaryGuestRequiredException,
    BookingRoomAlreadyBookedException,
    BookingRoomOutOfServiceException,
    BookingRoomUnavailableException,
    BookingRoomUnderMaintenanceException,
    BookingStayTooLongException,
    ContactNumberInvalidLengthException,
    CountryAlreadyExistsException,
    CountryCodesLockedException,
    CountryInUseException,
    CurrencyUnitAlreadyExistsException,
    CurrencyUnitInUseException,
    CurrencyUnitNumericCodeAlreadyExistsException,
    GuestMediaChangeNotAllowedException,
    GuestMediaNotUsableException,
    OrganizationHasActiveDependenciesException,
    OrganizationHasActiveRoomsException,
    OrganizationHasActiveRoomTypesException,
    OrganizationMustHaveActiveOwnerException,
    OrganizationTypeAlreadyExistsException,
    OrganizationTypeHasActiveOrganizationsException,
    RoomAlreadyExistsException,
    RoomAmenityAlreadyExistsException,
    RoomAmenityInUseException,
    RoomAmenityNameUsedByDefaultException,
    RoomHasActiveBookingsException,
    RoomOrganizationRequiredException,
    RoomTypeAlreadyExistsException,
    RoomTypeAmenityNotAvailableException,
    RoomTypeInUseException,
    RoomTypeNotAvailableForRoomException,
    RoomTypeOrganizationRequiredException,
    UserRoleMismatchForOrganizationException,
)
from booking.schemas.common_schemas import ApiErrorResponse


def organization_type_already_exists_exception_handler(
    _request: Request,
    exc: OrganizationTypeAlreadyExistsException,
) -> JSONResponse:
    """
    Handle organization type already exists exceptions.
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


def organization_type_has_active_organizations_exception_handler(
    _request: Request,
    exc: OrganizationTypeHasActiveOrganizationsException,
) -> JSONResponse:
    """
    Handle organization type has active organizations exceptions.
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


def organization_has_active_dependencies_exception_handler(
    _request: Request,
    exc: OrganizationHasActiveDependenciesException,
) -> JSONResponse:
    """
    Handle organization has active dependencies exceptions.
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


def organization_must_have_active_owner_exception_handler(
    _request: Request,
    exc: OrganizationMustHaveActiveOwnerException,
) -> JSONResponse:
    """
    Handle organization must have active owner exceptions.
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


def user_role_mismatch_for_organization_exception_handler(
    _request: Request,
    exc: UserRoleMismatchForOrganizationException,
) -> JSONResponse:
    """
    Handle user role mismatch for organization exceptions.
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


def active_organization_required_exception_handler(
    _request: Request,
    exc: ActiveOrganizationRequiredException,
) -> JSONResponse:
    """
    Handle active organization required exceptions.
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


def currency_unit_already_exists_exception_handler(
    _request: Request,
    exc: CurrencyUnitAlreadyExistsException,
) -> JSONResponse:
    """
    Handle currency unit already exists exceptions.

    Description
    -----------
    Generates a standardized API error response when another active
    currency unit already uses the requested ISO 4217 alphabetic or numeric
    code. The message says which code clashes.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : CurrencyUnitAlreadyExistsException
        Exception describing the clashing currency code.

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


def currency_unit_in_use_exception_handler(
    _request: Request,
    exc: CurrencyUnitInUseException,
) -> JSONResponse:
    """
    Handle currency unit in use exceptions.

    Description
    -----------
    Generates a standardized API error response when a currency unit
    cannot be deleted because an active room type is priced in it.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : CurrencyUnitInUseException
        Exception describing why the currency unit is still in use.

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


def room_amenity_already_exists_exception_handler(
    _request: Request,
    exc: RoomAmenityAlreadyExistsException,
) -> JSONResponse:
    """
    Handle room amenity already exists exceptions.

    Description
    -----------
    Generates a standardized API error response when the amenity name is
    already used in its scope (case-insensitively), or a custom amenity
    repeats a default amenity name.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomAmenityAlreadyExistsException
        Exception describing the clashing amenity name.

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


def room_amenity_in_use_exception_handler(
    _request: Request,
    exc: RoomAmenityInUseException,
) -> JSONResponse:
    """
    Handle room amenity in use exceptions.

    Description
    -----------
    Generates a standardized API error response when a room amenity
    cannot be deleted because an active room type still lists it.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomAmenityInUseException
        Exception describing why the amenity is still in use.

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


def room_type_already_exists_exception_handler(
    _request: Request,
    exc: RoomTypeAlreadyExistsException,
) -> JSONResponse:
    """
    Handle room type already exists exceptions.

    Description
    -----------
    Generates a standardized API error response when another active room
    type of the same organization already uses the name
    (case-insensitively).

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomTypeAlreadyExistsException
        Exception describing the clashing room type name.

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


def room_type_amenity_not_available_exception_handler(
    _request: Request,
    exc: RoomTypeAmenityNotAvailableException,
) -> JSONResponse:
    """
    Handle room type amenity not available exceptions.

    Description
    -----------
    Generates a standardized API error response when a room type selects
    an amenity that does not exist, was deleted, or is a custom amenity of
    another organization.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomTypeAmenityNotAvailableException
        Exception describing the unavailable amenity selection.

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


def room_type_organization_required_exception_handler(
    _request: Request,
    exc: RoomTypeOrganizationRequiredException,
) -> JSONResponse:
    """
    Handle room type organization required exceptions.

    Description
    -----------
    Generates a standardized API error response when an admin creates a
    room type without choosing the organization it belongs to.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomTypeOrganizationRequiredException
        Exception describing the missing organization.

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


def room_already_exists_exception_handler(
    _request: Request,
    exc: RoomAlreadyExistsException,
) -> JSONResponse:
    """
    Handle room already exists exceptions.

    Description
    -----------
    Generates a standardized API error response when another active room of the same organization already uses the room
    number (case-insensitively).

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomAlreadyExistsException
        Exception describing the clashing room number.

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


def room_organization_required_exception_handler(
    _request: Request,
    exc: RoomOrganizationRequiredException,
) -> JSONResponse:
    """
    Handle room organization required exceptions.

    Description
    -----------
    Generates a standardized API error response when an admin creates a room without choosing the organization it belongs
    to.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomOrganizationRequiredException
        Exception describing the missing organization.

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


def room_type_not_available_for_room_exception_handler(
    _request: Request,
    exc: RoomTypeNotAvailableForRoomException,
) -> JSONResponse:
    """
    Handle room type not available for room exceptions.

    Description
    -----------
    Generates a standardized API error response when a room selects a room type that does not exist, was deleted, or
    belongs to another organization.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomTypeNotAvailableForRoomException
        Exception describing the unavailable room type.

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


def room_type_in_use_exception_handler(
    _request: Request,
    exc: RoomTypeInUseException,
) -> JSONResponse:
    """
    Handle room type in use exceptions.

    Description
    -----------
    Generates a standardized API error response when a room type cannot be deleted because active rooms still use it.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomTypeInUseException
        Exception describing the room type that is still in use.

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


def booking_organization_required_exception_handler(
    _request: Request,
    exc: BookingOrganizationRequiredException,
) -> JSONResponse:
    """
    Handle booking organization required exceptions.

    Description
    -----------
    Generates a standardized API error response when an admin creates a booking or looks up free rooms without choosing the organization.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingOrganizationRequiredException
        Exception describing the error.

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


def booking_room_unavailable_exception_handler(
    _request: Request,
    exc: BookingRoomUnavailableException,
) -> JSONResponse:
    """
    Handle booking room unavailable exceptions.

    Description
    -----------
    Generates a standardized API error response when the chosen room is not bookable for the selected dates (not available, of another organization, or
    already booked).

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingRoomUnavailableException
        Exception describing the error.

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


def booking_guest_capacity_exceeded_exception_handler(
    _request: Request,
    exc: BookingGuestCapacityExceededException,
) -> JSONResponse:
    """
    Handle booking guest capacity exceeded exceptions.

    Description
    -----------
    Generates a standardized API error response when a booking has more guests than its room's capacity.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingGuestCapacityExceededException
        Exception describing the error.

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


def booking_primary_guest_required_exception_handler(
    _request: Request,
    exc: BookingPrimaryGuestRequiredException,
) -> JSONResponse:
    """
    Handle booking primary guest required exceptions.

    Description
    -----------
    Generates a standardized API error response when a booking has no valid primary guest.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingPrimaryGuestRequiredException
        Exception describing the error.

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


def booking_invalid_dates_exception_handler(
    _request: Request,
    exc: BookingInvalidDatesException,
) -> JSONResponse:
    """
    Handle booking invalid dates exceptions.

    Description
    -----------
    Generates a standardized API error response when the stay dates break a booking rule.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingInvalidDatesException
        Exception describing the error.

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


def booking_invalid_status_transition_exception_handler(
    _request: Request,
    exc: BookingInvalidStatusTransitionException,
) -> JSONResponse:
    """
    Handle booking invalid status transition exceptions.

    Description
    -----------
    Generates a standardized API error response when a check-in, check-out or cancellation is not allowed from the booking's current status or date.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingInvalidStatusTransitionException
        Exception describing the error.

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


def booking_not_editable_exception_handler(
    _request: Request,
    exc: BookingNotEditableException,
) -> JSONResponse:
    """
    Handle booking not editable exceptions.

    Description
    -----------
    Generates a standardized API error response when an update changes fields that the booking's status no longer allows to change.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingNotEditableException
        Exception describing the error.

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


def room_has_active_bookings_exception_handler(
    _request: Request,
    exc: RoomHasActiveBookingsException,
) -> JSONResponse:
    """
    Handle room has active bookings exceptions.

    Description
    -----------
    Generates a standardized API error response when deleting a room that still has confirmed or checked-in bookings.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomHasActiveBookingsException
        Exception describing the error.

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


def booking_room_under_maintenance_exception_handler(
    _request: Request,
    exc: BookingRoomUnderMaintenanceException,
) -> JSONResponse:
    """
    Handle booking room under maintenance exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when the newly chosen room of a booking is under maintenance.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingRoomUnderMaintenanceException
        Exception describing the error.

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


def booking_room_out_of_service_exception_handler(
    _request: Request,
    exc: BookingRoomOutOfServiceException,
) -> JSONResponse:
    """
    Handle booking room out of service exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when the newly chosen room of a booking is out of service.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingRoomOutOfServiceException
        Exception describing the error.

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


def booking_room_already_booked_exception_handler(
    _request: Request,
    exc: BookingRoomAlreadyBookedException,
) -> JSONResponse:
    """
    Handle booking room already booked exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when another confirmed or checked-in booking holds the room for part of the stay.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingRoomAlreadyBookedException
        Exception describing the error.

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


def booking_stay_too_long_exception_handler(
    _request: Request,
    exc: BookingStayTooLongException,
) -> JSONResponse:
    """
    Handle booking stay too long exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when the stay has more nights than a booking allows.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingStayTooLongException
        Exception describing the error.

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


def booking_check_in_too_far_ahead_exception_handler(
    _request: Request,
    exc: BookingCheckInTooFarAheadException,
) -> JSONResponse:
    """
    Handle booking check in too far ahead exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when the check-in date is further ahead than bookings are accepted.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingCheckInTooFarAheadException
        Exception describing the error.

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


def booking_completed_stay_not_ended_exception_handler(
    _request: Request,
    exc: BookingCompletedStayNotEndedException,
) -> JSONResponse:
    """
    Handle booking completed stay not ended exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a stay recorded as completed has a check-out date after today.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingCompletedStayNotEndedException
        Exception describing the error.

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


def booking_primary_guest_details_missing_exception_handler(
    _request: Request,
    exc: BookingPrimaryGuestDetailsMissingException,
) -> JSONResponse:
    """
    Handle booking primary guest details missing exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when the primary guest has no phone number or no ID proof.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingPrimaryGuestDetailsMissingException
        Exception describing the error.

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


def booking_guest_id_proof_missing_exception_handler(
    _request: Request,
    exc: BookingGuestIdProofMissingException,
) -> JSONResponse:
    """
    Handle booking guest ID proof missing exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a secondary guest aged 5 or over on the
    check-in date has no ID proof.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingGuestIdProofMissingException
        Exception describing the error.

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


def booking_check_in_too_early_exception_handler(
    _request: Request,
    exc: BookingCheckInTooEarlyException,
) -> JSONResponse:
    """
    Handle booking check in too early exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a confirmed booking is checked in before its check-in date.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingCheckInTooEarlyException
        Exception describing the error.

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


def booking_check_out_too_early_exception_handler(
    _request: Request,
    exc: BookingCheckOutTooEarlyException,
) -> JSONResponse:
    """
    Handle booking check out too early exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a checked-in booking is checked out on or before its check-in date.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingCheckOutTooEarlyException
        Exception describing the error.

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


def booking_checked_in_stay_locked_exception_handler(
    _request: Request,
    exc: BookingCheckedInStayLockedException,
) -> JSONResponse:
    """
    Handle booking checked in stay locked exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when an update changes the room or check-in date of a checked-in booking.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingCheckedInStayLockedException
        Exception describing the error.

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


def currency_unit_numeric_code_already_exists_exception_handler(
    _request: Request,
    exc: CurrencyUnitNumericCodeAlreadyExistsException,
) -> JSONResponse:
    """
    Handle currency unit numeric code already exists exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when another active currency unit already uses the numeric code.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : CurrencyUnitNumericCodeAlreadyExistsException
        Exception describing the error.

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


def room_amenity_name_used_by_default_exception_handler(
    _request: Request,
    exc: RoomAmenityNameUsedByDefaultException,
) -> JSONResponse:
    """
    Handle room amenity name used by default exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a custom room amenity uses the name of a default room amenity.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : RoomAmenityNameUsedByDefaultException
        Exception describing the error.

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


def organization_has_active_rooms_exception_handler(
    _request: Request,
    exc: OrganizationHasActiveRoomsException,
) -> JSONResponse:
    """
    Handle organization has active rooms exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when attempting to delete an organization that still has active rooms.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : OrganizationHasActiveRoomsException
        Exception describing the error.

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


def organization_has_active_room_types_exception_handler(
    _request: Request,
    exc: OrganizationHasActiveRoomTypesException,
) -> JSONResponse:
    """
    Handle organization has active room types exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when attempting to delete an organization that still has active room types.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : OrganizationHasActiveRoomTypesException
        Exception describing the error.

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


def country_already_exists_exception_handler(
    _request: Request,
    exc: CountryAlreadyExistsException,
) -> JSONResponse:
    """
    Handle country already exists exceptions.

    Description
    -----------
    Generates a standardized API error response when
    another active country already uses the ISO code.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : CountryAlreadyExistsException
        Exception describing the error.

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


def country_in_use_exception_handler(
    _request: Request,
    exc: CountryInUseException,
) -> JSONResponse:
    """
    Handle country in use exceptions.

    Description
    -----------
    Generates a standardized API error response when
    a country cannot be deleted because contact numbers use it.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : CountryInUseException
        Exception describing the error.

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


def country_codes_locked_exception_handler(
    _request: Request,
    exc: CountryCodesLockedException,
) -> JSONResponse:
    """
    Handle country codes locked exceptions.

    Description
    -----------
    Generates a standardized API error response when
    the ISO or dial code of a country in use would change.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : CountryCodesLockedException
        Exception describing the error.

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


def contact_number_invalid_length_exception_handler(
    _request: Request,
    exc: ContactNumberInvalidLengthException,
) -> JSONResponse:
    """
    Handle contact number invalid length exceptions.

    Description
    -----------
    Generates a standardized API error response when
    a new or changed contact number does not fit its country's length.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : ContactNumberInvalidLengthException
        Exception describing the error.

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


def booking_check_in_media_missing_exception_handler(
    _request: Request,
    exc: BookingCheckInMediaMissingException,
) -> JSONResponse:
    """
    Handle booking check in media missing exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a check-in does not include a guest photo for every guest and an ID front image for every guest with ID proof details.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingCheckInMediaMissingException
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


def guest_media_not_usable_exception_handler(
    _request: Request,
    exc: GuestMediaNotUsableException,
) -> JSONResponse:
    """
    Handle guest media not usable exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a media file sent for a guest is unknown, already in use, from another organization, of the wrong category, or listed twice.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : GuestMediaNotUsableException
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


def booking_guest_not_in_booking_exception_handler(
    _request: Request,
    exc: BookingGuestNotInBookingException,
) -> JSONResponse:
    """
    Handle booking guest not in booking exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a guest GUID sent with a booking action is not a guest of that booking.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : BookingGuestNotInBookingException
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


def guest_media_change_not_allowed_exception_handler(
    _request: Request,
    exc: GuestMediaChangeNotAllowedException,
) -> JSONResponse:
    """
    Handle guest media change not allowed exceptions.

    Description
    -----------
    Generates a standardized API error response. Used when a guest's photo or ID image is replaced on a booking that is not checked in.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : GuestMediaChangeNotAllowedException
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

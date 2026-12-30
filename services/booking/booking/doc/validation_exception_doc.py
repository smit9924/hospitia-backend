from booking.schemas.common_schemas import ApiErrorResponse
from booking.types.error_codes import ErrorCodes

VALIDATION_EXCEPTION_DOC = {
    "OrganizationTypeAlreadyExistsException": {
        409: {
            "description": "An organization type with the requested name already exists.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "An organization type with this name already exists.",
                        "errorCode": ErrorCodes.ORGANIZATION_TYPE_ALREADY_EXISTS,
                    }
                }
            },
        }
    },
    "OrganizationTypeHasActiveOrganizationsException": {
        409: {
            "description": "The organization type is still used by an active organization.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Cannot delete an organization type that is still in use.",
                        "errorCode": ErrorCodes.ORGANIZATION_TYPE_HAS_ACTIVE_ORGANIZATIONS,
                    }
                }
            },
        }
    },
    "OrganizationHasActiveDependenciesException": {
        409: {
            "description": "The organization has active dependencies and cannot be deleted.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Cannot delete an organization with active dependencies.",
                        "errorCode": ErrorCodes.ORGANIZATION_HAS_ACTIVE_DEPENDENCIES,
                    }
                }
            },
        }
    },
    "OrganizationMustHaveActiveOwnerException": {
        409: {
            "description": "The operation would leave the organization without an active owner.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "An organization must always have at least one active owner.",
                        "errorCode": ErrorCodes.ORGANIZATION_MUST_HAVE_ACTIVE_OWNER,
                    }
                }
            },
        }
    },
    "UserRoleMismatchForOrganizationException": {
        400: {
            "description": "The selected user does not have the required organization role.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The selected user does not have the required role for this assignment.",
                        "errorCode": ErrorCodes.USER_ROLE_MISMATCH_FOR_ORGANIZATION,
                    }
                }
            },
        }
    },
    "ActiveOrganizationRequiredException": {
        400: {
            "description": "The X-Active-Organization-Guid header is missing or is not a valid UUID.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "An active organization is required for this request.",
                        "errorCode": ErrorCodes.ACTIVE_ORGANIZATION_REQUIRED,
                    }
                }
            },
        }
    },
    "CurrencyUnitAlreadyExistsException": {
        409: {
            "description": "A currency unit with this code already exists.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "A currency unit with this code already exists.",
                        "errorCode": ErrorCodes.CURRENCY_UNIT_ALREADY_EXISTS,
                    }
                }
            },
        }
    },
    "CurrencyUnitInUseException": {
        409: {
            "description": "Cannot delete a currency unit that is still in use.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Cannot delete a currency unit that is still in use.",
                        "errorCode": ErrorCodes.CURRENCY_UNIT_IN_USE,
                    }
                }
            },
        }
    },
    "RoomAmenityAlreadyExistsException": {
        409: {
            "description": "A room amenity with this name already exists.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "A room amenity with this name already exists.",
                        "errorCode": ErrorCodes.ROOM_AMENITY_ALREADY_EXISTS,
                    }
                }
            },
        }
    },
    "RoomAmenityInUseException": {
        409: {
            "description": "Cannot delete a room amenity that is still in use.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Cannot delete a room amenity that is still in use.",
                        "errorCode": ErrorCodes.ROOM_AMENITY_IN_USE,
                    }
                }
            },
        }
    },
    "RoomTypeAlreadyExistsException": {
        409: {
            "description": "A room type with this name already exists in this organization.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "A room type with this name already exists in this organization.",
                        "errorCode": ErrorCodes.ROOM_TYPE_ALREADY_EXISTS,
                    }
                }
            },
        }
    },
    "RoomTypeAmenityNotAvailableException": {
        400: {
            "description": "One or more selected amenities are not available for this organization.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "One or more selected amenities are not available for this organization.",
                        "errorCode": ErrorCodes.ROOM_TYPE_AMENITY_NOT_AVAILABLE,
                    }
                }
            },
        }
    },
    "RoomTypeOrganizationRequiredException": {
        400: {
            "description": "Select the organization the room type belongs to.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Select the organization the room type belongs to.",
                        "errorCode": ErrorCodes.ROOM_TYPE_ORGANIZATION_REQUIRED,
                    }
                }
            },
        }
    },
    "RoomAlreadyExistsException": {
        409: {
            "description": "A room with this number already exists in this organization.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "A room with this number already exists in this organization.",
                        "errorCode": ErrorCodes.ROOM_ALREADY_EXISTS,
                    }
                }
            },
        }
    },
    "RoomOrganizationRequiredException": {
        400: {
            "description": "Select the organization the room belongs to.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Select the organization the room belongs to.",
                        "errorCode": ErrorCodes.ROOM_ORGANIZATION_REQUIRED,
                    }
                }
            },
        }
    },
    "RoomTypeNotAvailableForRoomException": {
        400: {
            "description": "The selected room type is not available for this organization.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The selected room type is not available for this organization.",
                        "errorCode": ErrorCodes.ROOM_TYPE_NOT_AVAILABLE_FOR_ROOM,
                    }
                }
            },
        }
    },
    "RoomTypeInUseException": {
        409: {
            "description": "This room type has rooms and cannot be deleted.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This room type has rooms and cannot be deleted.",
                        "errorCode": ErrorCodes.ROOM_TYPE_IN_USE,
                    }
                }
            },
        }
    },
    "BookingOrganizationRequiredException": {
        400: {
            "description": "Select the organization the booking belongs to.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Select the organization the booking belongs to.",
                        "errorCode": ErrorCodes.BOOKING_ORGANIZATION_REQUIRED,
                    }
                }
            },
        }
    },
    "BookingRoomUnavailableException": {
        409: {
            "description": "This room is not available for the selected dates.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This room is not available for the selected dates.",
                        "errorCode": ErrorCodes.BOOKING_ROOM_UNAVAILABLE,
                    }
                }
            },
        }
    },
    "BookingGuestCapacityExceededException": {
        400: {
            "description": "This room does not fit that many guests.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This room does not fit that many guests.",
                        "errorCode": ErrorCodes.BOOKING_GUEST_CAPACITY_EXCEEDED,
                    }
                }
            },
        }
    },
    "BookingPrimaryGuestRequiredException": {
        400: {
            "description": "Add the primary guest with a phone number and an ID proof.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Add the primary guest with a phone number and an ID proof.",
                        "errorCode": ErrorCodes.BOOKING_PRIMARY_GUEST_REQUIRED,
                    }
                }
            },
        }
    },
    "BookingInvalidDatesException": {
        400: {
            "description": "The check-in and check-out dates are not valid.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The check-in and check-out dates are not valid.",
                        "errorCode": ErrorCodes.BOOKING_INVALID_DATES,
                    }
                }
            },
        }
    },
    "BookingInvalidStatusTransitionException": {
        409: {
            "description": "This action is not possible for the booking's current status.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This action is not possible for the booking's current status.",
                        "errorCode": ErrorCodes.BOOKING_INVALID_STATUS_TRANSITION,
                    }
                }
            },
        }
    },
    "BookingNotEditableException": {
        409: {
            "description": "This booking can no longer be changed.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This booking can no longer be changed.",
                        "errorCode": ErrorCodes.BOOKING_NOT_EDITABLE,
                    }
                }
            },
        }
    },
    "RoomHasActiveBookingsException": {
        409: {
            "description": "This room has active bookings and can't be deleted.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This room has active bookings and can't be deleted.",
                        "errorCode": ErrorCodes.ROOM_HAS_ACTIVE_BOOKINGS,
                    }
                }
            },
        }
    },
    "BookingRoomUnderMaintenanceException": {
        409: {
            "description": "The room is under maintenance and can't be booked.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The room is under maintenance and can't be booked.",
                        "errorCode": ErrorCodes.BOOKING_ROOM_UNDER_MAINTENANCE,
                    }
                }
            },
        }
    },
    "BookingRoomOutOfServiceException": {
        409: {
            "description": "The room is out of service and can't be booked.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The room is out of service and can't be booked.",
                        "errorCode": ErrorCodes.BOOKING_ROOM_OUT_OF_SERVICE,
                    }
                }
            },
        }
    },
    "BookingRoomAlreadyBookedException": {
        409: {
            "description": "The room is already booked for part of these dates.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The room is already booked for part of these dates.",
                        "errorCode": ErrorCodes.BOOKING_ROOM_ALREADY_BOOKED,
                    }
                }
            },
        }
    },
    "BookingStayTooLongException": {
        400: {
            "description": "The stay is longer than a booking allows.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The stay is longer than a booking allows.",
                        "errorCode": ErrorCodes.BOOKING_STAY_TOO_LONG,
                    }
                }
            },
        }
    },
    "BookingCheckInTooFarAheadException": {
        400: {
            "description": "The check-in date is too far ahead.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The check-in date is too far ahead.",
                        "errorCode": ErrorCodes.BOOKING_CHECK_IN_TOO_FAR_AHEAD,
                    }
                }
            },
        }
    },
    "BookingCompletedStayNotEndedException": {
        400: {
            "description": "Only a stay whose check-out date has passed can be recorded as completed.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Only a stay whose check-out date has passed can be recorded as completed.",
                        "errorCode": ErrorCodes.BOOKING_COMPLETED_STAY_NOT_ENDED,
                    }
                }
            },
        }
    },
    "BookingPrimaryGuestDetailsMissingException": {
        400: {
            "description": "The primary guest needs a phone number and an ID proof.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The primary guest needs a phone number and an ID proof.",
                        "errorCode": ErrorCodes.BOOKING_PRIMARY_GUEST_DETAILS_MISSING,
                    }
                }
            },
        }
    },
    "BookingGuestIdProofMissingException": {
        400: {
            "description": "Every guest aged 5 or over needs an ID proof.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Every guest aged 5 or over needs an ID proof.",
                        "errorCode": ErrorCodes.BOOKING_GUEST_ID_PROOF_MISSING,
                    }
                }
            },
        }
    },
    "BookingCheckInTooEarlyException": {
        409: {
            "description": "Guests can check in from the check-in date.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Guests can check in from the check-in date.",
                        "errorCode": ErrorCodes.BOOKING_CHECK_IN_TOO_EARLY,
                    }
                }
            },
        }
    },
    "BookingCheckOutTooEarlyException": {
        409: {
            "description": "Guests can check out from the day after check-in.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Guests can check out from the day after check-in.",
                        "errorCode": ErrorCodes.BOOKING_CHECK_OUT_TOO_EARLY,
                    }
                }
            },
        }
    },
    "BookingCheckedInStayLockedException": {
        409: {
            "description": "The room and check-in date of a checked-in booking can't be changed.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The room and check-in date of a checked-in booking can't be changed.",
                        "errorCode": ErrorCodes.BOOKING_CHECKED_IN_STAY_LOCKED,
                    }
                }
            },
        }
    },
    "CurrencyUnitNumericCodeAlreadyExistsException": {
        409: {
            "description": "A currency unit with this numeric code already exists.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "A currency unit with this numeric code already exists.",
                        "errorCode": ErrorCodes.CURRENCY_UNIT_NUMERIC_CODE_ALREADY_EXISTS,
                    }
                }
            },
        }
    },
    "RoomAmenityNameUsedByDefaultException": {
        409: {
            "description": "A default room amenity with this name already exists.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "A default room amenity with this name already exists.",
                        "errorCode": ErrorCodes.ROOM_AMENITY_NAME_USED_BY_DEFAULT,
                    }
                }
            },
        }
    },
    "OrganizationHasActiveRoomsException": {
        409: {
            "description": "Cannot delete an organization that still has active rooms.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Cannot delete an organization that still has active rooms.",
                        "errorCode": ErrorCodes.ORGANIZATION_HAS_ACTIVE_ROOMS,
                    }
                }
            },
        }
    },
    "OrganizationHasActiveRoomTypesException": {
        409: {
            "description": "Cannot delete an organization that still has active room types.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Cannot delete an organization that still has active room types.",
                        "errorCode": ErrorCodes.ORGANIZATION_HAS_ACTIVE_ROOM_TYPES,
                    }
                }
            },
        }
    },
    "CountryAlreadyExistsException": {
        409: {
            "description": "A country with this ISO code already exists.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "A country with this ISO code already exists.",
                        "errorCode": ErrorCodes.COUNTRY_ALREADY_EXISTS,
                    }
                }
            },
        }
    },
    "CountryInUseException": {
        409: {
            "description": "Cannot delete a country that contact numbers use.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Cannot delete a country that contact numbers use.",
                        "errorCode": ErrorCodes.COUNTRY_IN_USE,
                    }
                }
            },
        }
    },
    "CountryCodesLockedException": {
        409: {
            "description": "The ISO code and dial code can't be changed while contact numbers use this country.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The ISO code and dial code can't be changed while contact numbers use this country.",
                        "errorCode": ErrorCodes.COUNTRY_CODES_LOCKED,
                    }
                }
            },
        }
    },
    "ContactNumberInvalidLengthException": {
        400: {
            "description": "The contact number doesn't have the right number of digits for its country.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The contact number doesn't have the right number of digits for its country.",
                        "errorCode": ErrorCodes.CONTACT_NUMBER_INVALID_LENGTH,
                    }
                }
            },
        }
    },
    "MediaFileTooLargeException": {
        413: {
            "description": "The file is larger than the allowed size.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The file is larger than the allowed size.",
                        "errorCode": ErrorCodes.MEDIA_FILE_TOO_LARGE,
                    }
                }
            },
        }
    },
    "MediaFileTypeNotAllowedException": {
        415: {
            "description": "This file type is not allowed here.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "This file type is not allowed here.",
                        "errorCode": ErrorCodes.MEDIA_FILE_TYPE_NOT_ALLOWED,
                    }
                }
            },
        }
    },
    "MediaFileEmptyException": {
        400: {
            "description": "The file is empty.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The file is empty.",
                        "errorCode": ErrorCodes.MEDIA_FILE_EMPTY,
                    }
                }
            },
        }
    },
    "MediaOrganizationRequiredException": {
        400: {
            "description": "Choose the organization the file belongs to.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Choose the organization the file belongs to.",
                        "errorCode": ErrorCodes.MEDIA_ORGANIZATION_REQUIRED,
                    }
                }
            },
        }
    },
    "BookingCheckInMediaMissingException": {
        400: {
            "description": "Add every required guest photo and ID image before checking in.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Add every required guest photo and ID image before checking in.",
                        "errorCode": ErrorCodes.BOOKING_CHECK_IN_MEDIA_MISSING,
                    }
                }
            },
        }
    },
    "GuestMediaNotUsableException": {
        409: {
            "description": "A file can't be used for this guest.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "A file can't be used for this guest.",
                        "errorCode": ErrorCodes.GUEST_MEDIA_NOT_USABLE,
                    }
                }
            },
        }
    },
    "BookingGuestNotInBookingException": {
        400: {
            "description": "The guest does not belong to this booking.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "The guest does not belong to this booking.",
                        "errorCode": ErrorCodes.BOOKING_GUEST_NOT_IN_BOOKING,
                    }
                }
            },
        }
    },
    "GuestMediaChangeNotAllowedException": {
        409: {
            "description": "Guest photos and ID images can only be changed while the booking is checked in.",
            "model": ApiErrorResponse[None],
            "content": {
                "application/json": {
                    "example": {
                        "metadata": None,
                        "message": "Guest photos and ID images can only be changed while the booking is checked in.",
                        "errorCode": ErrorCodes.GUEST_MEDIA_CHANGE_NOT_ALLOWED,
                    }
                }
            },
        }
    },
}

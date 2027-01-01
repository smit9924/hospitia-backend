
from booking.exceptions.definitions.base import BaseException
from booking.types.error_codes import ErrorCodes


class OrganizationTypeAlreadyExistsException(BaseException):
    """
    Raised when an organization type with the given name already exists.
    """

    def __init__(
        self,
        message: str = "An organization type with this name already exists."
    ) -> None:
        super().__init__(ErrorCodes.ORGANIZATION_TYPE_ALREADY_EXISTS, message)


class OrganizationTypeHasActiveOrganizationsException(BaseException):
    """
    Raised when attempting to delete an organization type that is still
    referenced by one or more active organizations.
    """

    def __init__(
        self,
        message: str = "Cannot delete an organization type that is still in use."
    ) -> None:
        super().__init__(ErrorCodes.ORGANIZATION_TYPE_HAS_ACTIVE_ORGANIZATIONS, message)


class OrganizationHasActiveDependenciesException(BaseException):
    """
    Raised when attempting to delete an organization that has active
    dependencies (e.g. bookings, properties, payments) that would be
    orphaned by the deletion.
    """

    def __init__(
        self,
        message: str = "Cannot delete an organization with active dependencies."
    ) -> None:
        super().__init__(ErrorCodes.ORGANIZATION_HAS_ACTIVE_DEPENDENCIES, message)


class OrganizationMustHaveActiveOwnerException(BaseException):
    """
    Raised when an operation would leave an organization without at least
    one active OWNER mapping.
    """

    def __init__(
        self,
        message: str = "An organization must always have at least one active owner."
    ) -> None:
        super().__init__(ErrorCodes.ORGANIZATION_MUST_HAVE_ACTIVE_OWNER, message)


class UserRoleMismatchForOrganizationException(BaseException):
    """
    Raised when a selected user does not have the role required for the
    requested organization assignment (e.g. an Admin selects a non-Owner
    user as an organization's Owner).
    """

    def __init__(
        self,
        message: str = "The selected user does not have the required role for this assignment."
    ) -> None:
        super().__init__(ErrorCodes.USER_ROLE_MISMATCH_FOR_ORGANIZATION, message)


class ActiveOrganizationRequiredException(BaseException):
    """
    Raised when an endpoint that requires an active organization receives
    no `X-Active-Organization-Guid` header, or a value that is not a UUID.
    """

    def __init__(
        self,
        message: str = "An active organization is required for this request."
    ) -> None:
        super().__init__(ErrorCodes.ACTIVE_ORGANIZATION_REQUIRED, message)


class CurrencyUnitAlreadyExistsException(BaseException):
    """
    Raised when an active currency unit already uses the requested ISO 4217 alphabetic or numeric code.
    """

    def __init__(
        self,
        message: str = "A currency unit with this code already exists."
    ) -> None:
        super().__init__(ErrorCodes.CURRENCY_UNIT_ALREADY_EXISTS, message)


class CurrencyUnitInUseException(BaseException):
    """
    Raised when attempting to delete a currency unit that is still referenced by an active record (e.g. a room type).
    """

    def __init__(
        self,
        message: str = "Cannot delete a currency unit that is still in use."
    ) -> None:
        super().__init__(ErrorCodes.CURRENCY_UNIT_IN_USE, message)


class RoomAmenityAlreadyExistsException(BaseException):
    """
    Raised when an active room amenity with the same name (case-insensitive) already exists in the same scope, or a custom amenity repeats a default amenity name.
    """

    def __init__(
        self,
        message: str = "A room amenity with this name already exists."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_AMENITY_ALREADY_EXISTS, message)


class RoomAmenityInUseException(BaseException):
    """
    Raised when attempting to delete a room amenity that an active room type still uses.
    """

    def __init__(
        self,
        message: str = "Cannot delete a room amenity that is still in use."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_AMENITY_IN_USE, message)


class RoomTypeAlreadyExistsException(BaseException):
    """
    Raised when an active room type of the same organization already uses the name (case-insensitive).
    """

    def __init__(
        self,
        message: str = "A room type with this name already exists in this organization."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_TYPE_ALREADY_EXISTS, message)


class RoomTypeAmenityNotAvailableException(BaseException):
    """
    Raised when a room type selects an amenity that does not exist, was deleted, or is a custom amenity of another organization.
    """

    def __init__(
        self,
        message: str = "One or more selected amenities are not available for this organization."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_TYPE_AMENITY_NOT_AVAILABLE, message)


class RoomTypeOrganizationRequiredException(BaseException):
    """
    Raised when an admin creates a room type without choosing its organization.
    """

    def __init__(
        self,
        message: str = "Select the organization the room type belongs to."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_TYPE_ORGANIZATION_REQUIRED, message)


class RoomAlreadyExistsException(BaseException):
    """
    Raised when an active room of the same organization already uses the room number (case-insensitive).
    """

    def __init__(
        self,
        message: str = "A room with this number already exists in this organization."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_ALREADY_EXISTS, message)


class RoomOrganizationRequiredException(BaseException):
    """
    Raised when an admin creates a room without choosing its organization.
    """

    def __init__(
        self,
        message: str = "Select the organization the room belongs to."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_ORGANIZATION_REQUIRED, message)


class RoomTypeNotAvailableForRoomException(BaseException):
    """
    Raised when a room selects a room type that does not exist, was deleted, or belongs to another organization.
    """

    def __init__(
        self,
        message: str = "The selected room type is not available for this organization."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_TYPE_NOT_AVAILABLE_FOR_ROOM, message)


class RoomTypeInUseException(BaseException):
    """
    Raised when attempting to delete a room type that active rooms still use.
    """

    def __init__(
        self,
        message: str = "This room type has rooms and cannot be deleted."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_TYPE_IN_USE, message)


class BookingOrganizationRequiredException(BaseException):
    """
    Raised when an admin creates a booking or looks up free rooms without choosing the organization.
    """

    def __init__(
        self,
        message: str = "Select the organization the booking belongs to."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_ORGANIZATION_REQUIRED, message)


class BookingRoomUnavailableException(BaseException):
    """
    Raised when the chosen room is not bookable: it is not available, belongs to another organization, or already has an overlapping confirmed or checked-in booking.
    """

    def __init__(
        self,
        message: str = "This room is not available for the selected dates."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_ROOM_UNAVAILABLE, message)


class BookingGuestCapacityExceededException(BaseException):
    """
    Raised when a booking has more guests (primary + secondary) than its room's capacity.
    """

    def __init__(
        self,
        message: str = "This room does not fit that many guests."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_GUEST_CAPACITY_EXCEEDED, message)


class BookingPrimaryGuestRequiredException(BaseException):
    """
    Raised when a booking has no valid primary guest (phone and ID proof are required for the primary guest).
    """

    def __init__(
        self,
        message: str = "Add the primary guest with a phone number and an ID proof."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_PRIMARY_GUEST_REQUIRED, message)


class BookingInvalidDatesException(BaseException):
    """
    Raised when the stay dates break a booking rule (order, length, how far ahead, or a completed stay that has not ended).
    """

    def __init__(
        self,
        message: str = "The check-in and check-out dates are not valid."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_INVALID_DATES, message)


class BookingInvalidStatusTransitionException(BaseException):
    """
    Raised when a check-in, check-out or cancellation is not allowed from the booking's current status or date.
    """

    def __init__(
        self,
        message: str = "This action is not possible for the booking's current status."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_INVALID_STATUS_TRANSITION, message)


class BookingNotEditableException(BaseException):
    """
    Raised when an update changes fields that the booking's status no longer allows to change.
    """

    def __init__(
        self,
        message: str = "This booking can no longer be changed."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_NOT_EDITABLE, message)


class RoomHasActiveBookingsException(BaseException):
    """
    Raised when deleting a room that still has confirmed or checked-in bookings.
    """

    def __init__(
        self,
        message: str = "This room has active bookings and can't be deleted."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_HAS_ACTIVE_BOOKINGS, message)


class BookingRoomUnderMaintenanceException(BaseException):
    """
    Raised when the newly chosen room of a booking is under maintenance.
    """

    def __init__(
        self,
        message: str = "The room is under maintenance and can't be booked."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_ROOM_UNDER_MAINTENANCE, message)


class BookingRoomOutOfServiceException(BaseException):
    """
    Raised when the newly chosen room of a booking is out of service.
    """

    def __init__(
        self,
        message: str = "The room is out of service and can't be booked."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_ROOM_OUT_OF_SERVICE, message)


class BookingRoomAlreadyBookedException(BaseException):
    """
    Raised when another confirmed or checked-in booking holds the room for part of the stay.
    """

    def __init__(
        self,
        message: str = "The room is already booked for part of these dates."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_ROOM_ALREADY_BOOKED, message)


class BookingStayTooLongException(BaseException):
    """
    Raised when the stay has more nights than a booking allows.
    """

    def __init__(
        self,
        message: str = "The stay is longer than a booking allows."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_STAY_TOO_LONG, message)


class BookingCheckInTooFarAheadException(BaseException):
    """
    Raised when the check-in date is further ahead than bookings are accepted.
    """

    def __init__(
        self,
        message: str = "The check-in date is too far ahead."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_CHECK_IN_TOO_FAR_AHEAD, message)


class BookingCompletedStayNotEndedException(BaseException):
    """
    Raised when a stay recorded as completed has a check-out date after today.
    """

    def __init__(
        self,
        message: str = "Only a stay whose check-out date has passed can be recorded as completed."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_COMPLETED_STAY_NOT_ENDED, message)


class BookingPrimaryGuestDetailsMissingException(BaseException):
    """
    Raised when the primary guest has no phone number or no ID proof.
    """

    def __init__(
        self,
        message: str = "The primary guest needs a phone number and an ID proof."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_PRIMARY_GUEST_DETAILS_MISSING, message)


class BookingGuestIdProofMissingException(BaseException):
    """
    Raised when a secondary guest aged 5 or over on the check-in date has no ID proof.
    """

    def __init__(
        self,
        message: str = "Every guest aged 5 or over needs an ID proof."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_GUEST_ID_PROOF_MISSING, message)


class BookingCheckInTooEarlyException(BaseException):
    """
    Raised when a confirmed booking is checked in before its check-in date.
    """

    def __init__(
        self,
        message: str = "Guests can check in from the check-in date."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_CHECK_IN_TOO_EARLY, message)


class BookingCheckOutTooEarlyException(BaseException):
    """
    Raised when a checked-in booking is checked out on or before its check-in date.
    """

    def __init__(
        self,
        message: str = "Guests can check out from the day after check-in."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_CHECK_OUT_TOO_EARLY, message)


class BookingCheckedInStayLockedException(BaseException):
    """
    Raised when an update changes the room or check-in date of a checked-in booking.
    """

    def __init__(
        self,
        message: str = "The room and check-in date of a checked-in booking can't be changed."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_CHECKED_IN_STAY_LOCKED, message)


class CurrencyUnitNumericCodeAlreadyExistsException(BaseException):
    """
    Raised when another active currency unit already uses the numeric code.
    """

    def __init__(
        self,
        message: str = "A currency unit with this numeric code already exists."
    ) -> None:
        super().__init__(ErrorCodes.CURRENCY_UNIT_NUMERIC_CODE_ALREADY_EXISTS, message)


class RoomAmenityNameUsedByDefaultException(BaseException):
    """
    Raised when a custom room amenity uses the name of a default room amenity.
    """

    def __init__(
        self,
        message: str = "A default room amenity with this name already exists."
    ) -> None:
        super().__init__(ErrorCodes.ROOM_AMENITY_NAME_USED_BY_DEFAULT, message)


class OrganizationHasActiveRoomsException(BaseException):
    """
    Raised when attempting to delete an organization that still has active rooms.
    """

    def __init__(
        self,
        message: str = "Cannot delete an organization that still has active rooms."
    ) -> None:
        super().__init__(ErrorCodes.ORGANIZATION_HAS_ACTIVE_ROOMS, message)


class OrganizationHasActiveRoomTypesException(BaseException):
    """
    Raised when attempting to delete an organization that still has active room types.
    """

    def __init__(
        self,
        message: str = "Cannot delete an organization that still has active room types."
    ) -> None:
        super().__init__(ErrorCodes.ORGANIZATION_HAS_ACTIVE_ROOM_TYPES, message)


class CountryAlreadyExistsException(BaseException):
    """
    Raised when an active country already uses the requested ISO code.
    """

    def __init__(
        self,
        message: str = "A country with this ISO code already exists."
    ) -> None:
        super().__init__(ErrorCodes.COUNTRY_ALREADY_EXISTS, message)


class CountryInUseException(BaseException):
    """
    Raised when attempting to delete a country that contact numbers use.
    """

    def __init__(
        self,
        message: str = "Cannot delete a country that contact numbers use."
    ) -> None:
        super().__init__(ErrorCodes.COUNTRY_IN_USE, message)


class CountryCodesLockedException(BaseException):
    """
    Raised when attempting to change the ISO or dial code of a country that contact numbers use.
    """

    def __init__(
        self,
        message: str = "The ISO code and dial code can't be changed while contact numbers use this country."
    ) -> None:
        super().__init__(ErrorCodes.COUNTRY_CODES_LOCKED, message)


class ContactNumberInvalidLengthException(BaseException):
    """
    Raised when a contact number has too few or too many digits for its country.
    """

    def __init__(
        self,
        message: str = "The contact number doesn't have the right number of digits for its country."
    ) -> None:
        super().__init__(ErrorCodes.CONTACT_NUMBER_INVALID_LENGTH, message)


class BookingCheckInMediaMissingException(BaseException):
    """
    Raised when a check-in does not include a guest photo for every guest and an ID front image for every guest with ID proof details.
    """

    def __init__(
        self,
        message: str = "Add every required guest photo and ID image before checking in."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_CHECK_IN_MEDIA_MISSING, message)


class GuestMediaNotUsableException(BaseException):
    """
    Raised when a media file sent for a guest is unknown, already in use, from another organization, of the wrong category, or listed twice.
    """

    def __init__(
        self,
        message: str = "A file can't be used for this guest."
    ) -> None:
        super().__init__(ErrorCodes.GUEST_MEDIA_NOT_USABLE, message)


class BookingGuestNotInBookingException(BaseException):
    """
    Raised when a guest GUID sent with a booking action is not a guest of that booking.
    """

    def __init__(
        self,
        message: str = "The guest does not belong to this booking."
    ) -> None:
        super().__init__(ErrorCodes.BOOKING_GUEST_NOT_IN_BOOKING, message)


class GuestMediaChangeNotAllowedException(BaseException):
    """
    Raised when a guest's photo or ID image is replaced on a booking that is not checked in.
    """

    def __init__(
        self,
        message: str = "Guest photos and ID images can only be changed while the booking is checked in."
    ) -> None:
        super().__init__(ErrorCodes.GUEST_MEDIA_CHANGE_NOT_ALLOWED, message)

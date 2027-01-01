from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Annotated, Literal, Protocol, Self
from uuid import UUID

from pydantic import (
    BeforeValidator,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from booking.database.models.booking import (
    BOOKING_CANCELLATION_REASON_MAX_LENGTH,
    BOOKING_NOTES_MAX_LENGTH,
    Booking,
)
from booking.database.models.guest_detail import (
    GUEST_EMAIL_MAX_LENGTH,
    GUEST_ID_PROOF_NUMBER_MAX_LENGTH,
    GUEST_ID_PROOF_NUMBER_PATTERN,
    GUEST_MAX_AGE_YEARS,
    GUEST_NAME_MAX_LENGTH,
)
from booking.database.models.room_type import ROOM_TYPE_MAX_CAPACITY
from booking.types.enums import (
    BookingAction,
    BookingStatus,
    Gender,
    GuestMediaType,
    IdProofType,
    UserType,
)
from booking.utils.text_utils import blank_text_to_none, strip_text

from .base_schemas import BaseSchema
from .contact_number_schemas import (
    ContactNumberInput,
    ContactNumberResponse,
    blank_contact_number_to_none,
)
from .currency_unit_schemas import CurrencyUnitOption
from .organization_schemas import AddressInput, AddressResponse, OrganizationReference


def _optional_text(max_length: int) -> object:
    """Build an optional free-text type: trimmed, at most `max_length` characters, blank stored as null."""
    return Annotated[
        Annotated[str, StringConstraints(strip_whitespace=True, max_length=max_length)] | None,
        BeforeValidator(blank_text_to_none),
    ]


_BookingNotes = _optional_text(BOOKING_NOTES_MAX_LENGTH)
_CancellationReason = _optional_text(BOOKING_CANCELLATION_REASON_MAX_LENGTH)

_GuestName = Annotated[
    str,
    BeforeValidator(strip_text),
    StringConstraints(min_length=1, max_length=GUEST_NAME_MAX_LENGTH),
]


class BookingGuestAddressInput(AddressInput):
    """
    Home address of a booking guest: the limits of `AddressInput`, with the
    text trimmed, so blank text counts as missing.
    """

    @field_validator("address_line_1", "city", "state", "country", mode="before")
    @classmethod
    def strip_required_text(cls, value: object) -> object:
        """Trim the required fields, so whitespace alone is rejected."""
        return strip_text(value)

    @field_validator("address_line_2", "landmark", mode="before")
    @classmethod
    def strip_optional_text(cls, value: object) -> object:
        """Trim the optional fields and store blank text as null."""
        return blank_text_to_none(strip_text(value))


class BookingGuestInput(BaseSchema):
    """
    One guest of a booking, as entered in the guest popup.

    `guid` identifies an existing guest of the booking being updated, so it
    keeps its identity; leave it out for a new guest. Contact number and ID
    proof are optional here; the service requires both for the primary guest,
    and an ID proof for every secondary guest aged 5 or over on the check-in date.
    ID proof type and number are given together or not at all.

    The address is required unless `address_same_as_primary` is set: a
    secondary guest linked to the primary guest's address shares it, and any
    address sent for it is ignored.
    """

    guid: UUID | None = None
    first_name: _GuestName
    last_name: _GuestName
    gender: Gender
    date_of_birth: date
    contact_number: Annotated[ContactNumberInput | None, BeforeValidator(blank_contact_number_to_none)] = None
    email: Annotated[
        Annotated[EmailStr, StringConstraints(max_length=GUEST_EMAIL_MAX_LENGTH)] | None,
        BeforeValidator(blank_text_to_none),
    ] = None
    id_proof_type: IdProofType | None = None
    id_proof_number: Annotated[
        Annotated[
            str,
            StringConstraints(
                strip_whitespace=True,
                min_length=1,
                max_length=GUEST_ID_PROOF_NUMBER_MAX_LENGTH,
                pattern=GUEST_ID_PROOF_NUMBER_PATTERN,
            ),
        ]
        | None,
        BeforeValidator(blank_text_to_none),
    ] = None
    address: BookingGuestAddressInput | None = None
    address_same_as_primary: bool = False

    @model_validator(mode="after")
    def check_guest(self) -> Self:
        """Check the date of birth, that ID proof type and number come together, and the address."""
        today = date.today()
        oldest_birth_date = today - timedelta(days=round(GUEST_MAX_AGE_YEARS * 365.25))
        if not oldest_birth_date <= self.date_of_birth <= today:
            raise ValueError("Enter a valid date of birth.")
        if (self.id_proof_type is None) != (self.id_proof_number is None):
            raise ValueError("Enter both the ID proof type and number, or neither.")
        if self.address is None and not self.address_same_as_primary:
            raise ValueError("Enter the address.")
        return self

    @property
    def has_id_proof(self) -> bool:
        """Whether both ID proof fields are filled in."""
        return self.id_proof_type is not None and self.id_proof_number is not None


class BookingStayInput(BaseSchema):
    """
    Booking fields shared by the create and update requests.

    `primary_guest` is optional here so a missing primary guest gets the
    booking's own error (`BookingPrimaryGuestRequiredException`).
    """

    room_guid: UUID
    check_in_date: date
    check_out_date: date
    notes: _BookingNotes = None  # type: ignore[valid-type]
    primary_guest: BookingGuestInput | None = None
    secondary_guests: list[BookingGuestInput] = Field(default_factory=list, max_length=ROOM_TYPE_MAX_CAPACITY - 1)

    @model_validator(mode="after")
    def check_primary_guest_address(self) -> Self:
        """The primary guest has its own address; only secondary guests can be linked to it."""
        if self.primary_guest is not None and self.primary_guest.address_same_as_primary:
            raise ValueError("The primary guest can't use the primary guest's address.")
        return self

    @property
    def guest_count(self) -> int:
        """Number of guests in the request (primary + secondary)."""
        return (1 if self.primary_guest is not None else 0) + len(self.secondary_guests)


class BookingCreateRequest(BookingStayInput):
    """
    Request payload for creating a booking.

    `organization_guid` is read only for admins, who must choose the
    organization; owners and managers book in their active organization.
    `record_as_completed_stay` saves a stay that has already ended directly
    as checked out (back-dated entries).
    """

    organization_guid: UUID | None = None
    record_as_completed_stay: bool = False


class BookingUpdateRequest(BookingStayInput):
    """
    Request payload for updating the booking identified by `guid`.

    The guest lists are complete: guests of the booking left out are
    removed. A booking never moves to another organization.
    """

    guid: UUID


class BookingTransitionRequest(BaseSchema):
    """Request payload for checking in or checking out the booking identified by `guid`."""

    guid: UUID


class GuestMediaInput(BaseSchema):
    """
    A file uploaded through the media library, to link to a guest as their
    photo, ID front or ID back.

    Attributes
    ----------
    guest_guid : UUID
        GUID of the booking guest the file belongs to.
    media_type : GuestMediaType
        Role of the file for the guest: photo, ID front or ID back.
    media_guid : UUID
        GUID of the pending file returned by the media upload endpoint.
    """

    guest_guid: UUID
    media_type: GuestMediaType
    media_guid: UUID


class BookingCheckInRequest(BaseSchema):
    """
    Request payload for checking in the booking identified by `guid`.

    `media` links the uploaded guest photos and ID images to the guests: a
    photo for every guest, and an ID front image (back optional) for every
    guest with ID proof details.

    Attributes
    ----------
    guid : UUID
        GUID of the booking to check in.
    media : list[GuestMediaInput]
        Files to link to the booking's guests, at most one per guest and
        media type. Empty by default.
    """

    guid: UUID
    media: list[GuestMediaInput] = Field(default_factory=list, max_length=ROOM_TYPE_MAX_CAPACITY * len(GuestMediaType))


class GuestMediaReplaceRequest(GuestMediaInput):
    """
    Request payload for replacing (or adding) the photo, ID front or ID back
    of a guest of the checked-in booking identified by `guid`, with a newly
    uploaded file.

    Attributes
    ----------
    guid : UUID
        GUID of the checked-in booking the guest belongs to.
    guest_guid : UUID
        GUID of the guest whose file is replaced or added.
    media_type : GuestMediaType
        Which file to replace or add: photo, ID front or ID back.
    media_guid : UUID
        GUID of the newly uploaded, still pending file.
    """

    guid: UUID


class BookingCancelRequest(BaseSchema):
    """Request payload for cancelling the booking identified by `guid`, with an optional reason."""

    guid: UUID
    reason: _CancellationReason = None  # type: ignore[valid-type]


class UserReference(BaseSchema):
    """Minimal public reference to a user (e.g. who booked or checked in)."""

    guid: UUID
    first_name: str | None
    last_name: str | None


class BookingRoomTypeReference(BaseSchema):
    """The booked room's type and the number of guests it fits."""

    guid: UUID
    name: str
    capacity: int


class BookingRoomReference(BaseSchema):
    """The booked room."""

    guid: UUID
    room_number: str
    floor: int
    room_type: BookingRoomTypeReference


class GuestMediaResponse(BaseSchema):
    """
    A guest's current photo or ID image. The file itself is read only through
    the authorized media content endpoint, using `guid`; no URL is given.

    Attributes
    ----------
    guid : UUID
        GUID of the media file, used to read its content.
    media_type : GuestMediaType
        Role of the file for the guest: photo, ID front or ID back.
    original_file_name : str
        File name as uploaded by the user, shown and used for downloads.
    content_type : str
        MIME type detected from the file's content, e.g. "image/jpeg".
    size_bytes : int
        Size of the stored file in bytes.
    uploaded_at : datetime
        When the file was uploaded.
    uploaded_by : UserReference | None
        User who uploaded the file; null only for files added by the system.
    """

    guid: UUID
    media_type: GuestMediaType
    original_file_name: str
    content_type: str
    size_bytes: int
    uploaded_at: datetime
    uploaded_by: UserReference | None


class BookingGuestResponse(BaseSchema):
    """
    A guest of a booking. `id_proof_number` is masked (e.g. "••••1234") in
    listings and shown in full in the booking details. `media` lists the
    guest's current photo and ID images (booking details only).
    """

    guid: UUID
    first_name: str
    last_name: str
    gender: Gender
    date_of_birth: date
    contact_number: ContactNumberResponse | None
    email: str | None
    id_proof_type: IdProofType | None
    id_proof_number: str | None
    address: AddressResponse
    address_same_as_primary: bool
    media: list[GuestMediaResponse] = Field(default_factory=list)


class BookingPrimaryGuestSummary(BaseSchema):
    """The primary guest as shown in the booking listing (ID number masked)."""

    guid: UUID
    first_name: str
    last_name: str
    contact_number: ContactNumberResponse | None
    id_proof_type: IdProofType | None
    id_proof_number: str | None


class BookingSummaryBase(BaseSchema):
    """Fields shared by the booking listing item and the booking details."""

    guid: UUID
    reference: str
    status: BookingStatus
    organization: OrganizationReference
    room: BookingRoomReference
    check_in_date: date
    check_out_date: date
    nights: int
    guest_count: int
    cost_per_night: Decimal
    total_amount: Decimal
    currency: CurrencyUnitOption
    booked_by: UserReference
    booked_by_role: UserType
    created_at: datetime
    allowed_actions: list[BookingAction]


class BookingListItem(BookingSummaryBase):
    """A booking row of the listing."""

    primary_guest: BookingPrimaryGuestSummary | None


class BookingDetailResponse(BookingSummaryBase):
    """A booking with its guests (ID numbers in full) and its status history."""

    notes: str | None
    updated_at: datetime
    checked_in_at: datetime | None
    checked_in_by: UserReference | None
    checked_out_at: datetime | None
    checked_out_by: UserReference | None
    cancelled_at: datetime | None
    cancelled_by: UserReference | None
    cancellation_reason: str | None
    primary_guest: BookingGuestResponse | None
    secondary_guests: list[BookingGuestResponse]


class BookingListQueryParams(BaseSchema):
    """
    Query parameters for the paginated booking listing endpoint.

    `search_term` matches the booking reference, the primary guest's name or
    phone, or the room number. `statuses` keeps bookings with any of the
    given statuses. `from_date`/`to_date` keep bookings whose stay overlaps
    that range (both inclusive).
    """

    search_term: str | None = None
    statuses: list[BookingStatus] = Field(default_factory=list)
    from_date: date | None = None
    to_date: date | None = None
    page_size: int = Field(default=10, ge=1, le=100)
    sort_by: Literal["checkInDate", "createdAt"] = "checkInDate"
    sort_direction: Literal["asc", "desc"] = "desc"
    page_number: int = Field(default=1, ge=1)

    @model_validator(mode="after")
    def check_date_range(self) -> Self:
        """Make sure the range does not end before it starts."""
        if self.from_date and self.to_date and self.to_date < self.from_date:
            raise ValueError("The end date must not be before the start date.")
        return self


class BookingListResponse(BaseSchema):
    items: list[BookingListItem]
    total_count: int
    page_number: int
    page_size: int


class AvailableRoomsQueryParams(BaseSchema):
    """
    Query parameters for listing the rooms free for a stay.

    `organization_guid` is read only for admins; owners and managers get
    their active organization's rooms. `exclude_booking_guid` ignores the
    booking being edited, so it does not block its own room.
    """

    organization_guid: UUID | None = None
    check_in_date: date
    check_out_date: date
    exclude_booking_guid: UUID | None = None


class AvailableRoomTypeReference(BookingRoomTypeReference):
    """Room type of a free room, with the nightly cost used to price the stay."""

    cost_per_night: Decimal


class AvailableRoom(BaseSchema):
    """A room that can be booked for the requested stay."""

    guid: UUID
    room_number: str
    floor: int
    room_type: AvailableRoomTypeReference
    currency: CurrencyUnitOption


class BookingTodayQueryParams(BaseSchema):
    """`on_date` is the caller's local date; it defaults to the server's (UTC) date."""

    on_date: date | None = None


class BookingTodaySummaryResponse(BaseSchema):
    """
    Today's activity of the active organization.

    `arrivals`: confirmed bookings checking in today; `departures`:
    checked-in bookings checking out today; `in_house`: checked-in bookings.
    """

    arrivals: int
    departures: int
    in_house: int


class RoomOccupancy(BaseSchema):
    """The booking holding a room on the dashboard's date."""

    booking_guid: UUID
    reference: str
    status: BookingStatus
    primary_guest_name: str | None
    check_in_date: date
    check_out_date: date
    is_arriving: bool
    is_departing: bool


class StayLike(Protocol):
    """The booking attributes the occupancy rules read."""

    status: BookingStatus
    check_in_date: date
    check_out_date: date


@dataclass(frozen=True)
class Occupancy[T: StayLike]:
    """
    The booking that occupies a room on a date.

    Attributes
    ----------
    booking : T
        The occupying booking.
    is_arriving : bool
        A confirmed booking checks in on the date.
    is_departing : bool
        A checked-in booking checks out on the date.
    """

    booking: T
    is_arriving: bool
    is_departing: bool


@dataclass(frozen=True)
class BookingStaySnapshot:
    """
    A booking's room and dates before an update, for the update email.

    Attributes
    ----------
    room_number : str
    check_in_date : date
    check_out_date : date
    """

    room_number: str
    check_in_date: date
    check_out_date: date

    @classmethod
    def of(cls, booking: Booking) -> "BookingStaySnapshot":
        """Capture the booking's current room and dates."""
        return cls(
            room_number=booking.room.room_number,
            check_in_date=booking.check_in_date,
            check_out_date=booking.check_out_date,
        )

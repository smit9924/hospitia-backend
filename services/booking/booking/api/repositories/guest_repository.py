from collections.abc import Sequence
from dataclasses import dataclass

from sqlalchemy.orm import selectinload
from sqlmodel import Session, col, delete, select

from booking.database.models.address import Address
from booking.database.models.booking import Booking
from booking.database.models.booking_guest_mapping import BookingGuestMapping
from booking.database.models.contact_number import ContactNumber
from booking.database.models.country import Country
from booking.database.models.guest_detail import GuestDetail
from booking.schemas.booking_schemas import BookingGuestAddressInput, BookingGuestInput
from booking.types.enums import AddressType


@dataclass(frozen=True)
class BookingGuestEntry:
    """
    One guest of a booking to save.

    Attributes
    ----------
    data : BookingGuestInput
        The validated guest fields. `data.guid` names an existing guest of
        the booking to update; otherwise a new guest is created.
    is_primary : bool
        Whether this is the booking's primary guest.
    contact_country : Country | None
        Country of `data.contact_number`; ``None`` without a contact number.
    """

    data: BookingGuestInput
    is_primary: bool
    contact_country: Country | None = None


def list_booking_guests(*, session: Session, booking_ids: Sequence[int]) -> list[BookingGuestMapping]:
    """List the guests of bookings in display order (primary guest first).

    Parameters
    ----------
    session : Session
        Active database session.
    booking_ids : Sequence[int]
        Internal IDs of the bookings.

    Returns
    -------
    list[BookingGuestMapping]
        Mappings with their guest, its address and contact number loaded, ordered by booking then position.
    """
    if not booking_ids:
        return []
    statement = (
        select(BookingGuestMapping)
        .options(
            selectinload(BookingGuestMapping.guest).options(  # type: ignore[arg-type]
                selectinload(GuestDetail.address),  # type: ignore[arg-type]
                selectinload(GuestDetail.contact_number).selectinload(ContactNumber.country),  # type: ignore[arg-type]
            )
        )
        .where(col(BookingGuestMapping.booking_id).in_(booking_ids))
        .order_by(col(BookingGuestMapping.booking_id), col(BookingGuestMapping.position))
    )
    return list(session.exec(statement).all())


def _apply_guest_fields(guest: GuestDetail, data: BookingGuestInput) -> None:
    """Copy the validated guest fields, except the address and contact number, onto a guest row."""
    guest.first_name = data.first_name
    guest.last_name = data.last_name
    guest.gender = data.gender
    guest.date_of_birth = data.date_of_birth
    guest.email = str(data.email) if data.email is not None else None
    guest.id_proof_type = data.id_proof_type
    guest.id_proof_number = data.id_proof_number
    guest.address_same_as_primary = data.address_same_as_primary


def _save_guest_address(
    *,
    session: Session,
    address: Address | None,
    data: BookingGuestAddressInput,
    actor_id: int,
) -> Address:
    """Update a guest's address row, or create one when `address` is None, and flush it."""
    if address is None:
        address = Address(
            **data.model_dump(),
            address_type=AddressType.GUEST,
            created_by=actor_id,  # type: ignore[call-arg]
        )
    else:
        for field, value in data.model_dump().items():
            setattr(address, field, value)
    address.updated_by = actor_id
    session.add(address)
    session.flush()
    return address


def _save_guest_contact_number(*, guest: GuestDetail, entry: BookingGuestEntry, actor_id: int) -> None:
    """Update the guest's contact number row, create it, or unlink it when no number was entered."""
    if entry.data.contact_number is None or entry.contact_country is None:
        guest.contact_number = None
        return
    if guest.contact_number is None:
        guest.contact_number = ContactNumber(
            country=entry.contact_country,
            number=entry.data.contact_number.number,
            created_by=actor_id,  # type: ignore[call-arg]
        )
    else:
        guest.contact_number.country = entry.contact_country
        guest.contact_number.number = entry.data.contact_number.number
    guest.contact_number.updated_by = actor_id


def replace_booking_guests(
    *,
    session: Session,
    booking: Booking,
    guests: Sequence[BookingGuestEntry],
    actor_id: int,
) -> None:
    """Stage the booking's complete guest list without committing.

    Guests of the booking named by GUID are updated in place and keep their
    identity; guests without a known GUID are created; the booking's other
    guests are deleted (a guest belongs to one booking only). The mappings
    are rebuilt in the given order, the primary guest first.

    Guests linked to the primary guest's address share its address row; every
    other guest has a row of its own. Address rows the booking's guests no
    longer use are deleted.

    Every contact number row belongs to one guest; it is deleted when the
    number is cleared or the guest is removed.

    Parameters
    ----------
    session : Session
        Active database session; the caller commits.
    booking : Booking
        The booking, already flushed so it has an ID.
    guests : Sequence[BookingGuestEntry]
        Every guest the booking should have, in display order. The primary
        guest must come first: linked guests share the address saved for it.
    actor_id : int
        Internal ID of the user making the change.
    """
    existing_mappings = list_booking_guests(session=session, booking_ids=[booking.id])  # type: ignore[list-item]
    existing_by_guid = {mapping.guest.guid: mapping.guest for mapping in existing_mappings}
    previous_contact_numbers = [
        mapping.guest.contact_number for mapping in existing_mappings if mapping.guest.contact_number is not None
    ]
    previous_addresses = {mapping.guest.address_id: mapping.guest.address for mapping in existing_mappings}

    # Remove the old mappings first so positions can be reassigned freely.
    session.exec(delete(BookingGuestMapping).where(col(BookingGuestMapping.booking_id) == booking.id))  # type: ignore[call-overload]
    session.flush()

    kept_guest_ids: set[int] = set()
    used_address_ids: set[int] = set()
    used_contact_number_ids: set[int] = set()
    primary_address: Address | None = None
    for position, entry in enumerate(guests):
        guest = existing_by_guid.get(entry.data.guid) if entry.data.guid is not None else None
        if guest is None:
            guest = GuestDetail(
                organization_id=booking.organization_id,
                first_name=entry.data.first_name,
                last_name=entry.data.last_name,
                gender=entry.data.gender,
                date_of_birth=entry.data.date_of_birth,
                created_by=actor_id,  # type: ignore[call-arg]
            )
        _apply_guest_fields(guest, entry.data)
        if entry.data.address_same_as_primary and primary_address is not None:
            guest.address = primary_address
        else:
            # A row already used in this save belongs to another guest (e.g.
            # this guest was linked until now), so this guest gets a new one.
            own_address = previous_addresses.get(guest.address_id)
            guest.address = _save_guest_address(
                session=session,
                address=None if guest.address_id in used_address_ids else own_address,
                data=entry.data.address,  # type: ignore[arg-type]  # required for unlinked guests by the schema
                actor_id=actor_id,
            )
            used_address_ids.add(guest.address.id)  # type: ignore[arg-type]
        if entry.is_primary:
            primary_address = guest.address
        _save_guest_contact_number(guest=guest, entry=entry, actor_id=actor_id)
        guest.updated_by = actor_id
        session.add(guest)
        session.flush()
        if guest.contact_number is not None:
            used_contact_number_ids.add(guest.contact_number.id)  # type: ignore[arg-type]
        kept_guest_ids.add(guest.id)  # type: ignore[arg-type]
        session.add(
            BookingGuestMapping(
                booking_id=booking.id,  # type: ignore[arg-type]
                guest_id=guest.id,  # type: ignore[arg-type]
                is_primary=entry.is_primary,
                position=position,
                created_by=actor_id,  # type: ignore[call-arg]
                updated_by=actor_id,  # type: ignore[call-arg]
            )
        )

    for guest in existing_by_guid.values():
        if guest.id not in kept_guest_ids:
            session.delete(guest)
    # Guests first: an address or contact number can't be deleted while a guest uses it.
    session.flush()
    for contact_number in previous_contact_numbers:
        if contact_number.id not in used_contact_number_ids:
            session.delete(contact_number)
    for address_id, address in previous_addresses.items():
        if address_id not in used_address_ids:
            session.delete(address)
    session.flush()


__all__ = [
    "BookingGuestEntry",
    "list_booking_guests",
    "replace_booking_guests",
]

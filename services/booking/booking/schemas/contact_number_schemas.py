from typing import Annotated
from uuid import UUID

from pydantic import BeforeValidator, StringConstraints

from booking.database.models.country import CONTACT_NUMBER_MAX_DIGITS
from booking.utils.text_utils import strip_phone_separators

from .base_schemas import BaseSchema
from .country_schemas import CountryReference


class ContactNumberInput(BaseSchema):
    """
    A contact number as entered: the chosen country and the number without
    its dial code. Spaces, hyphens and parentheses are removed; anything else
    but digits is rejected. The country's length rule is checked by the service.
    """

    country_guid: UUID
    number: Annotated[
        str,
        BeforeValidator(strip_phone_separators),
        StringConstraints(pattern=rf"^[0-9]{{1,{CONTACT_NUMBER_MAX_DIGITS}}}$"),
    ]


class ContactNumberResponse(BaseSchema):
    """A saved contact number: digits only, with the country that holds its dial code."""

    guid: UUID
    number: str
    country: CountryReference


def blank_contact_number_to_none(value: object) -> object:
    """Treat a contact number without digits as "not provided", even when a country is chosen.

    Parameters
    ----------
    value : object
        Raw `ContactNumberInput` value.

    Returns
    -------
    object
        ``None`` when the number is missing or blank, otherwise the value unchanged.
    """
    if isinstance(value, dict):
        number = strip_phone_separators(value.get("number"))
        if number is None or number == "":
            return None
    return value

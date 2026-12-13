from datetime import datetime
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import BeforeValidator, Field, StringConstraints, model_validator

from booking.database.models.country import (
    CONTACT_NUMBER_MAX_DIGITS,
    COUNTRY_NAME_MAX_LENGTH,
)
from booking.utils.text_utils import strip_and_uppercase_text, strip_text

from .base_schemas import BaseSchema


class CountryCreateRequest(BaseSchema):
    """
    Request payload for creating a country.

    `iso_code` is normalized to uppercase, so "in" is stored as "IN". The
    digit limits count a contact number without its dial code.
    """

    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=COUNTRY_NAME_MAX_LENGTH)]
    # ISO 3166-1 alpha-2 code: two letters, stored uppercase ("in" -> "IN").
    iso_code: Annotated[str, BeforeValidator(strip_and_uppercase_text), StringConstraints(pattern=r"^[A-Z]{2}$")]
    # Country calling code without "+": one to three digits, no leading zero.
    dial_code: Annotated[str, BeforeValidator(strip_text), StringConstraints(pattern=r"^[1-9][0-9]{0,2}$")]
    contact_number_min_digits: int = Field(ge=1, le=CONTACT_NUMBER_MAX_DIGITS)
    contact_number_max_digits: int = Field(ge=1, le=CONTACT_NUMBER_MAX_DIGITS)

    @model_validator(mode="after")
    def check_contact_number_digits(self) -> Self:
        """Check the digit range and the E.164 limit for dial code and number together."""
        if self.contact_number_min_digits > self.contact_number_max_digits:
            raise ValueError("The minimum digits can't be more than the maximum digits.")
        if len(self.dial_code) + self.contact_number_max_digits > CONTACT_NUMBER_MAX_DIGITS:
            raise ValueError(f"The dial code and number together can have at most {CONTACT_NUMBER_MAX_DIGITS} digits.")
        return self


class CountryUpdateRequest(CountryCreateRequest):
    """
    Request payload for updating the country identified by `guid`.
    Takes the same fields as `CountryCreateRequest`.
    """

    guid: UUID


class CountryReference(BaseSchema):
    """The country of a contact number: what is needed to show the number."""

    guid: UUID
    iso_code: str
    name: str
    dial_code: str


class CountryOption(CountryReference):
    """Country used to fill country code drop-downs, with its contact number length."""

    contact_number_min_digits: int
    contact_number_max_digits: int


class CountryResponse(CountryOption):
    """A country as returned by the country management APIs."""

    created_at: datetime
    updated_at: datetime


class CountryDetailResponse(CountryResponse):
    """
    A single country. While `is_in_use` (a contact number references it), its
    ISO code and dial code can't be changed and it can't be deleted.
    """

    is_in_use: bool


class CountryListQueryParams(BaseSchema):
    """
    Query parameters for the paginated country listing endpoint.
    `search_term` matches the name, ISO code or dial code (with or without "+").
    """

    search_term: str | None = None
    page_size: int = Field(default=10, ge=1, le=100)
    sort_by: Literal["name", "isoCode", "dialCode", "createdAt", "updatedAt"] = "name"
    sort_direction: Literal["asc", "desc"] = "asc"
    page_number: int = Field(default=1, ge=1)


class CountryListResponse(BaseSchema):
    items: list[CountryResponse]
    total_count: int
    page_number: int
    page_size: int

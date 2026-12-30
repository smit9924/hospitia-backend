from sqlalchemy import CheckConstraint
from sqlmodel import Field

from booking.types.constants import DOMAIN_NAME_MAX_LENGTH

from .base import SQLModel
from .mixins import AuditMixin, GUIDMixin


class DomainName(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model for a subdomain label, such as `sunrise-pune` in
    `sunrise-pune.hospitia.in`.

    A name is either reserved by the platform (never assigned) or assigned
    to one organization through `organization_domain_name_mappings`.
    Names are never renamed or reused once assigned.

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier. Also the storage folder of the organization's
        website files.
    name : str
        The lowercase label only, without the site suffix. Unique.
    is_reserved : bool
        Whether the platform reserves the name, so no organization can use it.
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin`.
    """

    __tablename__ = "domain_names"  # type: ignore
    __table_args__ = (CheckConstraint("name = lower(name)", name="ck_domain_names_name_lowercase"),)

    id: int | None = Field(default=None, primary_key=True, index=True)
    name: str = Field(max_length=DOMAIN_NAME_MAX_LENGTH, nullable=False, unique=True)
    is_reserved: bool = Field(default=False, nullable=False, index=True)


__all__ = [
    "DomainName",
]

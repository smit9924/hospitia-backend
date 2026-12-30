from sqlmodel import Field, Relationship

from .base import SQLModel
from .domain_name import DomainName
from .mixins import AuditMixin, GUIDMixin
from .organization import Organization


class OrganizationDomainNameMapping(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model assigning a domain name to an organization.

    Created in the same transaction as the organization and never changed:
    an organization has exactly one name, and a name belongs to at most one
    organization.

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier.
    organization_id : int
        Foreign key to `organizations.id`. Unique. Deletion is restricted
        (organizations are soft-deleted).
    domain_name_id : int
        Foreign key to `domain_names.id`. Unique. Deletion is restricted.
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin`.
    """

    __tablename__ = "organization_domain_name_mappings"  # type: ignore

    id: int | None = Field(default=None, primary_key=True, index=True)
    organization_id: int = Field(
        foreign_key="organizations.id", nullable=False, unique=True, index=True, ondelete="RESTRICT"
    )
    domain_name_id: int = Field(
        foreign_key="domain_names.id", nullable=False, unique=True, index=True, ondelete="RESTRICT"
    )

    organization: Organization = Relationship()
    domain_name: DomainName = Relationship()


__all__ = [
    "OrganizationDomainNameMapping",
]

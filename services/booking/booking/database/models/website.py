from sqlmodel import Field, Relationship

from .base import SQLModel
from .mixins import AuditMixin, GUIDMixin
from .organization import Organization


class Website(AuditMixin, GUIDMixin, SQLModel, table=True):
    """
    Database model for an organization's website.

    The website's content lives in its versions (`website_versions`): one
    working draft, at most one published version and the archived earlier
    ones. Its address is the organization's domain name
    (`organization_domain_name_mappings`).

    Attributes
    ----------
    id : int | None
        Primary key identifier (internal use only).
    guid : uuid.UUID
        Public identifier.
    organization_id : int
        Foreign key to `organizations.id`. Unique: one website per
        organization. Deletion is restricted.
    has_unpublished_changes : bool
        Whether the draft changed since the last publish (true until the
        first publish).
    created_at, updated_at, created_by, updated_by
        Audit fields, see `AuditMixin`.
    """

    __tablename__ = "websites"  # type: ignore

    id: int | None = Field(default=None, primary_key=True, index=True)
    organization_id: int = Field(
        foreign_key="organizations.id", nullable=False, unique=True, index=True, ondelete="RESTRICT"
    )
    has_unpublished_changes: bool = Field(default=True, nullable=False)

    organization: Organization = Relationship()


__all__ = [
    "Website",
]

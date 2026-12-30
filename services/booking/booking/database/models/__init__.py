# Import all database model modules here.
# Each module exposes its models through __all__, ensuring they are loaded
# and their tables are registered in SQLModel.metadata.
# This is required for automatic schema generation, migrations, and metadata discovery.
from .address import *  # noqa: F403
from .base import SQLModel
from .booking import *  # noqa: F403
from .booking_guest_mapping import *  # noqa: F403
from .contact_number import *  # noqa: F403
from .country import *  # noqa: F403
from .currency_unit import *  # noqa: F403
from .domain_name import *  # noqa: F403
from .guest_detail import *  # noqa: F403
from .guest_media_mapping import *  # noqa: F403
from .media_library import *  # noqa: F403
from .organization import *  # noqa: F403
from .organization_domain_name_mapping import *  # noqa: F403
from .organization_type import *  # noqa: F403
from .organization_user_mapping import *  # noqa: F403
from .room import *  # noqa: F403
from .room_amenity import *  # noqa: F403
from .room_type import *  # noqa: F403
from .room_type_amenity_mapping import *  # noqa: F403
from .users import *  # noqa: F403
from .website import *  # noqa: F403
from .website_asset import *  # noqa: F403
from .website_version import *  # noqa: F403

__all__ = ["SQLModel"]

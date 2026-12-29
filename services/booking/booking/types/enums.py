from enum import IntEnum, StrEnum


class UserType(IntEnum):
    """
    User role types for role-based access control (RBAC).

    This enum defines user permission levels in the system hierarchy.
    Values are stored as integers in the database for efficiency.

    Attributes
    ----------
    ADMIN : int
        System administrator with full access to all features and settings.
        Can manage all users, content, and system configurations.
        Value: 1
    OWNER : int
        Business or organization owner with elevated privileges. Can manage
        organizational settings and create users under organization.
        Value: 2
    MANAGER : int
        Manager role with permissions to oversee specific areas or teams.
        Can manage customers and content within their assigned scope.
        Value: 3
    CUSTOMER : int
        End user or client with standard access to services and features.
        Value: 4
    """
    ADMIN = 1
    OWNER = 2
    MANAGER = 3
    CUSTOMER = 4

class OrganizationRole(IntEnum):
    """
    Role of a user within an organization, derived from the user's
    ``usersreplica`` record.

    Attributes
    ----------
    OWNER : int
        Owns the organization. Every organization must have at least one
        active OWNER mapping at all times.
        Value: 1
    MANAGER : int
        Delegated day-to-day management access to the organization, granted
        by an Admin or Owner. Read-only with respect to organization
        create/update/delete operations.
        Value: 2

    Notes
    -----
    Values differ from `UserType` (the role stored on ``usersreplica``), so
    never compare the two directly; convert with `user_type` /
    `from_user_type` instead.
    """
    OWNER = 1
    MANAGER = 2

    @property
    def user_type(self) -> UserType:
        """`UserType` a user must hold to fill this organization role."""
        if self is OrganizationRole.OWNER:
            return UserType.OWNER
        return UserType.MANAGER

    @classmethod
    def from_user_type(cls, user_type: UserType) -> "OrganizationRole":
        """
        Resolve the organization role for a user's `UserType`.

        Raises
        ------
        ValueError
            If the user type has no organization role (e.g. ADMIN, CUSTOMER).
        """
        if user_type == UserType.OWNER:
            return cls.OWNER
        if user_type == UserType.MANAGER:
            return cls.MANAGER
        raise ValueError(f"UserType {user_type!r} has no organization role.")


class TokenType(IntEnum):
    """
    JWT token types for distinguishing access and refresh tokens.

    This enum defines the purpose of JWT tokens issued by the authentication
    system. Values are stored as integers in the database for efficiency.

    Attributes
    ----------
    ACCESS : int
        Access token used for authenticating API requests. Short-lived token
        that grants access to protected resources.
        Value: 1
    REFRESH : int
        Refresh token used to obtain new access tokens after expiration.
        Long-lived token that can be securely stored by clients.
        Value: 2
    """
    ACCESS = 1
    REFRESH = 2


class EnvironmentName(StrEnum):
    """Runtime environment that selects logging handlers and related behaviour."""

    LOCAL = "local"
    PRODUCTION = "production"


class FileStorageType(StrEnum):
    """
    File storage backend selected by `FILE_STORAGE_TYPE`.

    Attributes
    ----------
    LOCAL : str
        Files on the local filesystem, served by nginx (`files.localhost`).
        Development only; refused when `ENVIRONMENT=production`.
    S3 : str
        Files in a private AWS S3 bucket.
    """

    LOCAL = "local"
    S3 = "s3"


class BookingStorageBasePath(StrEnum):
    """
    Prefix of every stored object key of the booking service, one per
    `EnvironmentName`, so production and local data never mix in one
    bucket or folder. Resolved by `booking.storage.utils.get_storage_base_path`.

    Attributes
    ----------
    LOCAL : str
        Base path for `EnvironmentName.LOCAL`.
    PRODUCTION : str
        Base path for `EnvironmentName.PRODUCTION`.
    """

    LOCAL = "local/booking"
    PRODUCTION = "prod/booking"


class LogFormatName(StrEnum):
    """Log line encoding written to stdout and, locally, to the log file."""

    CONSOLE = "console"
    JSON = "json"


class LogLevelName(StrEnum):
    """Python logging levels accepted by LOG_LEVEL."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class RoomStatus(StrEnum):
    """
    Operational status of a room. Stored as text in `rooms.status`.

    Attributes
    ----------
    AVAILABLE : str
        The room can be used. Default for new rooms.
    UNDER_MAINTENANCE : str
        The room is temporarily unusable (cleaning, repairs).
    OUT_OF_SERVICE : str
        The room is not in use until further notice.
    """

    AVAILABLE = "available"
    UNDER_MAINTENANCE = "under_maintenance"
    OUT_OF_SERVICE = "out_of_service"


class AddressType(StrEnum):
    """
    What an address belongs to. Stored as text in `addresses.address_type`.

    Attributes
    ----------
    ORGANIZATION : str
        The address of an organization.
    GUEST : str
        The home address of one or more guests of a booking.
    """

    ORGANIZATION = "organization"
    GUEST = "guest"


class BookingStatus(StrEnum):
    """
    Lifecycle status of a booking. Stored as text in `bookings.status`.

    Allowed transitions: CONFIRMED -> CHECKED_IN -> CHECKED_OUT, and
    CONFIRMED -> CANCELLED. CHECKED_OUT and CANCELLED are final.

    Attributes
    ----------
    CONFIRMED : str
        The stay is booked. Default for new bookings.
    CHECKED_IN : str
        The guests have arrived and are in house.
    CHECKED_OUT : str
        The stay has ended.
    CANCELLED : str
        The booking was withdrawn; its room is free again for its dates.
    """

    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    CHECKED_OUT = "checked_out"
    CANCELLED = "cancelled"


class Gender(StrEnum):
    """
    Gender of a booking guest. Stored as text in `guest_details.gender`.

    Attributes
    ----------
    MALE : str
    FEMALE : str
    OTHER : str
    """

    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class IdProofType(StrEnum):
    """
    Kind of identity document recorded for a booking guest. Stored as text
    in `guest_details.id_proof_type`.

    Attributes
    ----------
    AADHAAR : str
    PASSPORT : str
    DRIVING_LICENCE : str
    VOTER_ID : str
    OTHER : str
    """

    AADHAAR = "aadhaar"
    PASSPORT = "passport"
    DRIVING_LICENCE = "driving_licence"
    VOTER_ID = "voter_id"
    OTHER = "other"


class BookingAction(StrEnum):
    """
    Actions a booking's current status and dates allow, returned to clients
    so they only offer what the API will accept.

    Attributes
    ----------
    EDIT : str
    CHECK_IN : str
    CHECK_OUT : str
    CANCEL : str
    """

    EDIT = "edit"
    CHECK_IN = "check_in"
    CHECK_OUT = "check_out"
    CANCEL = "cancel"

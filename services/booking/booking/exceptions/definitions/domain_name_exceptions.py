from booking.exceptions.definitions.base import BaseException
from booking.types.error_codes import ErrorCodes

# Exceptions of the domain-name module (booking.api.services.domain_name_service).
# Messages never contain storage keys or page content.


class DomainNameInvalidException(BaseException):
    """
    Raised when a subdomain does not follow the naming rules.
    """

    def __init__(
        self,
        message: str = "The web address is not valid."
    ) -> None:
        super().__init__(ErrorCodes.DOMAIN_NAME_INVALID, message)


class DomainNameTakenException(BaseException):
    """
    Raised when a subdomain is already assigned to an organization or already exists.
    """

    def __init__(
        self,
        message: str = "This web address is already taken."
    ) -> None:
        super().__init__(ErrorCodes.DOMAIN_NAME_TAKEN, message)


class DomainNameReservedException(BaseException):
    """
    Raised when a subdomain is reserved by the platform.
    """

    def __init__(
        self,
        message: str = "This web address is reserved."
    ) -> None:
        super().__init__(ErrorCodes.DOMAIN_NAME_RESERVED, message)


class DomainNameRequiredException(BaseException):
    """
    Raised when an organization is created without a subdomain.
    """

    def __init__(
        self,
        message: str = "Choose a web address for the organization."
    ) -> None:
        super().__init__(ErrorCodes.DOMAIN_NAME_REQUIRED, message)


class DomainNameNotFoundException(BaseException):
    """
    Raised when a domain name GUID does not exist.
    """

    def __init__(
        self,
        message: str = "The web address was not found."
    ) -> None:
        super().__init__(ErrorCodes.DOMAIN_NAME_NOT_FOUND, message)


class DomainNameNotReservedException(BaseException):
    """
    Raised when an admin removes a reservation from a name that is not reserved.
    """

    def __init__(
        self,
        message: str = "This web address is not reserved."
    ) -> None:
        super().__init__(ErrorCodes.DOMAIN_NAME_NOT_RESERVED, message)


class DomainNameAssignedException(BaseException):
    """
    Raised when an admin removes a reserved name that is assigned to an organization.
    """

    def __init__(
        self,
        message: str = "This web address belongs to an organization."
    ) -> None:
        super().__init__(ErrorCodes.DOMAIN_NAME_ASSIGNED, message)

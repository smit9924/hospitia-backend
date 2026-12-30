from booking.exceptions.definitions.base import BaseException
from booking.types.error_codes import ErrorCodes

# Exceptions of the website module (booking.api.services.website_service and public_website_service).
# Messages never contain storage keys or page content.


class OrganizationSubdomainMissingException(BaseException):
    """
    Raised when a website action is used for an organization without a subdomain.
    """

    def __init__(
        self,
        message: str = "The organization has no web address."
    ) -> None:
        super().__init__(ErrorCodes.ORGANIZATION_SUBDOMAIN_MISSING, message)


class WebsiteNotFoundException(BaseException):
    """
    Raised when a website action is used before the website is created.
    """

    def __init__(
        self,
        message: str = "The organization has no website yet."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_NOT_FOUND, message)


class WebsiteAlreadyExistsException(BaseException):
    """
    Raised when a website is created for an organization that already has one.
    """

    def __init__(
        self,
        message: str = "The organization already has a website."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_ALREADY_EXISTS, message)


class WebsiteDraftConflictException(BaseException):
    """
    Raised when a draft is saved from an outdated revision.
    """

    def __init__(
        self,
        message: str = "The draft was changed elsewhere. Reload it before saving."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_DRAFT_CONFLICT, message)


class WebsiteNothingToPublishException(BaseException):
    """
    Raised when a website is published without changes since the last publish.
    """

    def __init__(
        self,
        message: str = "The draft has no changes to publish."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_NOTHING_TO_PUBLISH, message)


class WebsiteVersionNotFoundException(BaseException):
    """
    Raised when a version GUID does not belong to the website.
    """

    def __init__(
        self,
        message: str = "The website version was not found."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_VERSION_NOT_FOUND, message)


class WebsiteContentTooLargeException(BaseException):
    """
    Raised when saved website content is larger than `WEBSITE_CONTENT_MAX_BYTES`.
    """

    def __init__(
        self,
        message: str = "The website content is larger than the allowed size."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_CONTENT_TOO_LARGE, message)


class WebsiteContentNotAllowedException(BaseException):
    """
    Raised when saved website HTML contains scripts, `javascript:` URLs or inline event handlers.
    """

    def __init__(
        self,
        message: str = "The website content contains scripts or event handlers, which are not allowed."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_CONTENT_NOT_ALLOWED, message)


class WebsiteAssetTypeNotAllowedException(BaseException):
    """
    Raised when an uploaded website asset is not a JPEG, PNG or WebP image.
    """

    def __init__(
        self,
        message: str = "Use a JPEG, PNG or WebP image."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_ASSET_TYPE_NOT_ALLOWED, message)


class WebsiteAssetTooLargeException(BaseException):
    """
    Raised when an uploaded website asset is larger than `WEBSITE_ASSET_MAX_FILE_SIZE_BYTES`.
    """

    def __init__(
        self,
        message: str = "The image is larger than the allowed size."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_ASSET_TOO_LARGE, message)


class WebsiteAssetEmptyException(BaseException):
    """
    Raised when an uploaded website asset has no content.
    """

    def __init__(
        self,
        message: str = "The image is empty."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_ASSET_EMPTY, message)


class PublicSiteNotFoundException(BaseException):
    """
    Raised when a public site is requested for an unknown or reserved subdomain or an inactive organization.
    """

    def __init__(
        self,
        message: str = "There is no website at this address."
    ) -> None:
        super().__init__(ErrorCodes.PUBLIC_SITE_NOT_FOUND, message)


class PublicSiteNotPublishedException(BaseException):
    """
    Raised when a public site is requested for an organization without a published version.
    """

    def __init__(
        self,
        message: str = "This website has not been published yet."
    ) -> None:
        super().__init__(ErrorCodes.PUBLIC_SITE_NOT_PUBLISHED, message)


class PublicSiteAssetNotFoundException(BaseException):
    """
    Raised when a public website asset does not exist for the subdomain.
    """

    def __init__(
        self,
        message: str = "The image was not found."
    ) -> None:
        super().__init__(ErrorCodes.PUBLIC_SITE_ASSET_NOT_FOUND, message)


class WebsiteOrganizationRequiredException(BaseException):
    """
    Raised when an admin uses a website action without choosing the organization.
    """

    def __init__(
        self,
        message: str = "Choose the organization whose website to manage."
    ) -> None:
        super().__init__(ErrorCodes.WEBSITE_ORGANIZATION_REQUIRED, message)

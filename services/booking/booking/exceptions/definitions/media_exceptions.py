from booking.exceptions.definitions.base import BaseException
from booking.types.error_codes import ErrorCodes

# Exceptions of the media module (booking.api.services.media_service).
# Messages never contain storage keys, paths or file names.


class MediaFileTooLargeException(BaseException):
    """
    Raised when an uploaded media file is larger than `MEDIA_MAX_FILE_SIZE_BYTES`.
    """

    def __init__(
        self,
        message: str = "The file is larger than the allowed size."
    ) -> None:
        super().__init__(ErrorCodes.MEDIA_FILE_TOO_LARGE, message)


class MediaFileTypeNotAllowedException(BaseException):
    """
    Raised when an uploaded file's content is not one of the types allowed for its media category.
    """

    def __init__(
        self,
        message: str = "This file type is not allowed here."
    ) -> None:
        super().__init__(ErrorCodes.MEDIA_FILE_TYPE_NOT_ALLOWED, message)


class MediaFileEmptyException(BaseException):
    """
    Raised when an uploaded media file has no content.
    """

    def __init__(
        self,
        message: str = "The file is empty."
    ) -> None:
        super().__init__(ErrorCodes.MEDIA_FILE_EMPTY, message)


class MediaNotFoundException(BaseException):
    """
    Raised when a media file does not exist, belongs to another organization, or can't be read in its current status.
    """

    def __init__(
        self,
        message: str = "The requested file was not found."
    ) -> None:
        super().__init__(ErrorCodes.MEDIA_NOT_FOUND, message)


class MediaOrganizationRequiredException(BaseException):
    """
    Raised when an admin uploads a media file without choosing its organization.
    """

    def __init__(
        self,
        message: str = "Choose the organization the file belongs to."
    ) -> None:
        super().__init__(ErrorCodes.MEDIA_ORGANIZATION_REQUIRED, message)

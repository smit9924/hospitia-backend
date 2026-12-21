from booking.exceptions.definitions.base import BaseException
from booking.types.error_codes import ErrorCodes

# User-facing messages never contain bucket names, filesystem paths, the
# environment base path or credentials. Details belong in the logs only.


class StoredFileNotFoundException(BaseException):
    """
    Raised when a requested file does not exist in the file storage.
    """

    def __init__(
        self,
        message: str = "The requested file was not found."
    ) -> None:
        super().__init__(ErrorCodes.STORED_FILE_NOT_FOUND, message)


class FileAlreadyExistsException(BaseException):
    """
    Raised when a file is written without `overwrite` to a key that already
    holds a file.
    """

    def __init__(
        self,
        message: str = "A file already exists at the given location."
    ) -> None:
        super().__init__(ErrorCodes.STORED_FILE_ALREADY_EXISTS, message)


class InvalidFileKeyException(BaseException):
    """
    Raised when a file key or prefix is empty, absolute, contains path
    traversal or unsupported characters, or is too long.
    """

    def __init__(
        self,
        message: str = "The file key is invalid."
    ) -> None:
        super().__init__(ErrorCodes.STORED_FILE_KEY_INVALID, message)


class StorageOperationException(BaseException):
    """
    Raised when the storage backend fails to complete an operation for a
    reason other than a missing or existing file.
    """

    def __init__(
        self,
        message: str = "The file operation could not be completed."
    ) -> None:
        super().__init__(ErrorCodes.FILE_STORAGE_OPERATION_FAILED, message)


class StorageUnavailableException(BaseException):
    """
    Raised when the storage backend cannot be reached or is not usable with
    the configured settings (for example a wrong bucket or bad credentials).
    """

    def __init__(
        self,
        message: str = "The file storage is currently unavailable."
    ) -> None:
        super().__init__(ErrorCodes.FILE_STORAGE_UNAVAILABLE, message)

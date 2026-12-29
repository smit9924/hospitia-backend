from fastapi import Request, status
from fastapi.responses import JSONResponse

from booking.exceptions.definitions.storage_exceptions import (
    FileAlreadyExistsException,
    InvalidFileKeyException,
    StorageOperationException,
    StorageUnavailableException,
    StoredFileNotFoundException,
)
from booking.schemas.common_schemas import ApiErrorResponse


def stored_file_not_found_exception_handler(
    _request: Request,
    exc: StoredFileNotFoundException,
) -> JSONResponse:
    """
    Handle stored file not found exceptions.

    Description
    -----------
    Generates a standardized API error response when a requested file does not exist in the file storage.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : StoredFileNotFoundException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 404 Not Found response with a structured error payload describing
        the missing file.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=response.model_dump(),
    )


def file_already_exists_exception_handler(
    _request: Request,
    exc: FileAlreadyExistsException,
) -> JSONResponse:
    """
    Handle file already exists exceptions.

    Description
    -----------
    Generates a standardized API error response when a file is written without overwrite to a key that already holds a file.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : FileAlreadyExistsException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 409 Conflict response with a structured error payload describing
        the conflicting file.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=response.model_dump(),
    )


def invalid_file_key_exception_handler(
    _request: Request,
    exc: InvalidFileKeyException,
) -> JSONResponse:
    """
    Handle invalid file key exceptions.

    Description
    -----------
    Generates a standardized API error response when a file key or prefix is invalid.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : InvalidFileKeyException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 400 Bad Request response with a structured error payload describing
        the invalid file key.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=response.model_dump(),
    )


def storage_operation_exception_handler(
    _request: Request,
    exc: StorageOperationException,
) -> JSONResponse:
    """
    Handle file storage operation exceptions.

    Description
    -----------
    Generates a standardized API error response when the storage backend fails to complete an operation.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : StorageOperationException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 500 Internal Server Error response with a structured error payload describing
        the failed file operation.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump(),
    )


def storage_unavailable_exception_handler(
    _request: Request,
    exc: StorageUnavailableException,
) -> JSONResponse:
    """
    Handle file storage unavailable exceptions.

    Description
    -----------
    Generates a standardized API error response when the storage backend cannot be reached.

    Parameters
    ----------
    _request : Request
        The incoming FastAPI request object.
    exc : StorageUnavailableException
        Exception containing the error code and user-facing message.

    Returns
    -------
    JSONResponse
        HTTP 503 Service Unavailable response with a structured error payload describing
        the unavailable file storage.
    """

    response = ApiErrorResponse(
        metadata=None,
        errorCode=exc.errorCode,
        message=exc.message,
    )

    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=response.model_dump(),
    )

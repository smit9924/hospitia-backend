import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from booking.exceptions.definitions.base import BaseException as BookingBaseException
from booking.exceptions.definitions.storage_exceptions import (
    FileAlreadyExistsException,
    InvalidFileKeyException,
    StorageOperationException,
    StorageUnavailableException,
    StoredFileNotFoundException,
)
from booking.exceptions.registry import get_exception_handlers
from booking.types.error_codes import ErrorCodes

CASES = [
    (StoredFileNotFoundException, 404, ErrorCodes.STORED_FILE_NOT_FOUND),
    (FileAlreadyExistsException, 409, ErrorCodes.STORED_FILE_ALREADY_EXISTS),
    (InvalidFileKeyException, 400, ErrorCodes.STORED_FILE_KEY_INVALID),
    (StorageOperationException, 500, ErrorCodes.FILE_STORAGE_OPERATION_FAILED),
    (StorageUnavailableException, 503, ErrorCodes.FILE_STORAGE_UNAVAILABLE),
]


def build_client(exception_type: type[BookingBaseException]) -> TestClient:
    app = FastAPI(exception_handlers=get_exception_handlers())

    @app.get("/raise")
    def raise_route() -> None:
        raise exception_type()

    return TestClient(app)


@pytest.mark.parametrize(("exception_type", "status_code", "error_code"), CASES)
def test_storage_exceptions_map_to_status_and_error_code(
    exception_type: type[BookingBaseException], status_code: int, error_code: ErrorCodes
) -> None:
    response = build_client(exception_type).get("/raise")

    assert response.status_code == status_code
    body = response.json()
    assert body["errorCode"] == error_code
    for leaked in ("bucket", "/srv", "booking/", "prod/", "local/"):
        assert leaked not in body["message"].lower()

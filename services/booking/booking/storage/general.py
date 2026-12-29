from booking.core.config import settings
from booking.storage.base import FileStorage
from booking.storage.local.storage import LocalFileStorage
from booking.storage.s3.storage import S3FileStorage
from booking.storage.utils import get_storage_base_path
from booking.types.enums import FileStorageType

_file_storage: FileStorage | None = None


def _required[T](value: T | None, name: str) -> T:
    """
    Return a setting that the settings validator guarantees for the selected
    storage type, or fail loudly if it is missing anyway.
    """

    if value is None:
        raise ValueError(f"Missing file storage setting: {name}")
    return value


def _create_file_storage() -> FileStorage:
    """
    Build the file storage selected by `FILE_STORAGE_TYPE`.

    Raises:
        ValueError: If the configured type is not supported or a required
            setting is missing.
    """

    base_path = get_storage_base_path(settings.ENVIRONMENT)
    storage_type = settings.FILE_STORAGE_TYPE

    if storage_type == FileStorageType.LOCAL:
        return LocalFileStorage(
            base_path=base_path,
            presigned_url_expiry_seconds=settings.FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS,
            root_dir=_required(settings.FILE_STORAGE_LOCAL_ROOT_DIR, "FILE_STORAGE_LOCAL_ROOT_DIR"),
            base_url=_required(settings.FILE_STORAGE_LOCAL_BASE_URL, "FILE_STORAGE_LOCAL_BASE_URL"),
        )

    if storage_type == FileStorageType.S3:
        return S3FileStorage(
            base_path=base_path,
            presigned_url_expiry_seconds=settings.FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS,
            bucket=_required(settings.FILE_STORAGE_S3_BUCKET, "FILE_STORAGE_S3_BUCKET"),
            region=_required(settings.FILE_STORAGE_S3_REGION, "FILE_STORAGE_S3_REGION"),
            access_key_id=_required(settings.FILE_STORAGE_S3_ACCESS_KEY_ID, "FILE_STORAGE_S3_ACCESS_KEY_ID"),
            secret_access_key=_required(
                settings.FILE_STORAGE_S3_SECRET_ACCESS_KEY, "FILE_STORAGE_S3_SECRET_ACCESS_KEY"
            ).get_secret_value(),
        )

    raise ValueError(f"Unsupported file storage type: {storage_type}")


def get_file_storage() -> FileStorage:
    """
    Gets the singleton file storage instance.

    Creates the file storage selected by `FILE_STORAGE_TYPE` on first access
    and returns the same instance for subsequent calls. Every key is stored
    under the base path of `ENVIRONMENT` (`local/booking`, `prod/booking`).

    Returns:
        The configured file storage instance.

    Raises:
        ValueError: If the configured file storage type is not supported.
    """

    global _file_storage

    if _file_storage is not None:
        return _file_storage

    _file_storage = _create_file_storage()
    return _file_storage

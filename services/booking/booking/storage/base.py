"""
Base file storage contract.

Every booking-service file operation goes through a `FileStorage`
implementation obtained from `booking.storage.general.get_file_storage()`.
Callers pass keys relative to the environment base path (`local/booking`,
`prod/booking`); implementations add the base path themselves.

Access modes
------------
- Sensitive files (for example guest ID proofs) must only reach a client
  through `stream()`, wrapped in a FastAPI `StreamingResponse` by a route
  that has authorized the request.
- Non-sensitive files (for example hotel photos) may be shared through
  `get_presigned_url()`, a short-lived link that anyone holding it can use
  until it expires.

Synchronous API
---------------
All methods block on I/O, like the rest of the booking services. Call them
from synchronous service code, or wrap them in
`fastapi.concurrency.run_in_threadpool` when calling from an `async def`
route, so the event loop is not blocked.
"""

import logging
from abc import ABC, abstractmethod
from typing import BinaryIO

from booking.exceptions.definitions.storage_exceptions import (
    StorageOperationException,
    StoredFileNotFoundException,
)
from booking.schemas.storage_schemas import DeleteResult, FileListPage, StoredFileInfo
from booking.storage.utils import ChunkIterator, validate_file_key, validate_file_prefix
from booking.types.constants import (
    FILE_STORAGE_LIST_MAX_PAGE_SIZE,
    FILE_STORAGE_PRESIGNED_URL_MAX_EXPIRY_SECONDS,
    FILE_STORAGE_STREAM_CHUNK_SIZE,
)

log = logging.getLogger(__name__)


class FileStorage(ABC):
    """
    Base file storage contract.

    Concrete implementations handle backend-specific storage, listing and
    link generation. Shared key validation, base-path handling and the
    operations that can be expressed through other methods (`get_bytes`,
    `exists`, `move`) live here.

    Parameters
    ----------
    base_path : str
        Environment base path every key is stored under, e.g. `prod/booking`
        (see `booking.storage.utils.get_storage_base_path`).
    presigned_url_expiry_seconds : int
        Default lifetime of links returned by `get_presigned_url`.

    Raises
    ------
    ValueError
        If the base path or default expiry is invalid.
    """

    def __init__(self, base_path: str, presigned_url_expiry_seconds: int) -> None:
        try:
            validate_file_prefix(base_path, allow_empty=False)
        except Exception as error:
            raise ValueError(f"Invalid file storage base path '{base_path}'.") from error
        if base_path.endswith("/"):
            raise ValueError(f"Invalid file storage base path '{base_path}': it must not end with '/'.")

        self._base_path = base_path
        self._default_expiry_seconds = self._validate_expiry(presigned_url_expiry_seconds)

    @property
    def base_path(self) -> str:
        """Environment base path every key is stored under."""

        return self._base_path

    # *************************************************************
    # Helpers for implementations
    # *************************************************************

    def _full_key(self, key: str) -> str:
        """Validate a relative key and return `<base_path>/<key>`."""

        return f"{self._base_path}/{validate_file_key(key)}"

    def _full_prefix(self, prefix: str, allow_empty: bool = True) -> str:
        """Validate a relative prefix and return `<base_path>/<prefix>`."""

        return f"{self._base_path}/{validate_file_prefix(prefix, allow_empty=allow_empty)}"

    def _relative_key(self, full_key: str) -> str:
        """Strip the base path from a full key."""

        return full_key.removeprefix(f"{self._base_path}/")

    @staticmethod
    def _validate_expiry(expires_in: int) -> int:
        """
        Validate a link lifetime in seconds.

        Raises
        ------
        ValueError
            If it is not between 1 and `FILE_STORAGE_PRESIGNED_URL_MAX_EXPIRY_SECONDS`.
        """

        if not 0 < expires_in <= FILE_STORAGE_PRESIGNED_URL_MAX_EXPIRY_SECONDS:
            raise ValueError(
                f"Link expiry must be between 1 and {FILE_STORAGE_PRESIGNED_URL_MAX_EXPIRY_SECONDS} seconds."
            )
        return expires_in

    def _resolve_expiry(self, expires_in: int | None) -> int:
        """Return the requested link lifetime, or the configured default."""

        if expires_in is None:
            return self._default_expiry_seconds
        return self._validate_expiry(expires_in)

    @staticmethod
    def _validate_chunk_size(chunk_size: int) -> int:
        """
        Raises
        ------
        ValueError
            If the chunk size is not positive.
        """

        if chunk_size <= 0:
            raise ValueError("Chunk size must be positive.")
        return chunk_size

    @staticmethod
    def _validate_page_size(page_size: int) -> int:
        """
        Raises
        ------
        ValueError
            If the page size is not between 1 and `FILE_STORAGE_LIST_MAX_PAGE_SIZE`.
        """

        if not 0 < page_size <= FILE_STORAGE_LIST_MAX_PAGE_SIZE:
            raise ValueError(f"Page size must be between 1 and {FILE_STORAGE_LIST_MAX_PAGE_SIZE}.")
        return page_size

    # *************************************************************
    # Write
    # *************************************************************

    @abstractmethod
    def upload(
        self,
        key: str,
        data: bytes | BinaryIO,
        content_type: str,
        metadata: dict[str, str] | None = None,
        overwrite: bool = False,
    ) -> StoredFileInfo:
        """
        Store a file.

        File-like data is streamed, never read fully into memory.

        Parameters
        ----------
        key : str
            Relative key, e.g. `guests/42/id-proof.pdf`.
        data : bytes | BinaryIO
            Content, as bytes or a binary file-like object positioned at the
            start of the content.
        content_type : str
            MIME type stored with the file.
        metadata : dict[str, str] | None, optional
            User metadata stored with the file.
        overwrite : bool, optional
            Replace an existing file. Default False.

        Returns
        -------
        StoredFileInfo
            Information about the stored file.

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid.
        FileAlreadyExistsException
            If the key exists and `overwrite` is False.
        StorageOperationException
            If the backend fails.
        """
        raise NotImplementedError

    @abstractmethod
    def copy(self, src_key: str, dest_key: str, overwrite: bool = False) -> StoredFileInfo:
        """
        Copy a file, keeping its content type and metadata.

        Returns
        -------
        StoredFileInfo
            Information about the destination file.

        Raises
        ------
        InvalidFileKeyException
            If a key is invalid.
        StoredFileNotFoundException
            If the source does not exist.
        FileAlreadyExistsException
            If the destination exists and `overwrite` is False.
        StorageOperationException
            If the backend fails.
        """
        raise NotImplementedError

    def move(self, src_key: str, dest_key: str, overwrite: bool = False) -> StoredFileInfo:
        """
        Move a file: copy it to the destination, then delete the source.

        Returns
        -------
        StoredFileInfo
            Information about the destination file.

        Raises
        ------
        InvalidFileKeyException
            If a key is invalid.
        StoredFileNotFoundException
            If the source does not exist.
        FileAlreadyExistsException
            If the destination exists and `overwrite` is False.
        StorageOperationException
            If the backend fails, including when the copy succeeded but the
            source could not be deleted (the destination then exists).
        """

        validate_file_key(src_key)
        validate_file_key(dest_key)
        if src_key == dest_key:
            return self.get_info(src_key)

        destination = self.copy(src_key, dest_key, overwrite=overwrite)
        try:
            self.delete(src_key)
        except Exception as error:
            log.error("File storage move could not delete the source src_key=%s dest_key=%s", src_key, dest_key)
            raise StorageOperationException() from error

        log.info("File storage move src_key=%s dest_key=%s", src_key, dest_key)
        return destination

    # *************************************************************
    # Read
    # *************************************************************

    def get_bytes(self, key: str) -> bytes:
        """
        Return the full content of a file. Intended for small files; use
        `stream()` for anything that may be large.

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid.
        StoredFileNotFoundException
            If the file does not exist.
        StorageOperationException
            If the backend fails.
        """

        with self.stream(key) as chunks:
            return b"".join(chunks)

    @abstractmethod
    def stream(self, key: str, chunk_size: int = FILE_STORAGE_STREAM_CHUNK_SIZE) -> ChunkIterator:
        """
        Return the content of a file as an iterator of chunks of at most
        `chunk_size` bytes, suitable for FastAPI `StreamingResponse`.

        The file is opened before this method returns, so a missing file
        raises here, before the first chunk, and a route can still answer
        404. The underlying handle is closed when iteration ends or the
        iterator is closed early. Use it for sensitive files, behind a
        route that has authorized the request.

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid.
        StoredFileNotFoundException
            If the file does not exist.
        StorageOperationException
            If the backend fails.
        ValueError
            If `chunk_size` is not positive.
        """
        raise NotImplementedError

    @abstractmethod
    def get_info(self, key: str) -> StoredFileInfo:
        """
        Return size, content type, ETag, last-modified time (UTC) and user
        metadata of a file.

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid.
        StoredFileNotFoundException
            If the file does not exist.
        StorageOperationException
            If the backend fails.
        """
        raise NotImplementedError

    def exists(self, key: str) -> bool:
        """
        Return whether a file exists. Never raises for a missing file.

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid.
        StorageOperationException
            If the backend fails.
        """

        try:
            self.get_info(key)
        except StoredFileNotFoundException:
            return False
        return True

    @abstractmethod
    def list_files(
        self,
        prefix: str = "",
        recursive: bool = True,
        page_size: int = 100,
        cursor: str | None = None,
    ) -> FileListPage:
        """
        List files whose relative key starts with `prefix`, sorted by key.

        Parameters
        ----------
        prefix : str, optional
            Relative key prefix; empty lists the whole base path. A prefix is
            matched as text, so `guests/4` also matches `guests/42/...`; end
            it with `/` to list one folder.
        recursive : bool, optional
            When False, files in deeper folders are not listed; their
            immediate sub-prefixes are returned in `folders` instead.
        page_size : int, optional
            Maximum number of entries (files plus folders) per page, 1-1000.
        cursor : str | None, optional
            `next_cursor` of the previous page.

        Returns
        -------
        FileListPage
            Files (relative keys, no user metadata), folders, next cursor.

        Raises
        ------
        InvalidFileKeyException
            If the prefix is invalid.
        StorageOperationException
            If the backend fails.
        ValueError
            If `page_size` is out of range.
        """
        raise NotImplementedError

    # *************************************************************
    # Delete
    # *************************************************************

    @abstractmethod
    def delete(self, key: str) -> None:
        """
        Delete a file. A missing file is not an error.

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid.
        StorageOperationException
            If the backend fails.
        """
        raise NotImplementedError

    @abstractmethod
    def delete_many(self, keys: list[str]) -> DeleteResult:
        """
        Delete several files. Never raises per key: each key is reported as
        deleted (including missing files) or failed with a short reason,
        including invalid keys. Duplicate keys are processed once.
        """
        raise NotImplementedError

    @abstractmethod
    def delete_prefix(self, prefix: str) -> int:
        """
        Delete every file whose relative key starts with `prefix`.

        An empty prefix is rejected so the whole environment can't be
        deleted by mistake.

        Returns
        -------
        int
            Number of files deleted.

        Raises
        ------
        InvalidFileKeyException
            If the prefix is empty or invalid.
        StorageOperationException
            If the backend fails or some files could not be deleted.
        """
        raise NotImplementedError

    # *************************************************************
    # Paths and links
    # *************************************************************

    @abstractmethod
    def get_path(self, key: str) -> str:
        """
        Return the full storage location of a key: `<base_path>/<key>` for
        S3, the absolute filesystem path for local storage. For logs,
        debugging and admin use only; never return it to a client.

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid.
        """
        raise NotImplementedError

    @abstractmethod
    def get_presigned_url(
        self,
        key: str,
        expires_in: int | None = None,
        download_name: str | None = None,
    ) -> str:
        """
        Return a temporary link to a **non-sensitive** file.

        Anyone holding the link can download the file until it expires, and
        the link can't be revoked. Never use it for sensitive files such as
        ID proofs; stream those through an authorized route with `stream()`.

        Parameters
        ----------
        key : str
            Relative key of an existing file.
        expires_in : int | None, optional
            Lifetime in seconds, 1-3600. Defaults to
            `FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS`.
        download_name : str | None, optional
            If given, the response downloads as an attachment with this file
            name (sanitized).

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid.
        StoredFileNotFoundException
            If the file does not exist.
        StorageOperationException
            If the backend fails.
        ValueError
            If `expires_in` is out of range.
        """
        raise NotImplementedError

    # *************************************************************
    # Operations
    # *************************************************************

    @abstractmethod
    def health_check(self) -> None:
        """
        Check that the backend is reachable and usable with the configured
        settings. Called at application startup.

        Raises
        ------
        StorageUnavailableException
            If the backend is not usable.
        """
        raise NotImplementedError

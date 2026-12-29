"""
Local filesystem file storage, for development.

Files are stored at `<root_dir>/<base_path>/<key>`. nginx serves `root_dir`
read-only at `FILE_STORAGE_LOCAL_BASE_URL` (`files.localhost`, see
`.devcontainer/nginx/conf.d/files.localhost.conf`), so links returned by
`get_presigned_url` work in the browser. Those links have the same shape as
S3 presigned links but are not signed and their expiry is not enforced,
which is acceptable for local development only; production refuses this
backend (see `booking.core.config`).

Content type and user metadata are kept next to each file in a
`<file>.meta.json` sidecar, which is hidden from listings and never served.
"""

import base64
import binascii
import json
import logging
import mimetypes
import os
import shutil
import tempfile
import time
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import BinaryIO
from urllib.parse import quote, urlencode

from booking.exceptions.definitions.storage_exceptions import (
    FileAlreadyExistsException,
    InvalidFileKeyException,
    StorageOperationException,
    StorageUnavailableException,
    StoredFileNotFoundException,
)
from booking.schemas.storage_schemas import DeleteResult, FileListPage, StoredFileInfo
from booking.storage.base import FileStorage
from booking.storage.utils import ChunkIterator, sanitize_download_name
from booking.types.constants import (
    FILE_STORAGE_METADATA_SUFFIX,
    FILE_STORAGE_STREAM_CHUNK_SIZE,
    FILE_STORAGE_TEMP_FILE_PREFIX,
)

log = logging.getLogger(__name__)

# Stored files must be readable by nginx, which runs as another user.
_FILE_MODE = 0o644

# Errors that mean "there is no regular file at this path".
_MISSING_FILE_ERRORS = (FileNotFoundError, IsADirectoryError, NotADirectoryError)


class LocalFileStorage(FileStorage):
    """
    File storage on the local filesystem.

    Parameters
    ----------
    base_path : str
        Environment base path, e.g. `local/booking`.
    presigned_url_expiry_seconds : int
        Default lifetime written into links (not enforced locally).
    root_dir : str | Path
        Absolute directory shared with nginx, e.g. `/srv/hospitia-files`.
    base_url : str
        URL nginx serves `root_dir` at, e.g. `http://files.localhost`.

    Raises
    ------
    ValueError
        If `root_dir` is not absolute, or the base path or expiry is invalid.
    """

    def __init__(
        self,
        base_path: str,
        presigned_url_expiry_seconds: int,
        root_dir: str | Path,
        base_url: str,
    ) -> None:
        super().__init__(base_path, presigned_url_expiry_seconds)

        root = Path(root_dir)
        if not root.is_absolute():
            raise ValueError(f"Local file storage root directory must be absolute, got '{root_dir}'.")

        self._root_dir = root
        self._storage_dir = root / base_path
        self._base_url = base_url.rstrip("/")

    # *************************************************************
    # Path helpers
    # *************************************************************

    def _file_path(self, key: str) -> Path:
        """
        Validate a key and return its filesystem path.

        Raises
        ------
        InvalidFileKeyException
            If the key is invalid or resolves outside the storage directory
            (for example through a symbolic link).
        """

        path = self._root_dir / self._full_key(key)
        if not path.resolve().is_relative_to(self._storage_dir.resolve()):
            raise InvalidFileKeyException("The file key is invalid.")
        return path

    @staticmethod
    def _sidecar_path(path: Path) -> Path:
        """Return the metadata sidecar path of a stored file."""

        return path.with_name(f"{path.name}{FILE_STORAGE_METADATA_SUFFIX}")

    @staticmethod
    def _is_internal_name(name: str) -> bool:
        """Whether a file name is a sidecar or a temporary upload file."""

        return name.endswith(FILE_STORAGE_METADATA_SUFFIX) or name.startswith(FILE_STORAGE_TEMP_FILE_PREFIX)

    def _iter_relative_keys(self, start_dir: Path) -> Iterator[str]:
        """Yield the relative key of every stored file under `start_dir`."""

        if not start_dir.is_dir():
            return
        for directory, _sub_directories, file_names in os.walk(start_dir):
            for file_name in file_names:
                if self._is_internal_name(file_name):
                    continue
                relative = os.path.relpath(os.path.join(directory, file_name), self._storage_dir)
                yield relative.replace(os.sep, "/")

    def _matching_keys(self, prefix: str) -> list[str]:
        """Return every stored key starting with `prefix`, sorted."""

        directory_part = prefix.rpartition("/")[0]
        start_dir = self._storage_dir / directory_part if directory_part else self._storage_dir
        return sorted(key for key in self._iter_relative_keys(start_dir) if key.startswith(prefix))

    # *************************************************************
    # Write helpers
    # *************************************************************

    @staticmethod
    def _write_temp_file(directory: Path, data: bytes | BinaryIO) -> Path:
        """
        Write data to a new temporary file in `directory` (same filesystem
        as the destination, so it can be renamed atomically).
        """

        descriptor, temp_name = tempfile.mkstemp(dir=directory, prefix=FILE_STORAGE_TEMP_FILE_PREFIX)
        temp_path = Path(temp_name)
        try:
            with os.fdopen(descriptor, "wb") as handle:
                if isinstance(data, bytes | bytearray | memoryview):
                    handle.write(data)
                else:
                    shutil.copyfileobj(data, handle, FILE_STORAGE_STREAM_CHUNK_SIZE)
            os.chmod(temp_path, _FILE_MODE)
        except BaseException:
            temp_path.unlink(missing_ok=True)
            raise
        return temp_path

    @staticmethod
    def _place_file(temp_path: Path, path: Path, overwrite: bool) -> None:
        """
        Move a finished temporary file to its final path.

        Without `overwrite`, a hard link is used: it fails atomically if the
        destination exists, so two concurrent uploads can't both succeed.
        On filesystems without hard links it falls back to an existence
        check followed by a rename, which leaves a small race window.

        Raises
        ------
        FileAlreadyExistsException
            If the destination exists and `overwrite` is False.
        OSError
            If the filesystem operation fails.
        """

        if overwrite:
            os.replace(temp_path, path)
            return

        try:
            os.link(temp_path, path)
        except FileExistsError:
            raise FileAlreadyExistsException()
        except OSError:
            if path.exists():
                raise FileAlreadyExistsException()
            os.replace(temp_path, path)

    def _store(self, path: Path, data: bytes | BinaryIO, overwrite: bool) -> None:
        """
        Write data to `path` atomically: readers never see a partial file.

        Raises
        ------
        FileAlreadyExistsException
            If the destination exists and `overwrite` is False.
        StorageOperationException
            If the filesystem operation fails.
        """

        temp_path: Path | None = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            temp_path = self._write_temp_file(path.parent, data)
            self._place_file(temp_path, path, overwrite)
        except FileAlreadyExistsException:
            raise
        except OSError as error:
            log.error("File storage write failed path=%s error=%s", path, error)
            raise StorageOperationException() from error
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    def _write_sidecar(self, path: Path, content_type: str | None, metadata: dict[str, str]) -> None:
        """Write (or replace) the metadata sidecar of a stored file."""

        sidecar = json.dumps({"content_type": content_type, "metadata": metadata}).encode("utf-8")
        self._store(self._sidecar_path(path), sidecar, overwrite=True)

    def _read_sidecar(self, path: Path) -> tuple[str | None, dict[str, str]]:
        """
        Return the stored content type and metadata of a file. A missing or
        unreadable sidecar yields `(None, {})`.
        """

        sidecar_path = self._sidecar_path(path)
        try:
            payload = json.loads(sidecar_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None, {}
        except (OSError, ValueError) as error:
            log.warning("File storage metadata sidecar unreadable path=%s error=%s", sidecar_path, error)
            return None, {}

        content_type = payload.get("content_type")
        metadata = payload.get("metadata") or {}
        return (
            content_type if isinstance(content_type, str) else None,
            {str(name): str(value) for name, value in metadata.items()} if isinstance(metadata, dict) else {},
        )

    def _build_info(self, path: Path, key: str, include_metadata: bool = True) -> StoredFileInfo:
        """
        Build the information of a stored file.

        Raises
        ------
        StoredFileNotFoundException
            If there is no regular file at `path`.
        """

        try:
            stat = path.stat()
        except _MISSING_FILE_ERRORS:
            raise StoredFileNotFoundException()
        if not path.is_file():
            raise StoredFileNotFoundException()

        content_type: str | None = None
        metadata: dict[str, str] = {}
        if include_metadata:
            content_type, metadata = self._read_sidecar(path)
        if content_type is None:
            content_type = mimetypes.guess_type(path.name)[0]

        return StoredFileInfo(
            key=key,
            path=str(path),
            size=stat.st_size,
            content_type=content_type,
            # Same format as nginx's ETag for the file it serves.
            etag=f"{int(stat.st_mtime):x}-{stat.st_size:x}",
            last_modified=datetime.fromtimestamp(stat.st_mtime, tz=UTC),
            metadata=metadata,
        )

    @staticmethod
    def _encode_cursor(entry: str) -> str:
        return base64.urlsafe_b64encode(entry.encode("utf-8")).decode("ascii")

    @staticmethod
    def _decode_cursor(cursor: str) -> str:
        try:
            return base64.urlsafe_b64decode(cursor.encode("ascii")).decode("utf-8")
        except (binascii.Error, UnicodeError, ValueError) as error:
            raise ValueError("The list cursor is invalid.") from error

    # *************************************************************
    # Write
    # *************************************************************

    def upload(
        self,
        key: str,
        data: bytes | BinaryIO,
        content_type: str,
        metadata: dict[str, str] | None = None,
        overwrite: bool = False,
    ) -> StoredFileInfo:
        path = self._file_path(key)
        self._store(path, data, overwrite)
        self._write_sidecar(path, content_type, metadata or {})

        info = self._build_info(path, key)
        log.info("File storage upload key=%s size=%s", key, info.size)
        return info

    def copy(self, src_key: str, dest_key: str, overwrite: bool = False) -> StoredFileInfo:
        src_path = self._file_path(src_key)
        dest_path = self._file_path(dest_key)

        try:
            if not src_path.is_file():
                raise StoredFileNotFoundException()
            with src_path.open("rb") as source:
                self._store(dest_path, source, overwrite)
        except _MISSING_FILE_ERRORS:
            raise StoredFileNotFoundException()

        content_type, metadata = self._read_sidecar(src_path)
        self._write_sidecar(dest_path, content_type, metadata)

        info = self._build_info(dest_path, dest_key)
        log.info("File storage copy src_key=%s dest_key=%s size=%s", src_key, dest_key, info.size)
        return info

    # *************************************************************
    # Read
    # *************************************************************

    def stream(self, key: str, chunk_size: int = FILE_STORAGE_STREAM_CHUNK_SIZE) -> ChunkIterator:
        self._validate_chunk_size(chunk_size)
        path = self._file_path(key)

        try:
            if not path.is_file():
                raise StoredFileNotFoundException()
            handle = path.open("rb")
        except _MISSING_FILE_ERRORS:
            raise StoredFileNotFoundException()
        except OSError as error:
            log.error("File storage stream failed key=%s error=%s", key, error)
            raise StorageOperationException() from error

        log.info("File storage stream key=%s", key)
        return ChunkIterator(handle, chunk_size)

    def get_info(self, key: str) -> StoredFileInfo:
        return self._build_info(self._file_path(key), key)

    def list_files(
        self,
        prefix: str = "",
        recursive: bool = True,
        page_size: int = 100,
        cursor: str | None = None,
    ) -> FileListPage:
        self._full_prefix(prefix)
        self._validate_page_size(page_size)

        keys = self._matching_keys(prefix)

        # Entries are files and, for a non-recursive listing, the immediate
        # sub-prefixes ("folders"), merged in key order like S3 does.
        entries: dict[str, bool] = {}
        for key in keys:
            remainder = key[len(prefix):]
            if not recursive and "/" in remainder:
                entries[f"{prefix}{remainder.split('/', 1)[0]}/"] = True
            else:
                entries[key] = False

        ordered = sorted(entries)
        if cursor is not None:
            last_entry = self._decode_cursor(cursor)
            ordered = [entry for entry in ordered if entry > last_entry]

        page_entries = ordered[:page_size]
        page = FileListPage(
            next_cursor=self._encode_cursor(page_entries[-1]) if len(ordered) > page_size else None,
        )
        for entry in page_entries:
            if entries[entry]:
                page.folders.append(entry)
                continue
            try:
                page.files.append(self._build_info(self._storage_dir / entry, entry, include_metadata=False))
            except StoredFileNotFoundException:
                # Deleted between the directory walk and the stat.
                continue

        log.info("File storage list prefix=%s files=%s folders=%s", prefix, len(page.files), len(page.folders))
        return page

    # *************************************************************
    # Delete
    # *************************************************************

    def _delete_path(self, path: Path) -> None:
        """Delete a stored file and its sidecar; missing files are ignored."""

        try:
            if not path.is_dir():
                path.unlink(missing_ok=True)
            self._sidecar_path(path).unlink(missing_ok=True)
        except OSError as error:
            log.error("File storage delete failed path=%s error=%s", path, error)
            raise StorageOperationException() from error

    def delete(self, key: str) -> None:
        self._delete_path(self._file_path(key))
        log.info("File storage delete key=%s", key)

    def delete_many(self, keys: list[str]) -> DeleteResult:
        result = DeleteResult()
        for key in dict.fromkeys(keys):
            try:
                self._delete_path(self._file_path(key))
            except (InvalidFileKeyException, StorageOperationException) as error:
                result.failed[key] = error.message
                continue
            result.deleted.append(key)

        log.info("File storage delete_many deleted=%s failed=%s", len(result.deleted), len(result.failed))
        return result

    def delete_prefix(self, prefix: str) -> int:
        self._full_prefix(prefix, allow_empty=False)

        deleted = 0
        failed = 0
        for key in self._matching_keys(prefix):
            try:
                self._delete_path(self._storage_dir / key)
            except StorageOperationException:
                failed += 1
                continue
            deleted += 1

        log.info("File storage delete_prefix prefix=%s deleted=%s failed=%s", prefix, deleted, failed)
        if failed:
            raise StorageOperationException()
        return deleted

    # *************************************************************
    # Paths and links
    # *************************************************************

    def get_path(self, key: str) -> str:
        return str(self._file_path(key))

    def get_presigned_url(
        self,
        key: str,
        expires_in: int | None = None,
        download_name: str | None = None,
    ) -> str:
        path = self._file_path(key)
        lifetime = self._resolve_expiry(expires_in)
        if not path.is_file():
            raise StoredFileNotFoundException()

        # Same shape as an S3 presigned link. nginx ignores `expires` and
        # turns `download` into a Content-Disposition attachment header.
        query = {"expires": str(int(time.time()) + lifetime)}
        safe_download_name = sanitize_download_name(download_name)
        if safe_download_name is not None:
            query["download"] = safe_download_name

        log.info("File storage presigned link key=%s expires_in=%s", key, lifetime)
        return f"{self._base_url}/{quote(self._full_key(key), safe='/')}?{urlencode(query, quote_via=quote)}"

    # *************************************************************
    # Operations
    # *************************************************************

    def health_check(self) -> None:
        try:
            self._storage_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=self._storage_dir, prefix=FILE_STORAGE_TEMP_FILE_PREFIX):
                pass
        except OSError as error:
            log.error("File storage health check failed directory=%s error=%s", self._storage_dir, error)
            raise StorageUnavailableException() from error

        log.info("File storage ready backend=local directory=%s", self._storage_dir)

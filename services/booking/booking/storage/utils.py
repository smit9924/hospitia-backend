"""
Pure helpers shared by every file storage backend.

Nothing here performs I/O or reads `settings`, so the helpers can be used
(and tested) without a configured environment.
"""

import unicodedata
from collections.abc import Iterator
from types import TracebackType
from typing import Protocol, Self
from urllib.parse import quote

from booking.exceptions.definitions.storage_exceptions import InvalidFileKeyException
from booking.types.constants import (
    FILE_STORAGE_KEY_MAX_BYTES,
    FILE_STORAGE_METADATA_SUFFIX,
    FILE_STORAGE_TEMP_FILE_PREFIX,
)
from booking.types.enums import BookingStorageBasePath, EnvironmentName

_ENVIRONMENT_BASE_PATHS: dict[EnvironmentName, BookingStorageBasePath] = {
    EnvironmentName.LOCAL: BookingStorageBasePath.LOCAL,
    EnvironmentName.PRODUCTION: BookingStorageBasePath.PRODUCTION,
}

# Maximum length of a sanitized download file name.
_DOWNLOAD_NAME_MAX_LENGTH = 200


def get_storage_base_path(environment: EnvironmentName) -> str:
    """
    Return the storage base path of the booking service for an environment.

    Parameters
    ----------
    environment : EnvironmentName
        Runtime environment, normally `settings.ENVIRONMENT`.

    Returns
    -------
    str
        Base path without leading or trailing slash, e.g. `prod/booking`.

    Raises
    ------
    ValueError
        If the environment has no base path in `BookingStorageBasePath`.
    """

    base_path = _ENVIRONMENT_BASE_PATHS.get(environment)
    if base_path is None:
        raise ValueError(f"No file storage base path is defined for environment '{environment}'.")
    return base_path.value


def _is_forbidden_character(character: str) -> bool:
    """
    Return True for characters a key may not contain: backslashes and
    control characters (NUL, CR, LF, ...).
    """

    return character == "\\" or unicodedata.category(character) == "Cc"


def _validate_segments(value: str, kind: str) -> None:
    """
    Validate the `/`-separated segments of a key or prefix.

    Raises
    ------
    InvalidFileKeyException
        If a segment is empty, `.` or `..`, contains a forbidden character,
        or uses a name reserved by the storage backends.
    """

    if any(_is_forbidden_character(character) for character in value):
        raise InvalidFileKeyException(f"The file {kind} contains unsupported characters.")

    for segment in value.split("/"):
        if segment in ("", ".", ".."):
            raise InvalidFileKeyException(f"The file {kind} contains an empty or relative path segment.")
        if segment.startswith(FILE_STORAGE_TEMP_FILE_PREFIX) or segment.endswith(FILE_STORAGE_METADATA_SUFFIX):
            raise InvalidFileKeyException(f"The file {kind} uses a reserved name.")


def validate_file_key(key: str) -> str:
    """
    Validate a relative file key before any I/O.

    A key is a `/`-separated relative path such as `guests/42/id-proof.pdf`.

    Parameters
    ----------
    key : str
        Key relative to the environment base path.

    Returns
    -------
    str
        The same key, unchanged.

    Raises
    ------
    InvalidFileKeyException
        If the key is empty or whitespace-only, starts or ends with `/`,
        contains an empty, `.` or `..` segment, a backslash or a control
        character, uses a reserved name (temporary upload prefix or metadata
        sidecar suffix), or is longer than `FILE_STORAGE_KEY_MAX_BYTES`.
    """

    if not key or not key.strip():
        raise InvalidFileKeyException("The file key must not be empty.")
    if key.startswith("/"):
        raise InvalidFileKeyException("The file key must be relative.")
    if key.endswith("/"):
        raise InvalidFileKeyException("The file key must not end with '/'.")
    if len(key.encode("utf-8")) > FILE_STORAGE_KEY_MAX_BYTES:
        raise InvalidFileKeyException("The file key is too long.")

    _validate_segments(key, "key")
    return key


def validate_file_prefix(prefix: str, allow_empty: bool = True) -> str:
    """
    Validate a relative key prefix used for listing or bulk deletion.

    The prefix follows the key rules, except that it may be empty (meaning
    the whole base path) when `allow_empty` is True, and may end with `/`.

    Parameters
    ----------
    prefix : str
        Prefix relative to the environment base path.
    allow_empty : bool, optional
        Whether an empty prefix is accepted. Default True.

    Returns
    -------
    str
        The same prefix, unchanged.

    Raises
    ------
    InvalidFileKeyException
        If the prefix is empty while not allowed, or breaks a key rule.
    """

    if prefix == "":
        if allow_empty:
            return prefix
        raise InvalidFileKeyException("The file prefix must not be empty.")
    if not prefix.strip():
        raise InvalidFileKeyException("The file prefix must not be blank.")
    if prefix.startswith("/"):
        raise InvalidFileKeyException("The file prefix must be relative.")
    if len(prefix.encode("utf-8")) > FILE_STORAGE_KEY_MAX_BYTES:
        raise InvalidFileKeyException("The file prefix is too long.")

    _validate_segments(prefix.removesuffix("/"), "prefix")
    return prefix


def sanitize_download_name(download_name: str | None) -> str | None:
    """
    Make a caller-supplied download file name safe for a
    `Content-Disposition` header and a URL.

    Control characters and double quotes are removed, path separators (`/`
    and `\\`) are replaced by `_`, surrounding whitespace and dots are
    stripped, and the name is shortened to 200 characters.

    Parameters
    ----------
    download_name : str | None
        Requested file name, e.g. `Invoice May.pdf`.

    Returns
    -------
    str | None
        The sanitized name, or None if nothing usable remains.
    """

    if download_name is None:
        return None

    cleaned = "".join(
        "_" if character in ("/", "\\") else character
        for character in download_name
        if character != '"' and unicodedata.category(character) != "Cc"
    )
    cleaned = cleaned.strip().strip(".").strip()[:_DOWNLOAD_NAME_MAX_LENGTH]
    return cleaned or None


def build_attachment_content_disposition(download_name: str) -> str:
    """
    Build an RFC 6266 attachment `Content-Disposition` value.

    The plain `filename` holds an ASCII fallback; `filename*` holds the
    UTF-8 name, percent-encoded as RFC 5987 requires.

    Parameters
    ----------
    download_name : str
        A name already passed through `sanitize_download_name`.

    Returns
    -------
    str
        For example `attachment; filename="Invoice.pdf"; filename*=UTF-8''Invoice.pdf`.
    """

    ascii_fallback = "".join(character if 32 <= ord(character) < 127 else "_" for character in download_name)
    return f"attachment; filename=\"{ascii_fallback}\"; filename*=UTF-8''{quote(download_name, safe='')}"


class ReadableBinary(Protocol):
    """Binary source with `read(size)` and `close()`, e.g. a file or an S3 body."""

    def read(self, size: int = -1, /) -> bytes: ...

    def close(self) -> None: ...


class ChunkIterator(Iterator[bytes]):
    """
    Iterate over a binary source in chunks and close it when done.

    The source is closed at end of data, on a read error, when `close()` is
    called (for example by a client that disconnects mid-stream), or when
    the iterator is garbage-collected. It is never read fully into memory.
    """

    def __init__(self, source: ReadableBinary, chunk_size: int) -> None:
        self._source = source
        self._chunk_size = chunk_size
        self._closed = False

    def __iter__(self) -> Self:
        return self

    def __next__(self) -> bytes:
        if self._closed:
            raise StopIteration
        try:
            chunk = self._source.read(self._chunk_size)
        except BaseException:
            self.close()
            raise
        if not chunk:
            self.close()
            raise StopIteration
        return chunk

    def close(self) -> None:
        """Close the underlying source. Safe to call more than once."""

        if not self._closed:
            self._closed = True
            self._source.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        _exc_type: type[BaseException] | None,
        _exc: BaseException | None,
        _traceback: TracebackType | None,
    ) -> None:
        self.close()

    def __del__(self) -> None:
        # Guard against a partially initialised instance.
        if hasattr(self, "_closed"):
            self.close()

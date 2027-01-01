"""
Pure media rules: file type detection, allowed types per category, the
size limit, storage keys and file names.

Nothing here touches the database or the file storage, so every rule can be
tested on its own; `media_service` applies them.
"""

from dataclasses import dataclass
from uuid import UUID

from booking.database.models.media_library import MEDIA_ORIGINAL_FILE_NAME_MAX_LENGTH
from booking.exceptions.definitions.media_exceptions import (
    MediaFileEmptyException,
    MediaFileTooLargeException,
    MediaFileTypeNotAllowedException,
)
from booking.storage.utils import sanitize_download_name
from booking.types.constants import (
    MEDIA_GUEST_STORAGE_PREFIX,
    MEDIA_MAX_FILE_SIZE_BYTES,
)
from booking.types.enums import MediaCategory, MediaSource


@dataclass(frozen=True)
class FileType:
    """
    A file type the media library accepts.

    Attributes
    ----------
    content_type : str
        MIME type, e.g. `image/jpeg`.
    extension : str
        File extension without the dot, e.g. `jpg`.
    """

    content_type: str
    extension: str


JPEG = FileType(content_type="image/jpeg", extension="jpg")
PNG = FileType(content_type="image/png", extension="png")
WEBP = FileType(content_type="image/webp", extension="webp")
PDF = FileType(content_type="application/pdf", extension="pdf")

# File types each category accepts. Guest photos are images only; ID proofs
# may also be PDFs (scanned or digital IDs).
ALLOWED_FILE_TYPES: dict[MediaCategory, tuple[FileType, ...]] = {
    MediaCategory.GUEST_PHOTO: (JPEG, PNG, WEBP),
    MediaCategory.ID_PROOF: (JPEG, PNG, WEBP, PDF),
}

# Name given to camera captures, which have no meaningful file name.
CAMERA_FILE_BASE_NAMES: dict[MediaCategory, str] = {
    MediaCategory.GUEST_PHOTO: "guest-photo",
    MediaCategory.ID_PROOF: "id-proof",
}


def detect_file_type(content: bytes) -> FileType | None:
    """Recognize a file type from the first bytes of its content (its signature).

    The declared content type and the file name are never trusted: only
    JPEG, PNG, WebP and PDF signatures are recognized.

    Parameters
    ----------
    content : bytes
        The file content, or at least its first 12 bytes.

    Returns
    -------
    FileType | None
        The recognized type, or None for anything else.
    """
    if content.startswith(b"\xff\xd8\xff"):
        return JPEG
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return PNG
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return WEBP
    if content.startswith(b"%PDF-"):
        return PDF
    return None


def ensure_valid_size(size_bytes: int) -> None:
    """Check that a file is neither empty nor larger than the upload limit.

    Raises
    ------
    MediaFileEmptyException
        If the file has no content.
    MediaFileTooLargeException
        If the file is larger than `MEDIA_MAX_FILE_SIZE_BYTES`.
    """
    if size_bytes == 0:
        raise MediaFileEmptyException()
    if size_bytes > MEDIA_MAX_FILE_SIZE_BYTES:
        raise MediaFileTooLargeException(message="The file is larger than 5 MB.")


def resolve_file_type(*, category: MediaCategory, content: bytes) -> FileType:
    """Return the file's type when its category accepts it.

    Raises
    ------
    MediaFileTypeNotAllowedException
        If the content is not one of the types allowed for the category.
    """
    file_type = detect_file_type(content)
    if file_type is None or file_type not in ALLOWED_FILE_TYPES[category]:
        raise MediaFileTypeNotAllowedException()
    return file_type


def build_original_file_name(
    *,
    uploaded_name: str | None,
    category: MediaCategory,
    source: MediaSource,
    file_type: FileType,
) -> str:
    """Decide the file name kept for downloads.

    Camera captures get a fixed name (e.g. `guest-photo.jpg`); uploads keep
    their sanitized name with the extension of the detected type.

    Parameters
    ----------
    uploaded_name : str | None
        File name sent by the browser.
    category : MediaCategory
        Category of the file.
    source : MediaSource
        Camera capture or upload.
    file_type : FileType
        Type detected from the content.

    Returns
    -------
    str
        A safe file name ending with the detected extension.
    """
    base_name = CAMERA_FILE_BASE_NAMES[category]
    if source == MediaSource.UPLOAD:
        sanitized = sanitize_download_name(uploaded_name)
        if sanitized:
            base_name = sanitized.rsplit(".", 1)[0] or base_name
    suffix = f".{file_type.extension}"
    return base_name[: MEDIA_ORIGINAL_FILE_NAME_MAX_LENGTH - len(suffix)] + suffix


def build_storage_key(*, organization_guid: UUID, media_guid: UUID, file_type: FileType) -> str:
    """Build a media file's storage key; the media GUID is the object name.

    Returns
    -------
    str
        For example `guest-media/<organization guid>/<media guid>.jpg`.
    """
    return f"{MEDIA_GUEST_STORAGE_PREFIX}/{organization_guid}/{media_guid}.{file_type.extension}"


__all__ = [
    "ALLOWED_FILE_TYPES",
    "FileType",
    "build_original_file_name",
    "build_storage_key",
    "detect_file_type",
    "ensure_valid_size",
    "resolve_file_type",
]

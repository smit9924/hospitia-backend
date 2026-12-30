"""
Pure website rules: storage keys, the stored content format, content
safety and size checks, and website image types.

Nothing here touches the database or the file storage, so every rule can be
tested on its own; `website_service` applies them.
"""

import json
import re
from typing import Any
from uuid import UUID

from booking.api.services.media_rules import JPEG, PNG, WEBP, FileType, detect_file_type
from booking.core.config import settings
from booking.exceptions.definitions.website_exceptions import (
    WebsiteAssetEmptyException,
    WebsiteAssetTooLargeException,
    WebsiteAssetTypeNotAllowedException,
    WebsiteContentNotAllowedException,
    WebsiteContentTooLargeException,
)
from booking.schemas.website_schemas import WebsiteContent
from booking.types.constants import (
    WEBSITE_ASSET_MAX_FILE_SIZE_BYTES,
    WEBSITE_ASSETS_FOLDER,
    WEBSITE_CONTENT_MAX_BYTES,
    WEBSITE_CONTENT_SCHEMA_VERSION,
    WEBSITE_STORAGE_PREFIX,
)
from booking.types.enums import WebsiteAssetFileType

# Content type of the stored version files.
WEBSITE_CONTENT_TYPE = "application/json"

# Image types a website accepts, with the extension stored for each.
ALLOWED_ASSET_FILE_TYPES: dict[FileType, WebsiteAssetFileType] = {
    JPEG: WebsiteAssetFileType.JPEG,
    PNG: WebsiteAssetFileType.PNG,
    WEBP: WebsiteAssetFileType.WEBP,
}

# Markup that could run code or load other pages. Published pages are shown
# in a sandbox without scripts anyway; refusing it on save keeps stored
# content clean for any future renderer.
_FORBIDDEN_HTML = re.compile(
    r"<\s*/?\s*(script|iframe|object|embed|base|meta|link)\b"  # active or page-changing elements
    r"|<[^>]*\son[a-z]+\s*="  # inline event handlers such as onclick= (inside a tag only)
    r"|javascript\s*:"  # javascript: URLs
    r"|vbscript\s*:",
    re.IGNORECASE,
)
_FORBIDDEN_CSS = re.compile(r"javascript\s*:|expression\s*\(|@import|behavior\s*:", re.IGNORECASE)


def build_version_storage_key(*, domain_name_guid: UUID, version_guid: UUID) -> str:
    """Storage key of a version file: `websites/<domain name guid>/<version guid>.json`."""
    return f"{WEBSITE_STORAGE_PREFIX}/{domain_name_guid}/{version_guid}.json"


def build_asset_storage_key(*, domain_name_guid: UUID, asset_guid: UUID, file_type: WebsiteAssetFileType) -> str:
    """Storage key of an image: `websites/<domain name guid>/assets/<asset guid>.<ext>`."""
    return f"{WEBSITE_STORAGE_PREFIX}/{domain_name_guid}/{WEBSITE_ASSETS_FOLDER}/{asset_guid}.{file_type.value}"


def build_asset_url(*, subdomain: str, asset_guid: UUID) -> str:
    """Public link of a website image, served by the public asset endpoint."""
    return f"{settings.PUBLIC_API_BASE_URL}/public/website/asset?subdomain={subdomain}&guid={asset_guid}"


def ensure_safe_content(*, html: str, css: str) -> None:
    """Refuse page content that contains scripts, event handlers or other active markup.

    Raises
    ------
    WebsiteContentNotAllowedException
        If the HTML or CSS contains forbidden markup.
    """
    if _FORBIDDEN_HTML.search(html) or _FORBIDDEN_CSS.search(css):
        raise WebsiteContentNotAllowedException()


def serialize_content(*, project_data: dict[str, Any], html: str, css: str) -> bytes:
    """Build the stored JSON of a version, checking its size.

    Raises
    ------
    WebsiteContentTooLargeException
        If the JSON is larger than `WEBSITE_CONTENT_MAX_BYTES`.
    """
    document = {
        "schemaVersion": WEBSITE_CONTENT_SCHEMA_VERSION,
        "projectData": project_data,
        "html": html,
        "css": css,
    }
    content = json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(content) > WEBSITE_CONTENT_MAX_BYTES:
        raise WebsiteContentTooLargeException(message="The website content is larger than 2 MB.")
    return content


def parse_content(content: bytes) -> WebsiteContent:
    """Read a stored version file.

    Raises
    ------
    ValueError
        If the file is not a version file of a known layout.
    """
    document = json.loads(content)
    if document.get("schemaVersion") != WEBSITE_CONTENT_SCHEMA_VERSION:
        raise ValueError(f"Unknown website content schema version {document.get('schemaVersion')!r}.")
    return WebsiteContent(
        project_data=document["projectData"],
        html=document["html"],
        css=document["css"],
    )


def resolve_asset_file_type(content: bytes) -> tuple[FileType, WebsiteAssetFileType]:
    """Check an uploaded image's size and detect its type from its content.

    Raises
    ------
    WebsiteAssetEmptyException
        If the file has no content.
    WebsiteAssetTooLargeException
        If the file is larger than `WEBSITE_ASSET_MAX_FILE_SIZE_BYTES`.
    WebsiteAssetTypeNotAllowedException
        If the content is not a JPEG, PNG or WebP image.
    """
    if not content:
        raise WebsiteAssetEmptyException()
    if len(content) > WEBSITE_ASSET_MAX_FILE_SIZE_BYTES:
        raise WebsiteAssetTooLargeException(message="The image is larger than 5 MB.")
    file_type = detect_file_type(content)
    if file_type is None or file_type not in ALLOWED_ASSET_FILE_TYPES:
        raise WebsiteAssetTypeNotAllowedException()
    return file_type, ALLOWED_ASSET_FILE_TYPES[file_type]

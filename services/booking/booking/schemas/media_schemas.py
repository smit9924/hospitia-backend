from uuid import UUID

from booking.schemas.base_schemas import BaseSchema
from booking.types.enums import MediaStatus


class MediaUploadResponse(BaseSchema):
    """
    A media file just uploaded. It stays `pending` (never shown) until a
    feature links it to a record, e.g. a guest at check-in.

    No storage key, path or URL is ever returned: the file is read only
    through the authorized media content endpoint.
    """

    guid: UUID
    original_file_name: str
    file_extension: str
    content_type: str
    size_bytes: int
    status: MediaStatus

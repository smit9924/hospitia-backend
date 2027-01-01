from uuid import UUID

from booking.schemas.base_schemas import BaseSchema
from booking.types.enums import MediaStatus


class MediaUploadResponse(BaseSchema):
    """
    A media file just uploaded. It stays `pending` (never shown) until a
    feature links it to a record, e.g. a guest at check-in.

    No storage key, path or URL is ever returned: the file is read only
    through the authorized media content endpoint.

    Attributes
    ----------
    guid : UUID
        GUID of the uploaded file, used to link it to a record.
    original_file_name : str
        File name as uploaded by the user.
    file_extension : str
        Extension matching the detected content type, e.g. "jpg".
    content_type : str
        MIME type detected from the file's content, e.g. "image/jpeg".
    size_bytes : int
        Size of the stored file in bytes.
    status : MediaStatus
        Status of the file in its organization; always `pending` right after
        upload.
    """

    guid: UUID
    original_file_name: str
    file_extension: str
    content_type: str
    size_bytes: int
    status: MediaStatus

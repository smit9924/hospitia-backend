from datetime import datetime

from pydantic import Field

from booking.schemas.base_schemas import BaseSchema


class StoredFileInfo(BaseSchema):
    """
    Information about one stored file, returned by the `FileStorage` methods.

    Attributes
    ----------
    key : str
        Key relative to the environment base path, as passed by the caller
        (for example `guests/42/id-proof.pdf`).
    path : str
        Full storage location: `<base_path>/<key>` for S3, the absolute
        filesystem path for the local backend. For logs and debugging only;
        never send it to a client.
    size : int
        File size in bytes.
    content_type : str | None
        MIME type stored with the file, if known.
    etag : str | None
        Backend version tag of the content, if available.
    last_modified : datetime
        Time of the last write, timezone-aware UTC.
    metadata : dict[str, str]
        User metadata stored with the file. Empty in `list_files` results.
    """

    key: str
    path: str
    size: int
    content_type: str | None = None
    etag: str | None = None
    last_modified: datetime
    metadata: dict[str, str] = Field(default_factory=dict)


class FileListPage(BaseSchema):
    """
    One page of `FileStorage.list_files` results.

    Attributes
    ----------
    files : list[StoredFileInfo]
        Files on this page, sorted by key, without user metadata.
    folders : list[str]
        Immediate sub-prefixes (ending with `/`, relative keys). Filled only
        for non-recursive listings.
    next_cursor : str | None
        Opaque cursor for the next page, or `None` on the last page.
    """

    files: list[StoredFileInfo] = Field(default_factory=list)
    folders: list[str] = Field(default_factory=list)
    next_cursor: str | None = None


class DeleteResult(BaseSchema):
    """
    Outcome of `FileStorage.delete_many`.

    Attributes
    ----------
    deleted : list[str]
        Keys that were deleted or did not exist.
    failed : dict[str, str]
        Keys that could not be deleted, mapped to a short reason.
    """

    deleted: list[str] = Field(default_factory=list)
    failed: dict[str, str] = Field(default_factory=dict)

"""
AWS S3 file storage.

Objects are stored in a private bucket at `<base_path>/<key>`. Nothing is
ever made public: no ACLs, no public URLs. Clients get files either streamed
through an authorized route (`stream()`) or through a short-lived presigned
link (`get_presigned_url()`) for non-sensitive files.

Credentials and presigned URLs are never logged.
"""

import logging
from datetime import UTC
from typing import Any, BinaryIO

import boto3
from boto3.exceptions import Boto3Error
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from booking.exceptions.definitions.base import BaseException as BookingBaseException
from booking.exceptions.definitions.storage_exceptions import (
    FileAlreadyExistsException,
    InvalidFileKeyException,
    StorageOperationException,
    StorageUnavailableException,
    StoredFileNotFoundException,
)
from booking.schemas.storage_schemas import DeleteResult, FileListPage, StoredFileInfo
from booking.storage.base import FileStorage
from booking.storage.utils import (
    ChunkIterator,
    build_attachment_content_disposition,
    sanitize_download_name,
)
from booking.types.constants import (
    FILE_STORAGE_LIST_MAX_PAGE_SIZE,
    FILE_STORAGE_STREAM_CHUNK_SIZE,
)

log = logging.getLogger(__name__)

# S3 error codes meaning "no such object".
_NOT_FOUND_ERROR_CODES = frozenset({"404", "NoSuchKey", "NotFound"})
# S3 error codes of a failed conditional write (`IfNoneMatch="*"`).
_ALREADY_EXISTS_ERROR_CODES = frozenset({"412", "PreconditionFailed", "ConditionalRequestConflict"})
# Errors raised by boto3 / botocore / s3transfer.
_AWS_ERRORS = (ClientError, BotoCoreError, Boto3Error)


def _error_code(error: Exception) -> str:
    """Return the S3 error code of an AWS error, or its class name."""

    if isinstance(error, ClientError):
        return str(error.response.get("Error", {}).get("Code", ""))
    return type(error).__name__


class S3FileStorage(FileStorage):
    """
    File storage in a private AWS S3 bucket, using boto3 (the official AWS SDK).

    Parameters
    ----------
    base_path : str
        Environment base path, e.g. `prod/booking`.
    presigned_url_expiry_seconds : int
        Default lifetime of presigned links.
    bucket : str
        Bucket name.
    region : str
        Bucket region, e.g. `ap-south-1`.
    access_key_id : str
        AWS access key ID.
    secret_access_key : str
        AWS secret access key.
    client : Any, optional
        Pre-built S3 client. For tests only (e.g. with botocore's Stubber).
    """

    def __init__(
        self,
        base_path: str,
        presigned_url_expiry_seconds: int,
        bucket: str,
        region: str,
        access_key_id: str,
        secret_access_key: str,
        client: Any = None,
    ) -> None:
        super().__init__(base_path, presigned_url_expiry_seconds)

        self._bucket = bucket
        self._client = client or boto3.client(
            "s3",
            region_name=region,
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            config=Config(
                signature_version="s3v4",
                # Virtual-hosted, regional host (<bucket>.s3.<region>.amazonaws.com).
                # Without it, presigned links use the global s3.amazonaws.com host,
                # which rejects SigV4 signatures of buckets outside us-east-1.
                s3={"addressing_style": "virtual"},
                retries={"mode": "standard", "max_attempts": 3},
            ),
        )

    # *************************************************************
    # Helpers
    # *************************************************************

    def _translate_error(self, error: Exception, operation: str, key: str) -> BookingBaseException:
        """Map an AWS error to the matching storage exception, logging failures."""

        code = _error_code(error)
        if code in _NOT_FOUND_ERROR_CODES:
            return StoredFileNotFoundException()
        if code in _ALREADY_EXISTS_ERROR_CODES:
            return FileAlreadyExistsException()

        log.error("File storage %s failed key=%s code=%s", operation, key, code)
        return StorageOperationException()

    def _call(self, operation: str, key: str, method: Any, **params: Any) -> Any:
        """Call an S3 client method and translate AWS errors."""

        try:
            return method(**params)
        except _AWS_ERRORS as error:
            raise self._translate_error(error, operation, key) from error

    def _head(self, key: str) -> dict[str, Any]:
        """Return `head_object` of a relative key; raise if it is missing."""

        return self._call("head", key, self._client.head_object, Bucket=self._bucket, Key=self._full_key(key))

    @staticmethod
    def _etag(value: str | None) -> str | None:
        return value.strip('"') if value else None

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
        full_key = self._full_key(key)
        extra_args: dict[str, Any] = {"ContentType": content_type, "Metadata": metadata or {}}

        if isinstance(data, bytes | bytearray | memoryview):
            params: dict[str, Any] = {"Bucket": self._bucket, "Key": full_key, "Body": bytes(data), **extra_args}
            if not overwrite:
                # Conditional write: S3 rejects it atomically if the key exists.
                params["IfNoneMatch"] = "*"
            self._call("upload", key, self._client.put_object, **params)
        else:
            # The managed transfer (multipart for large files, streamed) can't
            # send IfNoneMatch, so "no overwrite" is a check before the upload.
            # Two concurrent uploads of the same new key may both succeed.
            if not overwrite and self.exists(key):
                raise FileAlreadyExistsException()
            self._call(
                "upload",
                key,
                self._client.upload_fileobj,
                Fileobj=data,
                Bucket=self._bucket,
                Key=full_key,
                ExtraArgs=extra_args,
            )

        info = self.get_info(key)
        log.info("File storage upload key=%s size=%s", key, info.size)
        return info

    def copy(self, src_key: str, dest_key: str, overwrite: bool = False) -> StoredFileInfo:
        src_full_key = self._full_key(src_key)
        dest_full_key = self._full_key(dest_key)
        self._head(src_key)

        params: dict[str, Any] = {
            "Bucket": self._bucket,
            "Key": dest_full_key,
            "CopySource": {"Bucket": self._bucket, "Key": src_full_key},
            # Keep the source's content type and user metadata.
            "MetadataDirective": "COPY",
        }
        if not overwrite:
            params["IfNoneMatch"] = "*"
        # copy_object handles objects up to 5 GB, far above booking-service files.
        self._call("copy", dest_key, self._client.copy_object, **params)

        info = self.get_info(dest_key)
        log.info("File storage copy src_key=%s dest_key=%s size=%s", src_key, dest_key, info.size)
        return info

    # *************************************************************
    # Read
    # *************************************************************

    def stream(self, key: str, chunk_size: int = FILE_STORAGE_STREAM_CHUNK_SIZE) -> ChunkIterator:
        self._validate_chunk_size(chunk_size)
        response = self._call(
            "stream", key, self._client.get_object, Bucket=self._bucket, Key=self._full_key(key)
        )

        log.info("File storage stream key=%s", key)
        return ChunkIterator(response["Body"], chunk_size)

    def get_info(self, key: str) -> StoredFileInfo:
        response = self._head(key)
        return StoredFileInfo(
            key=key,
            path=self._full_key(key),
            size=response["ContentLength"],
            content_type=response.get("ContentType"),
            etag=self._etag(response.get("ETag")),
            last_modified=response["LastModified"].astimezone(UTC),
            metadata=response.get("Metadata") or {},
        )

    def list_files(
        self,
        prefix: str = "",
        recursive: bool = True,
        page_size: int = 100,
        cursor: str | None = None,
    ) -> FileListPage:
        full_prefix = self._full_prefix(prefix)
        self._validate_page_size(page_size)

        params: dict[str, Any] = {"Bucket": self._bucket, "Prefix": full_prefix, "MaxKeys": page_size}
        if not recursive:
            params["Delimiter"] = "/"
        if cursor is not None:
            params["ContinuationToken"] = cursor

        try:
            response = self._client.list_objects_v2(**params)
        except _AWS_ERRORS as error:
            if cursor is not None and _error_code(error) == "InvalidArgument":
                raise ValueError("The list cursor is invalid.") from error
            raise self._translate_error(error, "list", prefix) from error

        page = FileListPage(
            folders=[self._relative_key(item["Prefix"]) for item in response.get("CommonPrefixes", [])],
            next_cursor=response.get("NextContinuationToken") if response.get("IsTruncated") else None,
        )
        for item in response.get("Contents", []):
            # Skip "folder" marker objects created by the AWS console.
            if item["Key"].endswith("/"):
                continue
            page.files.append(
                StoredFileInfo(
                    key=self._relative_key(item["Key"]),
                    path=item["Key"],
                    size=item["Size"],
                    etag=self._etag(item.get("ETag")),
                    last_modified=item["LastModified"].astimezone(UTC),
                )
            )

        log.info("File storage list prefix=%s files=%s folders=%s", prefix, len(page.files), len(page.folders))
        return page

    # *************************************************************
    # Delete
    # *************************************************************

    def delete(self, key: str) -> None:
        # S3 returns success for a missing key, so delete is idempotent.
        self._call("delete", key, self._client.delete_object, Bucket=self._bucket, Key=self._full_key(key))
        log.info("File storage delete key=%s", key)

    def _delete_objects(self, full_keys: list[str]) -> set[str]:
        """
        Delete up to 1000 objects in one request.

        Returns
        -------
        set[str]
            Full keys S3 reported as not deleted.
        """

        response = self._client.delete_objects(
            Bucket=self._bucket,
            Delete={"Objects": [{"Key": full_key} for full_key in full_keys], "Quiet": True},
        )
        return {error["Key"] for error in response.get("Errors", [])}

    def delete_many(self, keys: list[str]) -> DeleteResult:
        result = DeleteResult()

        full_to_relative: dict[str, str] = {}
        for key in dict.fromkeys(keys):
            try:
                full_to_relative[self._full_key(key)] = key
            except InvalidFileKeyException as error:
                result.failed[key] = error.message

        full_keys = list(full_to_relative)
        for start in range(0, len(full_keys), FILE_STORAGE_LIST_MAX_PAGE_SIZE):
            batch = full_keys[start:start + FILE_STORAGE_LIST_MAX_PAGE_SIZE]
            try:
                failed_keys = self._delete_objects(batch)
            except _AWS_ERRORS as error:
                log.error("File storage delete_many batch failed size=%s code=%s", len(batch), _error_code(error))
                failed_keys = set(batch)

            for full_key in batch:
                key = full_to_relative[full_key]
                if full_key in failed_keys:
                    result.failed[key] = StorageOperationException().message
                else:
                    result.deleted.append(key)

        log.info("File storage delete_many deleted=%s failed=%s", len(result.deleted), len(result.failed))
        return result

    def delete_prefix(self, prefix: str) -> int:
        full_prefix = self._full_prefix(prefix, allow_empty=False)

        deleted = 0
        failed = 0
        try:
            # Pages hold at most 1000 keys, the delete_objects limit.
            for page in self._client.get_paginator("list_objects_v2").paginate(
                Bucket=self._bucket, Prefix=full_prefix
            ):
                full_keys = [item["Key"] for item in page.get("Contents", [])]
                if not full_keys:
                    continue
                failed_keys = self._delete_objects(full_keys)
                failed += len(failed_keys)
                deleted += len(full_keys) - len(failed_keys)
        except _AWS_ERRORS as error:
            raise self._translate_error(error, "delete_prefix", prefix) from error

        log.info("File storage delete_prefix prefix=%s deleted=%s failed=%s", prefix, deleted, failed)
        if failed:
            raise StorageOperationException()
        return deleted

    # *************************************************************
    # Paths and links
    # *************************************************************

    def get_path(self, key: str) -> str:
        return self._full_key(key)

    def get_presigned_url(
        self,
        key: str,
        expires_in: int | None = None,
        download_name: str | None = None,
    ) -> str:
        full_key = self._full_key(key)
        lifetime = self._resolve_expiry(expires_in)
        self._head(key)

        params: dict[str, Any] = {"Bucket": self._bucket, "Key": full_key}
        safe_download_name = sanitize_download_name(download_name)
        if safe_download_name is not None:
            params["ResponseContentDisposition"] = build_attachment_content_disposition(safe_download_name)

        url = self._call(
            "presigned link",
            key,
            self._client.generate_presigned_url,
            ClientMethod="get_object",
            Params=params,
            ExpiresIn=lifetime,
        )
        # Never log the URL itself: it grants access until it expires.
        log.info("File storage presigned link key=%s expires_in=%s", key, lifetime)
        return url

    # *************************************************************
    # Operations
    # *************************************************************

    def health_check(self) -> None:
        try:
            self._client.head_bucket(Bucket=self._bucket)
        except _AWS_ERRORS as error:
            log.error("File storage health check failed backend=s3 code=%s", _error_code(error))
            raise StorageUnavailableException() from error

        log.info("File storage ready backend=s3 base_path=%s", self.base_path)

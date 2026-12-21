import io
import logging
from datetime import UTC, datetime
from urllib.parse import parse_qs, urlsplit

import boto3
import pytest
from botocore.stub import Stubber

from booking.exceptions.definitions.storage_exceptions import (
    FileAlreadyExistsException,
    InvalidFileKeyException,
    StorageOperationException,
    StorageUnavailableException,
    StoredFileNotFoundException,
)
from booking.storage.s3.storage import S3FileStorage

BUCKET = "hospitia-test-bucket"
BASE_PATH = "prod/booking"
SECRET_ACCESS_KEY = "test-secret-access-key-value"
LAST_MODIFIED = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)


@pytest.fixture
def client():
    return boto3.client(
        "s3",
        region_name="ap-south-1",
        aws_access_key_id="AKIATESTACCESSKEY",
        aws_secret_access_key=SECRET_ACCESS_KEY,
    )


@pytest.fixture
def storage(client) -> S3FileStorage:
    return S3FileStorage(
        base_path=BASE_PATH,
        presigned_url_expiry_seconds=300,
        bucket=BUCKET,
        region="ap-south-1",
        access_key_id="AKIATESTACCESSKEY",
        secret_access_key=SECRET_ACCESS_KEY,
        client=client,
    )


@pytest.fixture
def stubber(client):
    with Stubber(client) as stub:
        yield stub
        stub.assert_no_pending_responses()


def head_response(size: int = 5, content_type: str = "text/plain", metadata: dict[str, str] | None = None) -> dict:
    return {
        "ContentLength": size,
        "ContentType": content_type,
        "ETag": '"abc123"',
        "LastModified": LAST_MODIFIED,
        "Metadata": metadata or {},
    }


def add_head(stubber: Stubber, full_key: str, **kwargs) -> None:
    stubber.add_response("head_object", head_response(**kwargs), {"Bucket": BUCKET, "Key": full_key})


def add_head_missing(stubber: Stubber, full_key: str) -> None:
    stubber.add_client_error(
        "head_object", service_error_code="404", http_status_code=404, expected_params={"Bucket": BUCKET, "Key": full_key}
    )


def test_upload_bytes_uses_conditional_write_under_base_path(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_response(
        "put_object",
        {"ETag": '"abc123"'},
        {
            "Bucket": BUCKET,
            "Key": "prod/booking/a/b.txt",
            "Body": b"hello",
            "ContentType": "text/plain",
            "Metadata": {"owner": "42"},
            "IfNoneMatch": "*",
        },
    )
    add_head(stubber, "prod/booking/a/b.txt", metadata={"owner": "42"})

    info = storage.upload("a/b.txt", b"hello", "text/plain", metadata={"owner": "42"})

    assert info.key == "a/b.txt"
    assert info.path == "prod/booking/a/b.txt"
    assert storage.get_path("a/b.txt") == "prod/booking/a/b.txt"
    assert info.etag == "abc123"
    assert info.metadata == {"owner": "42"}
    assert info.last_modified == LAST_MODIFIED


def test_upload_bytes_with_overwrite_is_unconditional(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_response(
        "put_object",
        {},
        {"Bucket": BUCKET, "Key": "prod/booking/a.txt", "Body": b"x", "ContentType": "text/plain", "Metadata": {}},
    )
    add_head(stubber, "prod/booking/a.txt", size=1)

    assert storage.upload("a.txt", b"x", "text/plain", overwrite=True).size == 1


def test_upload_existing_key_raises_already_exists(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_client_error("put_object", service_error_code="PreconditionFailed", http_status_code=412)

    with pytest.raises(FileAlreadyExistsException):
        storage.upload("a.txt", b"x", "text/plain")


def test_upload_file_like_checks_existence_first(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head(stubber, "prod/booking/a.txt")

    with pytest.raises(FileAlreadyExistsException):
        storage.upload("a.txt", io.BytesIO(b"x"), "text/plain")


def test_upload_file_like_uses_managed_transfer(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head_missing(stubber, "prod/booking/a.txt")
    # The managed transfer adds its own parameters (checksums), so only the
    # call itself is stubbed here.
    stubber.add_response("put_object", {})
    add_head(stubber, "prod/booking/a.txt", size=1)

    assert storage.upload("a.txt", io.BytesIO(b"x"), "text/plain").size == 1


def test_get_info_and_exists(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head(stubber, "prod/booking/a.txt", content_type="application/pdf", metadata={"guest": "7"})
    add_head_missing(stubber, "prod/booking/missing.txt")

    info = storage.get_info("a.txt")
    assert info.content_type == "application/pdf"
    assert info.metadata == {"guest": "7"}
    assert storage.exists("missing.txt") is False


def test_stream_returns_chunks(storage: S3FileStorage, stubber: Stubber) -> None:
    from botocore.response import StreamingBody

    body = StreamingBody(io.BytesIO(b"0123456789"), 10)
    stubber.add_response("get_object", {"Body": body}, {"Bucket": BUCKET, "Key": "prod/booking/a.txt"})

    assert list(storage.stream("a.txt", chunk_size=4)) == [b"0123", b"4567", b"89"]


def test_stream_missing_key_raises_before_first_chunk(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_client_error("get_object", service_error_code="NoSuchKey", http_status_code=404)

    with pytest.raises(StoredFileNotFoundException):
        storage.stream("missing.txt")


def test_copy_preserves_metadata_and_is_conditional(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head(stubber, "prod/booking/src.pdf")
    stubber.add_response(
        "copy_object",
        {},
        {
            "Bucket": BUCKET,
            "Key": "prod/booking/dest.pdf",
            "CopySource": {"Bucket": BUCKET, "Key": "prod/booking/src.pdf"},
            "MetadataDirective": "COPY",
            "IfNoneMatch": "*",
        },
    )
    add_head(stubber, "prod/booking/dest.pdf")

    assert storage.copy("src.pdf", "dest.pdf").key == "dest.pdf"


def test_copy_missing_source_raises_not_found(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head_missing(stubber, "prod/booking/missing.pdf")

    with pytest.raises(StoredFileNotFoundException):
        storage.copy("missing.pdf", "dest.pdf")


def test_move_copies_then_deletes(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head(stubber, "prod/booking/src.pdf")
    stubber.add_response("copy_object", {})
    add_head(stubber, "prod/booking/dest.pdf")
    stubber.add_response("delete_object", {}, {"Bucket": BUCKET, "Key": "prod/booking/src.pdf"})

    assert storage.move("src.pdf", "dest.pdf").key == "dest.pdf"


def test_move_reports_failed_source_delete(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head(stubber, "prod/booking/src.pdf")
    stubber.add_response("copy_object", {})
    add_head(stubber, "prod/booking/dest.pdf")
    stubber.add_client_error("delete_object", service_error_code="AccessDenied", http_status_code=403)

    with pytest.raises(StorageOperationException):
        storage.move("src.pdf", "dest.pdf")


def test_list_files_maps_keys_and_cursor(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_response(
        "list_objects_v2",
        {
            "Contents": [
                {"Key": "prod/booking/x/", "Size": 0, "LastModified": LAST_MODIFIED},
                {"Key": "prod/booking/x/a.txt", "Size": 3, "ETag": '"e1"', "LastModified": LAST_MODIFIED},
            ],
            "CommonPrefixes": [{"Prefix": "prod/booking/x/sub/"}],
            "IsTruncated": True,
            "NextContinuationToken": "token-2",
        },
        {"Bucket": BUCKET, "Prefix": "prod/booking/x/", "MaxKeys": 2, "Delimiter": "/", "ContinuationToken": "token-1"},
    )

    page = storage.list_files("x/", recursive=False, page_size=2, cursor="token-1")

    assert [file.key for file in page.files] == ["x/a.txt"]
    assert page.files[0].etag == "e1"
    assert page.folders == ["x/sub/"]
    assert page.next_cursor == "token-2"


def test_list_files_last_page_has_no_cursor(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_response(
        "list_objects_v2",
        {"IsTruncated": False},
        {"Bucket": BUCKET, "Prefix": "prod/booking/", "MaxKeys": 100},
    )

    page = storage.list_files()
    assert page.files == [] and page.next_cursor is None


def test_delete_many_batches_and_reports_failures(storage: S3FileStorage, stubber: Stubber) -> None:
    keys = [f"k/{index}.txt" for index in range(1001)]
    stubber.add_response(
        "delete_objects",
        {"Errors": [{"Key": "prod/booking/k/5.txt", "Code": "AccessDenied"}]},
        {"Bucket": BUCKET, "Delete": {"Objects": [{"Key": f"prod/booking/{key}"} for key in keys[:1000]], "Quiet": True}},
    )
    stubber.add_response("delete_objects", {}, {"Bucket": BUCKET, "Delete": {"Objects": [{"Key": "prod/booking/k/1000.txt"}], "Quiet": True}})

    result = storage.delete_many([*keys, "k/0.txt", "/bad"])

    assert len(result.deleted) == 1000
    assert set(result.failed) == {"k/5.txt", "/bad"}


def test_delete_prefix_deletes_every_page(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_response(
        "list_objects_v2",
        {
            "Contents": [{"Key": "prod/booking/x/a"}, {"Key": "prod/booking/x/b"}],
            "IsTruncated": True,
            "NextContinuationToken": "t2",
        },
        {"Bucket": BUCKET, "Prefix": "prod/booking/x/"},
    )
    stubber.add_response("delete_objects", {})
    stubber.add_response(
        "list_objects_v2",
        {"Contents": [{"Key": "prod/booking/x/c"}], "IsTruncated": False},
        {"Bucket": BUCKET, "Prefix": "prod/booking/x/", "ContinuationToken": "t2"},
    )
    stubber.add_response("delete_objects", {})

    assert storage.delete_prefix("x/") == 3


def test_delete_prefix_rejects_empty_prefix(storage: S3FileStorage) -> None:
    with pytest.raises(InvalidFileKeyException):
        storage.delete_prefix("")


def test_presigned_url(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head(stubber, "prod/booking/a.pdf")

    url = storage.get_presigned_url("a.pdf", download_name="Invoice.pdf")
    parts = urlsplit(url)
    query = parse_qs(parts.query)

    assert parts.netloc.startswith(BUCKET)
    assert parts.path == "/prod/booking/a.pdf"
    assert query["X-Amz-Expires"] == ["300"]
    assert query["response-content-disposition"] == [
        "attachment; filename=\"Invoice.pdf\"; filename*=UTF-8''Invoice.pdf"
    ]


@pytest.mark.parametrize("expires_in", [0, 3601])
def test_presigned_url_rejects_out_of_range_expiry(storage: S3FileStorage, expires_in: int) -> None:
    with pytest.raises(ValueError):
        storage.get_presigned_url("a.pdf", expires_in=expires_in)


def test_presigned_url_of_missing_file_raises(storage: S3FileStorage, stubber: Stubber) -> None:
    add_head_missing(stubber, "prod/booking/missing.pdf")

    with pytest.raises(StoredFileNotFoundException):
        storage.get_presigned_url("missing.pdf")


def test_health_check(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_response("head_bucket", {}, {"Bucket": BUCKET})
    storage.health_check()

    stubber.add_client_error("head_bucket", service_error_code="403", http_status_code=403)
    with pytest.raises(StorageUnavailableException):
        storage.health_check()


def test_unexpected_error_maps_to_operation_exception(storage: S3FileStorage, stubber: Stubber) -> None:
    stubber.add_client_error("delete_object", service_error_code="AccessDenied", http_status_code=403)

    with pytest.raises(StorageOperationException):
        storage.delete("a.txt")


def test_logs_never_contain_secrets_or_signed_urls(
    storage: S3FileStorage, stubber: Stubber, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG, logger="booking")
    add_head(stubber, "prod/booking/a.pdf")
    stubber.add_client_error("delete_object", service_error_code="AccessDenied", http_status_code=403)
    stubber.add_client_error("head_bucket", service_error_code="403", http_status_code=403)

    url = storage.get_presigned_url("a.pdf")
    with pytest.raises(StorageOperationException):
        storage.delete("a.txt")
    with pytest.raises(StorageUnavailableException):
        storage.health_check()

    assert "X-Amz-Signature" in url
    assert caplog.records
    for record in caplog.records:
        message = record.getMessage()
        assert SECRET_ACCESS_KEY not in message
        assert "X-Amz-Signature" not in message


def test_presigned_url_uses_the_regional_host() -> None:
    # Built without an injected client, exactly as the factory does. The
    # global s3.amazonaws.com host rejects SigV4 links of buckets outside
    # us-east-1, so the link must name the bucket's region.
    regional_storage = S3FileStorage(
        base_path=BASE_PATH,
        presigned_url_expiry_seconds=300,
        bucket=BUCKET,
        region="ap-southeast-2",
        access_key_id="AKIATESTACCESSKEY",
        secret_access_key=SECRET_ACCESS_KEY,
    )
    with Stubber(regional_storage._client) as stub:
        add_head(stub, "prod/booking/a.pdf")
        url = regional_storage.get_presigned_url("a.pdf")

    parts = urlsplit(url)
    assert parts.netloc == f"{BUCKET}.s3.ap-southeast-2.amazonaws.com"
    assert "ap-southeast-2" in parse_qs(parts.query)["X-Amz-Credential"][0]

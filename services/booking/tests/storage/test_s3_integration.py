"""
Opt-in test against a real S3 bucket.

Runs only with `uv run pytest -m s3_integration` and when every
FILE_STORAGE_S3_* variable is set in the service `.env` (or the process
environment). Everything is written under a throwaway base path
`test/booking/<uuid>` and deleted afterwards. Use a test bucket, never the
production one.
"""

import io
import os
import urllib.request
import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest
from dotenv import dotenv_values

from booking.storage.s3.storage import S3FileStorage

pytestmark = pytest.mark.s3_integration

S3_VARIABLES = (
    "FILE_STORAGE_S3_BUCKET",
    "FILE_STORAGE_S3_REGION",
    "FILE_STORAGE_S3_ACCESS_KEY_ID",
    "FILE_STORAGE_S3_SECRET_ACCESS_KEY",
)


def load_s3_values() -> dict[str, str]:
    env_file = Path(__file__).resolve().parents[2] / ".env"
    values = {name: value for name, value in dotenv_values(env_file).items() if value} if env_file.exists() else {}
    values.update({name: os.environ[name] for name in S3_VARIABLES if os.environ.get(name)})
    return {name: values[name] for name in S3_VARIABLES if name in values}


@pytest.fixture(scope="module")
def storage() -> Iterator[S3FileStorage]:
    values = load_s3_values()
    missing = [name for name in S3_VARIABLES if name not in values]
    if missing:
        pytest.skip(f"Set {', '.join(missing)} in .env to run the S3 integration test.")

    test_storage = S3FileStorage(
        base_path=f"test/booking/{uuid.uuid4()}",
        presigned_url_expiry_seconds=60,
        bucket=values["FILE_STORAGE_S3_BUCKET"],
        region=values["FILE_STORAGE_S3_REGION"],
        access_key_id=values["FILE_STORAGE_S3_ACCESS_KEY_ID"],
        secret_access_key=values["FILE_STORAGE_S3_SECRET_ACCESS_KEY"],
    )
    test_storage.health_check()
    try:
        yield test_storage
    finally:
        # Nothing may stay behind in the bucket.
        for prefix in ("docs/", "moved/"):
            test_storage.delete_prefix(prefix)


def test_full_lifecycle(storage: S3FileStorage) -> None:
    content = os.urandom(300_000)

    info = storage.upload("docs/a.bin", io.BytesIO(content), "application/octet-stream", metadata={"case": "1"})
    assert info.size == len(content)
    assert storage.get_info("docs/a.bin").metadata == {"case": "1"}
    assert b"".join(storage.stream("docs/a.bin")) == content

    storage.upload("docs/small.txt", b"hello", "text/plain")
    with pytest.raises(Exception, match="already exists"):
        storage.upload("docs/small.txt", b"again", "text/plain")

    keys = [file.key for file in storage.list_files("docs/").files]
    assert keys == ["docs/a.bin", "docs/small.txt"]

    copied = storage.copy("docs/small.txt", "docs/copy.txt")
    assert copied.content_type == "text/plain"
    storage.move("docs/copy.txt", "moved/copy.txt")
    assert storage.exists("docs/copy.txt") is False

    url = storage.get_presigned_url("docs/small.txt", download_name="Small file.txt")
    with urllib.request.urlopen(url, timeout=30) as response:
        assert response.read() == b"hello"
        assert "attachment" in response.headers["Content-Disposition"]

    result = storage.delete_many(["docs/small.txt", "docs/missing.txt"])
    assert result.failed == {}
    assert storage.delete_prefix("docs/") == 1

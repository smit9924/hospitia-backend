import io
import os
import stat
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from booking.exceptions.definitions.storage_exceptions import (
    FileAlreadyExistsException,
    InvalidFileKeyException,
    StorageUnavailableException,
    StoredFileNotFoundException,
)
from booking.storage.local.storage import LocalFileStorage

BASE_PATH = "local/booking"
BASE_URL = "http://files.localhost"


@pytest.fixture
def storage(tmp_path: Path) -> LocalFileStorage:
    return LocalFileStorage(
        base_path=BASE_PATH,
        presigned_url_expiry_seconds=300,
        root_dir=tmp_path,
        base_url=BASE_URL,
    )


def test_upload_stores_under_base_path(storage: LocalFileStorage, tmp_path: Path) -> None:
    info = storage.upload("a/b.txt", b"hello", "text/plain", metadata={"owner": "42"})

    stored_path = tmp_path / BASE_PATH / "a/b.txt"
    assert stored_path.read_bytes() == b"hello"
    assert info.key == "a/b.txt"
    assert info.path == str(stored_path)
    assert info.size == 5
    assert info.content_type == "text/plain"
    assert info.metadata == {"owner": "42"}
    assert info.last_modified.tzinfo is not None
    assert storage.get_path("a/b.txt") == str(stored_path)
    # Readable by nginx, which runs as another user.
    assert stat.S_IMODE(stored_path.stat().st_mode) == 0o644


def test_upload_streams_file_like_objects(storage: LocalFileStorage) -> None:
    content = os.urandom(200_000)
    storage.upload("big.bin", io.BytesIO(content), "application/octet-stream")
    assert storage.get_bytes("big.bin") == content


def test_upload_without_overwrite_keeps_original(storage: LocalFileStorage) -> None:
    storage.upload("a.txt", b"original", "text/plain")

    with pytest.raises(FileAlreadyExistsException):
        storage.upload("a.txt", b"new", "text/plain")
    assert storage.get_bytes("a.txt") == b"original"

    storage.upload("a.txt", b"new", "text/markdown", overwrite=True)
    assert storage.get_bytes("a.txt") == b"new"
    assert storage.get_info("a.txt").content_type == "text/markdown"


def test_upload_leaves_no_temporary_files(storage: LocalFileStorage, tmp_path: Path) -> None:
    storage.upload("a.txt", b"x", "text/plain")
    with pytest.raises(FileAlreadyExistsException):
        storage.upload("a.txt", b"y", "text/plain")

    names = sorted(path.name for path in (tmp_path / BASE_PATH).iterdir())
    assert names == ["a.txt", "a.txt.meta.json"]


def test_stream_yields_bounded_chunks(storage: LocalFileStorage) -> None:
    storage.upload("a.txt", b"0123456789", "text/plain")
    chunks = list(storage.stream("a.txt", chunk_size=4))
    assert chunks == [b"0123", b"4567", b"89"]


@pytest.mark.parametrize(
    "operation",
    [
        lambda storage: storage.get_bytes("missing.txt"),
        lambda storage: storage.stream("missing.txt"),
        lambda storage: storage.get_info("missing.txt"),
        lambda storage: storage.copy("missing.txt", "b.txt"),
        lambda storage: storage.move("missing.txt", "b.txt"),
        lambda storage: storage.get_presigned_url("missing.txt"),
    ],
)
def test_missing_file_raises_not_found(storage: LocalFileStorage, operation) -> None:
    with pytest.raises(StoredFileNotFoundException):
        operation(storage)


def test_exists(storage: LocalFileStorage) -> None:
    assert storage.exists("a.txt") is False
    storage.upload("a.txt", b"x", "text/plain")
    assert storage.exists("a.txt") is True


def test_directory_is_not_a_file(storage: LocalFileStorage) -> None:
    storage.upload("folder/a.txt", b"x", "text/plain")
    assert storage.exists("folder") is False
    with pytest.raises(StoredFileNotFoundException):
        storage.stream("folder")


@pytest.mark.parametrize("key", ["", "/x", "a/../b", "a\\b", "a//b", "a" * 901])
def test_invalid_keys_raise_before_io(storage: LocalFileStorage, tmp_path: Path, key: str) -> None:
    with pytest.raises(InvalidFileKeyException):
        storage.upload(key, b"x", "text/plain")
    assert list(tmp_path.iterdir()) == []


def test_symlink_escaping_the_storage_is_rejected(storage: LocalFileStorage, tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.txt").write_text("secret")
    (tmp_path / BASE_PATH).mkdir(parents=True)
    (tmp_path / BASE_PATH / "link").symlink_to(outside)

    with pytest.raises(InvalidFileKeyException):
        storage.get_bytes("link/secret.txt")


def test_copy_and_move_keep_content_type_and_metadata(storage: LocalFileStorage) -> None:
    storage.upload("src.pdf", b"pdf", "application/pdf", metadata={"guest": "7"})

    copied = storage.copy("src.pdf", "copy.pdf")
    assert copied.content_type == "application/pdf"
    assert copied.metadata == {"guest": "7"}
    assert storage.exists("src.pdf")

    with pytest.raises(FileAlreadyExistsException):
        storage.copy("src.pdf", "copy.pdf")

    moved = storage.move("src.pdf", "moved/dest.pdf")
    assert moved.key == "moved/dest.pdf"
    assert moved.metadata == {"guest": "7"}
    assert storage.get_bytes("moved/dest.pdf") == b"pdf"
    assert storage.exists("src.pdf") is False


def test_list_files_pages_through_every_file(storage: LocalFileStorage) -> None:
    for index in range(250):
        storage.upload(f"x/{index:03}.txt", b"x", "text/plain")
    storage.upload("x/sub/deep.txt", b"x", "text/plain")
    storage.upload("y/other.txt", b"x", "text/plain")

    seen: list[str] = []
    pages = 0
    cursor: str | None = None
    while True:
        page = storage.list_files("x/", page_size=100, cursor=cursor)
        pages += 1
        seen.extend(file.key for file in page.files)
        cursor = page.next_cursor
        if cursor is None:
            break

    assert pages == 3
    assert seen == sorted(seen)
    assert len(seen) == len(set(seen)) == 251
    assert "x/sub/deep.txt" in seen
    assert all(not key.endswith(".meta.json") for key in seen)


def test_list_files_non_recursive_returns_folders(storage: LocalFileStorage) -> None:
    storage.upload("x/a.txt", b"x", "text/plain")
    storage.upload("x/sub/deep.txt", b"x", "text/plain")

    page = storage.list_files("x/", recursive=False)
    assert [file.key for file in page.files] == ["x/a.txt"]
    assert page.folders == ["x/sub/"]
    assert page.next_cursor is None


def test_list_files_on_missing_prefix_is_empty(storage: LocalFileStorage) -> None:
    page = storage.list_files("nothing/")
    assert page.files == [] and page.folders == [] and page.next_cursor is None


def test_list_files_rejects_bad_arguments(storage: LocalFileStorage) -> None:
    with pytest.raises(ValueError):
        storage.list_files(page_size=0)
    with pytest.raises(ValueError):
        storage.list_files(cursor="!!not-base64!!")


def test_delete_operations(storage: LocalFileStorage) -> None:
    storage.delete("missing.txt")

    storage.upload("a.txt", b"x", "text/plain")
    storage.upload("b.txt", b"x", "text/plain")
    result = storage.delete_many(["a.txt", "missing.txt", "a.txt", "../bad"])
    assert result.deleted == ["a.txt", "missing.txt"]
    assert list(result.failed) == ["../bad"]
    assert storage.exists("a.txt") is False

    for index in range(3):
        storage.upload(f"x/{index}.txt", b"x", "text/plain")
    assert storage.delete_prefix("x/") == 3
    assert storage.list_files("x/").files == []
    assert storage.exists("b.txt")

    with pytest.raises(InvalidFileKeyException):
        storage.delete_prefix("")


def test_delete_removes_sidecar(storage: LocalFileStorage, tmp_path: Path) -> None:
    storage.upload("a.txt", b"x", "text/plain")
    storage.delete("a.txt")
    assert list((tmp_path / BASE_PATH).iterdir()) == []


def test_presigned_url_has_s3_like_shape(storage: LocalFileStorage) -> None:
    storage.upload("guests/José ID.pdf", b"x", "application/pdf")

    url = storage.get_presigned_url("guests/José ID.pdf", download_name="Facture été.pdf")
    parts = urlsplit(url)
    query = parse_qs(parts.query)

    assert f"{parts.scheme}://{parts.netloc}" == BASE_URL
    assert parts.path == "/local/booking/guests/Jos%C3%A9%20ID.pdf"
    assert query["download"] == ["Facture été.pdf"]
    assert "%20" in parts.query  # spaces encoded as %20, as RFC 5987 expects
    assert int(query["expires"][0]) > 0

    assert "download" not in storage.get_presigned_url("guests/José ID.pdf")


@pytest.mark.parametrize("expires_in", [0, -1, 3601])
def test_presigned_url_rejects_out_of_range_expiry(storage: LocalFileStorage, expires_in: int) -> None:
    storage.upload("a.txt", b"x", "text/plain")
    with pytest.raises(ValueError):
        storage.get_presigned_url("a.txt", expires_in=expires_in)


def test_health_check_creates_the_storage_folder(storage: LocalFileStorage, tmp_path: Path) -> None:
    storage.health_check()
    assert (tmp_path / BASE_PATH).is_dir()
    assert list((tmp_path / BASE_PATH).iterdir()) == []


def test_health_check_fails_when_root_is_not_usable(tmp_path: Path) -> None:
    blocker = tmp_path / "file"
    blocker.write_text("not a directory")
    storage = LocalFileStorage(BASE_PATH, 300, root_dir=blocker, base_url=BASE_URL)

    with pytest.raises(StorageUnavailableException):
        storage.health_check()


def test_constructor_validation(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        LocalFileStorage(BASE_PATH, 300, root_dir="relative/dir", base_url=BASE_URL)
    with pytest.raises(ValueError):
        LocalFileStorage("/abs/booking", 300, root_dir=tmp_path, base_url=BASE_URL)
    with pytest.raises(ValueError):
        LocalFileStorage(BASE_PATH, 7200, root_dir=tmp_path, base_url=BASE_URL)

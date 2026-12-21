import io

import pytest

from booking.exceptions.definitions.storage_exceptions import InvalidFileKeyException
from booking.storage.utils import (
    ChunkIterator,
    build_attachment_content_disposition,
    get_storage_base_path,
    sanitize_download_name,
    validate_file_key,
    validate_file_prefix,
)
from booking.types.enums import EnvironmentName

INVALID_KEYS = [
    "",
    "   ",
    "/x",
    "a/../b",
    "../a",
    "a/./b",
    "a\\b",
    "a//b",
    "a/",
    "a\x00b",
    "a\nb",
    "a/" + "b" * 899,
    "doc.pdf.meta.json",
    "a/.upload-x",
]


@pytest.mark.parametrize("key", INVALID_KEYS)
def test_invalid_keys_are_rejected(key: str) -> None:
    with pytest.raises(InvalidFileKeyException):
        validate_file_key(key)


@pytest.mark.parametrize("key", ["a.txt", "guests/42/id-proof.pdf", "guests/José ID.pdf", "a/.hidden", "x" * 900])
def test_valid_keys_are_accepted(key: str) -> None:
    assert validate_file_key(key) == key


def test_prefix_rules() -> None:
    assert validate_file_prefix("") == ""
    assert validate_file_prefix("guests/") == "guests/"
    assert validate_file_prefix("guests/4") == "guests/4"
    with pytest.raises(InvalidFileKeyException):
        validate_file_prefix("", allow_empty=False)
    for prefix in ("/guests", "a/../b/", "a//", " "):
        with pytest.raises(InvalidFileKeyException):
            validate_file_prefix(prefix)


def test_base_path_per_environment() -> None:
    assert get_storage_base_path(EnvironmentName.LOCAL) == "local/booking"
    assert get_storage_base_path(EnvironmentName.PRODUCTION) == "prod/booking"


def test_base_path_of_unknown_environment_raises() -> None:
    with pytest.raises(ValueError):
        get_storage_base_path("staging")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, None),
        ("Invoice.pdf", "Invoice.pdf"),
        ('a"b\\c/d\r\n.pdf', "ab_c_d.pdf"),
        ("  ..  ", None),
        ("Facture été.pdf", "Facture été.pdf"),
    ],
)
def test_sanitize_download_name(raw: str | None, expected: str | None) -> None:
    assert sanitize_download_name(raw) == expected


def test_content_disposition_has_ascii_fallback_and_utf8_name() -> None:
    value = build_attachment_content_disposition("Facture été.pdf")
    assert value == "attachment; filename=\"Facture _t_.pdf\"; filename*=UTF-8''Facture%20%C3%A9t%C3%A9.pdf"


class _TrackingStream(io.BytesIO):
    closed_calls = 0

    def close(self) -> None:
        self.closed_calls += 1
        super().close()


def test_chunk_iterator_yields_chunks_and_closes_at_end() -> None:
    source = _TrackingStream(b"abcdefg")
    chunks = list(ChunkIterator(source, 3))
    assert chunks == [b"abc", b"def", b"g"]
    assert source.closed_calls == 1


def test_chunk_iterator_closes_when_closed_early() -> None:
    source = _TrackingStream(b"abcdefg")
    iterator = ChunkIterator(source, 3)
    assert next(iterator) == b"abc"
    iterator.close()
    iterator.close()
    assert source.closed_calls == 1
    assert list(iterator) == []

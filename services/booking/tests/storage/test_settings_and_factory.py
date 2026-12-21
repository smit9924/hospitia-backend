from collections.abc import Callable
from pathlib import Path

import pytest
from dotenv import dotenv_values
from pydantic import ValidationError

from booking.core.config import Settings, settings
from booking.storage import general
from booking.storage.local.storage import LocalFileStorage
from booking.storage.s3.storage import S3FileStorage
from booking.types.enums import EnvironmentName, FileStorageType

SAMPLE_ENV = Path(__file__).resolve().parents[2] / ".sample.env"

S3_VALUES = {
    "FILE_STORAGE_TYPE": "s3",
    "FILE_STORAGE_S3_BUCKET": "bucket",
    "FILE_STORAGE_S3_REGION": "ap-south-1",
    "FILE_STORAGE_S3_ACCESS_KEY_ID": "AKIATEST",
    "FILE_STORAGE_S3_SECRET_ACCESS_KEY": "secret",
}

SettingsBuilder = Callable[..., Settings]


@pytest.fixture
def build_settings(monkeypatch: pytest.MonkeyPatch) -> SettingsBuilder:
    """
    Return a builder of settings from the `.sample.env` values plus overrides.

    Values go through the process environment, as when the service runs, so
    list values such as ALLOWED_ORIGINS are decoded the same way. The
    developer's `.env` is ignored.
    """

    def build(*, remove: tuple[str, ...] = (), **overrides: str) -> Settings:
        values = {name: value for name, value in dotenv_values(SAMPLE_ENV).items() if value}
        values.update(overrides)
        for name in [*S3_VALUES, *values]:
            monkeypatch.delenv(name, raising=False)
        for name, value in values.items():
            if name not in remove:
                monkeypatch.setenv(name, value)
        return Settings(_env_file=None)  # type: ignore[call-arg]

    return build


def test_sample_env_is_a_valid_local_configuration(build_settings: SettingsBuilder) -> None:
    sample = build_settings()
    assert sample.FILE_STORAGE_TYPE == FileStorageType.LOCAL
    assert sample.FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS == 300


def test_s3_requires_all_s3_variables(build_settings: SettingsBuilder) -> None:
    with pytest.raises(ValidationError) as error:
        build_settings(FILE_STORAGE_TYPE="s3", FILE_STORAGE_S3_BUCKET="bucket")

    message = str(error.value)
    assert "FILE_STORAGE_S3_REGION, FILE_STORAGE_S3_ACCESS_KEY_ID, FILE_STORAGE_S3_SECRET_ACCESS_KEY" in message
    assert "FILE_STORAGE_S3_BUCKET" not in message


def test_s3_with_all_variables_is_valid_and_hides_the_secret(build_settings: SettingsBuilder) -> None:
    s3_settings = build_settings(**S3_VALUES)
    assert s3_settings.FILE_STORAGE_TYPE == FileStorageType.S3
    assert "secret" not in repr(s3_settings.FILE_STORAGE_S3_SECRET_ACCESS_KEY)


def test_production_refuses_local_storage(build_settings: SettingsBuilder) -> None:
    with pytest.raises(ValidationError, match="not allowed when ENVIRONMENT=production"):
        build_settings(ENVIRONMENT="production", FILE_STORAGE_TYPE="local")

    assert build_settings(ENVIRONMENT="production", **S3_VALUES).ENVIRONMENT == EnvironmentName.PRODUCTION


def test_local_storage_may_use_s3(build_settings: SettingsBuilder) -> None:
    assert build_settings(ENVIRONMENT="local", **S3_VALUES).FILE_STORAGE_TYPE == FileStorageType.S3


def test_local_storage_requires_its_variables(build_settings: SettingsBuilder) -> None:
    with pytest.raises(ValidationError, match="FILE_STORAGE_LOCAL_BASE_URL"):
        build_settings(remove=("FILE_STORAGE_LOCAL_BASE_URL",))

    with pytest.raises(ValidationError, match="absolute"):
        build_settings(FILE_STORAGE_LOCAL_ROOT_DIR="relative/dir")


def test_storage_type_is_required(build_settings: SettingsBuilder) -> None:
    with pytest.raises(ValidationError, match="FILE_STORAGE_TYPE"):
        build_settings(remove=("FILE_STORAGE_TYPE",))


@pytest.mark.parametrize("value", ["0", "3601"])
def test_expiry_must_be_in_range(build_settings: SettingsBuilder, value: str) -> None:
    with pytest.raises(ValidationError, match="FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS"):
        build_settings(FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS=value)


def test_unknown_storage_type_is_rejected(build_settings: SettingsBuilder) -> None:
    with pytest.raises(ValidationError):
        build_settings(FILE_STORAGE_TYPE="ftp")


def test_factory_returns_a_singleton_of_the_configured_type(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(general, "_file_storage", None)
    monkeypatch.setattr(settings, "ENVIRONMENT", EnvironmentName.LOCAL)
    monkeypatch.setattr(settings, "FILE_STORAGE_TYPE", FileStorageType.LOCAL)
    monkeypatch.setattr(settings, "FILE_STORAGE_LOCAL_ROOT_DIR", tmp_path)
    monkeypatch.setattr(settings, "FILE_STORAGE_LOCAL_BASE_URL", "http://files.localhost")

    first = general.get_file_storage()
    assert isinstance(first, LocalFileStorage)
    assert first.base_path == "local/booking"
    assert general.get_file_storage() is first


def test_factory_builds_s3_storage_with_environment_base_path(
    monkeypatch: pytest.MonkeyPatch, build_settings: SettingsBuilder
) -> None:
    s3_settings = build_settings(ENVIRONMENT="production", **S3_VALUES)
    monkeypatch.setattr(general, "_file_storage", None)
    monkeypatch.setattr(general, "settings", s3_settings)

    storage = general.get_file_storage()
    assert isinstance(storage, S3FileStorage)
    assert storage.base_path == "prod/booking"
    assert storage.get_path("a/b.txt") == "prod/booking/a/b.txt"


def test_factory_rejects_unsupported_type(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(general, "_file_storage", None)
    monkeypatch.setattr(settings, "FILE_STORAGE_TYPE", "ftp")

    with pytest.raises(ValueError, match="Unsupported file storage type"):
        general.get_file_storage()

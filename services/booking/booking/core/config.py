from os import path
from pathlib import Path

from pika.exchange_type import ExchangeType
from pydantic import PostgresDsn, SecretStr, computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from booking.schemas.logging_schemas import LoggingSettings
from booking.types.constants import FILE_STORAGE_PRESIGNED_URL_MAX_EXPIRY_SECONDS
from booking.types.enums import (
    EnvironmentName,
    FileStorageType,
    LogFormatName,
    LogLevelName,
)

BASE_DIR: Path = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file = path.join(BASE_DIR, "../", ".env"),
        env_ignore_empty = True,
        extra = "ignore",
    )

    app_name: str = "Booking Service"


    API_V1_STR: str = "/api/v1"  # Base path for API version 1 endpoints

    ENVIRONMENT: EnvironmentName = ...  # type: ignore
    SERVICE_NAME: str = ...  # type: ignore
    LOG_LEVEL: LogLevelName = ...  # type: ignore
    LOG_FORMAT: LogFormatName = ...  # type: ignore
    LOG_RETENTION_DAYS: int = ...  # type: ignore


    # Ignore Pylance type checks here. These fields are populated by Pydantic Settings at runtime,
    # and the application should fail loudly if any required environment variable is missing.

    # CORS
    ALLOWED_ORIGINS: list[str] = ... # type: ignore
    ALLOWED_CREDENTIALS: bool = ... # type: ignore
    ALLOWED_METHODS: list[str] = ... # type: ignore
    ALLOWED_HEADERS: list[str] = ... # type: ignore
    # Regular expression of extra allowed origins: the organization websites
    # (`<subdomain>.<site suffix>`), which can't be listed one by one.
    ALLOWED_ORIGIN_REGEX: str | None = None

    # Organization websites. `{subdomain}` is replaced by the organization's
    # domain name, e.g. `https://{subdomain}.hospitia.in`.
    ORGANIZATION_SITE_URL_TEMPLATE: str = ... # type: ignore
    # Public base URL of this service's API (including the version prefix),
    # used to build the links of public website images.
    PUBLIC_API_BASE_URL: str = ... # type: ignore

    # Postgres configuration
    POSTGRES_SERVER: str = ... # type: ignore
    POSTGRES_PORT: int = ... # type: ignore
    POSTGRES_DB: str = ... # type: ignore
    POSTGRES_USER: str = ... # type: ignore
    POSTGRES_PASSWORD: str = ... # type: ignore

    # JWT configuration
    JWT_ENCRYPTION_ALGORITHM: str = ... # type: ignore
    JWT_ENCRYPTION_SECRET_KEY: str = ... # type: ignore

    MQ_CLIENT_TYPE: str = ... # type: ignore

    # RabbitMQ
    RABBITMQ_HOST: str = ...  # type: ignore
    RABBITMQ_PORT: int = ...  # type: ignore
    RABBITMQ_HEART_BEAT: int = ...  # type: ignore
    RABBITMQ_CONNECTION_TIMEOUT: int = ...  # type: ignore
    RABBITMQ_RETRY_ATTEMPTS: int = ...  # type: ignore
    RABBITMQ_RETRY_DELAY: int = ...  # type: ignore
    RABBITMQ_USERNAME: str = ...  # type: ignore
    RABBITMQ_PASSWORD: str = ...  # type: ignore
    RABBITMQ_PUBLISH_RETRY_ATTEMPTS: int = ...  # type: ignore
    RABBITMQ_PUBLISH_RETRY_DELAY: int = ...  # type: ignore
    RABBITMQ_CONSUMER_RETRY_DELAY: int = ...  # type: ignore
    RABBITMQ_CONSUMER_PREFETCH_COUNT: int = ...  # type: ignore

    # Notification topology
    EMAIL_NOTIFICATION_EXCHANGE: str = ... # type: ignore
    EMAIL_NOTIFICATION_EXCHANGE_TYPE: ExchangeType = ... # type: ignore
    FORGOT_PASSWORD_EMAIL_QUEUE: str = ... # type: ignore
    FORGOT_PASSWORD_EMAIL_QUEUE_ROUTING_KEY: str = ... # type: ignore
    BOOKING_CONFIRMED_EMAIL_QUEUE: str = ... # type: ignore
    BOOKING_CONFIRMED_EMAIL_QUEUE_ROUTING_KEY: str = ... # type: ignore
    BOOKING_UPDATED_EMAIL_QUEUE: str = ... # type: ignore
    BOOKING_UPDATED_EMAIL_QUEUE_ROUTING_KEY: str = ... # type: ignore
    BOOKING_CANCELLED_EMAIL_QUEUE: str = ... # type: ignore
    BOOKING_CANCELLED_EMAIL_QUEUE_ROUTING_KEY: str = ... # type: ignore

    USER_EVENTS_EXCHANGE: str = ... # type: ignore
    USER_EVENTS_EXCHANGE_TYPE: ExchangeType = ... # type: ignore
    USER_CREATED_QUEUE: str = ... # type: ignore
    USER_CREATED_QUEUE_ROUTING_KEY: str = ... # type: ignore
    USER_CREATED_DEAD_LETTER_QUEUE: str = ... # type: ignore
    USER_CREATED_DEAD_LETTER_QUEUE_ROUTING_KEY: str = ... # type: ignore
    USER_CREATED_RETRY_COUNT: int = ... # type: ignore

    FRONTEND_BASE_URL: str = ... # type: ignore

    # File storage (booking.storage). The backend-specific fields are optional
    # here; `validate_file_storage_settings` makes the ones of the selected
    # FILE_STORAGE_TYPE required.
    FILE_STORAGE_TYPE: FileStorageType = ... # type: ignore
    FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS: int = ... # type: ignore
    FILE_STORAGE_LOCAL_ROOT_DIR: Path | None = None
    FILE_STORAGE_LOCAL_BASE_URL: str | None = None
    FILE_STORAGE_S3_BUCKET: str | None = None
    FILE_STORAGE_S3_REGION: str | None = None
    FILE_STORAGE_S3_ACCESS_KEY_ID: str | None = None
    FILE_STORAGE_S3_SECRET_ACCESS_KEY: SecretStr | None = None

    @model_validator(mode="after")
    def validate_file_storage_settings(self) -> "Settings":
        """
        Fail at startup on an unusable file storage configuration.

        - Production may never store files on a local disk.
        - The variables of the selected FILE_STORAGE_TYPE must all be set.
        - The default link lifetime must be within the allowed range.
        """

        if self.ENVIRONMENT == EnvironmentName.PRODUCTION and self.FILE_STORAGE_TYPE == FileStorageType.LOCAL:
            raise ValueError("FILE_STORAGE_TYPE=local is not allowed when ENVIRONMENT=production; use s3.")

        required_by_type: dict[FileStorageType, dict[str, object]] = {
            FileStorageType.LOCAL: {
                "FILE_STORAGE_LOCAL_ROOT_DIR": self.FILE_STORAGE_LOCAL_ROOT_DIR,
                "FILE_STORAGE_LOCAL_BASE_URL": self.FILE_STORAGE_LOCAL_BASE_URL,
            },
            FileStorageType.S3: {
                "FILE_STORAGE_S3_BUCKET": self.FILE_STORAGE_S3_BUCKET,
                "FILE_STORAGE_S3_REGION": self.FILE_STORAGE_S3_REGION,
                "FILE_STORAGE_S3_ACCESS_KEY_ID": self.FILE_STORAGE_S3_ACCESS_KEY_ID,
                "FILE_STORAGE_S3_SECRET_ACCESS_KEY": self.FILE_STORAGE_S3_SECRET_ACCESS_KEY,
            },
        }
        missing = [name for name, value in required_by_type[self.FILE_STORAGE_TYPE].items() if value is None]
        if missing:
            raise ValueError(
                f"FILE_STORAGE_TYPE={self.FILE_STORAGE_TYPE.value} requires these environment variables: "
                f"{', '.join(missing)}."
            )

        if self.FILE_STORAGE_LOCAL_ROOT_DIR is not None and not self.FILE_STORAGE_LOCAL_ROOT_DIR.is_absolute():
            raise ValueError("FILE_STORAGE_LOCAL_ROOT_DIR must be an absolute path.")

        if not 0 < self.FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS <= FILE_STORAGE_PRESIGNED_URL_MAX_EXPIRY_SECONDS:
            raise ValueError(
                "FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS must be between 1 and "
                f"{FILE_STORAGE_PRESIGNED_URL_MAX_EXPIRY_SECONDS}."
            )

        return self

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    def logging_settings(self) -> LoggingSettings:
        return LoggingSettings(
            environment=self.ENVIRONMENT,
            service_name=self.SERVICE_NAME,
            log_level=self.LOG_LEVEL,
            log_format=self.LOG_FORMAT,
            log_retention_days=self.LOG_RETENTION_DAYS,
            log_directory=Path.joinpath(BASE_DIR, "..", "bin", "logs"),
        )


settings = Settings()

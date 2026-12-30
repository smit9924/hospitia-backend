# Request header carrying the caller's active organization GUID.
# Validated by `ActiveOrganizationDep` (booking.api.dependencies).
ACTIVE_ORGANIZATION_HEADER = "X-Active-Organization-Guid"

# File storage (booking.storage)
# Longest lifetime a presigned / shareable file link may have, in seconds.
# Links can't be revoked before they expire, so keep them short-lived.
FILE_STORAGE_PRESIGNED_URL_MAX_EXPIRY_SECONDS = 3600
# Default chunk size used when streaming a stored file (64 KiB).
FILE_STORAGE_STREAM_CHUNK_SIZE = 64 * 1024
# Maximum UTF-8 length of a relative file key. S3 allows 1024 bytes for the
# full key, which also contains the environment base path.
FILE_STORAGE_KEY_MAX_BYTES = 900
# Maximum number of entries returned by one `list_files` page (S3's limit).
FILE_STORAGE_LIST_MAX_PAGE_SIZE = 1000
# Suffix of the local backend's metadata sidecar files and prefix of its
# temporary upload files. Keys using them are rejected by every backend so
# the same keys work everywhere.
FILE_STORAGE_METADATA_SUFFIX = ".meta.json"
FILE_STORAGE_TEMP_FILE_PREFIX = ".upload-"

# Media library (booking.api.services.media_service)
# Largest file a single media upload may have (5 MiB).
MEDIA_MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
# Folder, relative to the storage base path, that holds guest photos and ID
# images. Never served directly: the dev file server refuses it and files
# only reach clients through the authorized media content endpoint.
MEDIA_GUEST_STORAGE_PREFIX = "guest-media"

# Domain names (booking.api.services.domain_name_service)
# Length limits of a subdomain label, e.g. `sunrise-pune` in
# `sunrise-pune.hospitia.in`.
DOMAIN_NAME_MIN_LENGTH = 3
DOMAIN_NAME_MAX_LENGTH = 30
# A label starts with a letter, uses lowercase letters, digits and single
# hyphens, and ends with a letter or digit.
DOMAIN_NAME_PATTERN = r"^[a-z](?:[a-z0-9]|-(?=[a-z0-9]))*$"
# Names reserved by the platform. The migration that creates `domain_names`
# seeds them; admins can add or remove reservations later.
DOMAIN_NAME_PLATFORM_RESERVED = (
    "www", "api", "app", "admin", "auth", "booking", "dashboard", "payment",
    "notification", "files", "grafana", "mail", "smtp", "static", "cdn",
    "assets", "help", "support", "status", "docs", "blog", "main-client",
    "hospitia", "localhost",
)  # fmt: skip

# Organization websites (booking.api.services.website_service)
# Folder, relative to the storage base path, holding every website's files:
# `websites/<domain name guid>/<version guid>.json` and
# `websites/<domain name guid>/assets/<asset guid>.<ext>`.
WEBSITE_STORAGE_PREFIX = "websites"
WEBSITE_ASSETS_FOLDER = "assets"
# Version of the JSON layout stored for each website version.
WEBSITE_CONTENT_SCHEMA_VERSION = 1
# Largest size of a saved draft (GrapesJS project data, HTML and CSS
# together, as stored JSON): 2 MiB.
WEBSITE_CONTENT_MAX_BYTES = 2 * 1024 * 1024
# Largest image a website asset upload may have (5 MiB).
WEBSITE_ASSET_MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
# Public website assets never change under the same GUID, so browsers may
# cache them for a year.
WEBSITE_ASSET_CACHE_CONTROL = "public, max-age=31536000, immutable"

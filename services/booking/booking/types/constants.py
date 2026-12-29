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

# Booking Service

## Active organization

Owners and managers work within one **active organization** per login session.
The client stores the selection and sends it on every booking request in the
`X-Active-Organization-Guid` header (`booking.types.constants.ACTIVE_ORGANIZATION_HEADER`).
The backend never trusts that value without validating it.

### Endpoints

| Method | Path | Access | Purpose |
|---|---|---|---|
| `GET` | `/organization/memberships` | Owner, Manager | Every active organization the caller is actively mapped to, sorted by name. Not paginated; no header required. |
| `GET` | `/organization/active` | Owner, Manager | Validates the header and returns the organization summary. |

### Scoping an endpoint to the active organization

Depend on `ActiveOrganizationDep` (`booking.api.dependencies`). It authenticates
the caller like `RoleValidationDep` and returns the resolved `ActiveOrganization`
(internal `id` plus `guid`):

```python
@router.get("/example")
async def example_route(
    session: SessionDep,
    active_organization: Annotated[ActiveOrganization, Depends(ActiveOrganizationDep([UserType.OWNER, UserType.MANAGER]))],
) -> ...:
    ...
```

| Status | Error code | When |
|---|---|---|
| 400 | `ACTIVE_ORGANIZATION_REQUIRED` (2012) | Header missing or not a UUID. |
| 403 | `ACTIVE_ORGANIZATION_INVALID` (2013) | Organization not found, inactive, or the caller has no active mapping to it. One code for all three so the response never reveals whether an organization exists. |

### Managers created with an organization

The auth service's user-created event carries `organization_guid` and
`created_by_guid` when a manager is provisioned. `user_created_handler` upserts
the replica, then maps the manager to that organization if it exists, is
active, and the creator is an admin or an active owner of it. Otherwise the
mapping is skipped with a warning and an admin can map the manager later
through `POST /organization/manager`.

## Bookings

Admins, owners and managers book one room of an organization for a stay
(`check_in_date` up to, not including, `check_out_date`) with exactly one
primary guest and secondary guests up to the room type's capacity. Owners and
managers work in their active organization; admins pass `organizationGuid`.

| Method | Path | Access | Purpose |
|---|---|---|---|
| `POST` | `/booking/create` | Admin, Owner, Manager | Create a booking with its guests (`recordAsCompletedStay` saves an ended stay as checked out). |
| `PUT` | `/booking/update` | Admin, Owner, Manager | Update a booking and its complete guest list; what may change depends on the status. |
| `GET` | `/booking` | Admin, Owner, Manager | Paginated listing: search (reference, primary guest name/contact number, room number), status and stay-date filters. ID numbers are masked. |
| `GET` | `/booking/detail` | Admin, Owner, Manager | One booking with its guests (full ID numbers) and status history. |
| `GET` | `/booking/available-rooms` | Admin, Owner, Manager | Available rooms free for a stay, with capacity and nightly cost. |
| `POST` | `/booking/check-in` | Admin, Owner, Manager | Check in with the guests' photos and ID images (`media`), see [Guest photos and ID images](#guest-photos-and-id-images). |
| `POST` | `/booking/check-out`, `/booking/cancel` | Admin, Owner, Manager | Lifecycle: confirmed → checked in → checked out, or confirmed → cancelled. |
| `POST` | `/booking/guest-media/replace` | Admin, Owner, Manager | Replace or add a guest's photo, ID front or ID back while the booking is checked in. |
| `GET` | `/booking/today-summary` | Owner, Manager | Arrivals, departures and in-house counts for the dashboard. |
| `GET` | `/room/floor-overview?onDate=` | Owner, Manager | Each room also carries the booking occupying it that day. |

- The pure rules (dates, price, capacity, transitions, masking, occupancy) live in
  `booking.api.services.booking_rules_service`; `booking_service` applies them.
- A room never holds two confirmed or checked-in bookings for overlapping stays:
  the overlap check and the save run under the room's row lock
  (`booking_repository.room_booking_lock`).
- Confirmation, update and cancellation emails go to the primary guest through
  the notification service. They are published directly with `get_mq_client()`
  after the change is committed; a failed publish is logged and never fails
  the booking.
- Every guest has an address, stored in `addresses` with `address_type` `guest`
  (organization addresses have `organization`). A secondary guest can be linked
  to the primary guest's address (`addressSameAsPrimary`); linked guests share the
  primary guest's address row. Rows no guest uses any more are deleted on save.
- A guest's contact number is a row in `contact_numbers` (country + digits without
  the dial code), required for the primary guest. See [Countries and contact numbers](#countries-and-contact-numbers).
- A room with confirmed or checked-in bookings can't be deleted.

## Countries and contact numbers

`countries` holds each country's ISO code, dial code and contact number length
(minimum and maximum digits, without the dial code). A migration seeds it; admins
maintain it.

| Method | Path | Access | Purpose |
|---|---|---|---|
| `GET` | `/country` | Admin | Paginated listing: search (name, ISO code, dial code) and sorting. |
| `GET` | `/country/options` | Admin, Owner, Manager | Every active country, ordered by name, for country code drop-downs. |
| `GET` | `/country/detail` | Admin | One country, with `isInUse`. |
| `POST` | `/country/create` | Admin | Create a country. |
| `PUT` | `/country/update` | Admin | Update a country. |
| `DELETE` | `/country/delete` | Admin | Soft-delete a country. |

- Dial codes are not unique (the US and Canada share `1`); ISO codes are, among active countries.
- While a contact number uses a country, it can't be deleted (`COUNTRY_IN_USE`) and its
  ISO and dial codes can't change (`COUNTRY_CODES_LOCKED`).
- The length is checked every time a booking is saved (`CONTACT_NUMBER_INVALID_LENGTH`),
  also for numbers that were saved before. After an admin changes the length, a
  booking with a number that no longer fits can only be saved once it is corrected.
- Saving a booking holds a shared lock on the countries it uses; updating or deleting
  a country takes an exclusive one, so neither can miss the other's change.

## File storage

`booking.storage` stores files in a private AWS S3 bucket or, for development,
on the local disk, behind one interface. There is no file endpoint or file table
yet; features that store files call it from their **services** (never from
routes or repositories).

```python
from booking.storage.general import get_file_storage

storage = get_file_storage()
storage.upload("guests/42/id-proof.pdf", upload_file.file, "application/pdf")
```

- **Backend:** `FILE_STORAGE_TYPE` picks `local` (`LocalFileStorage`) or `s3`
  (`S3FileStorage`); both extend the abstract `FileStorage` (`booking/storage/base.py`),
  like the MQ client abstraction. Production refuses `local`.
- **Keys** are relative (`guests/42/id-proof.pdf`). Every key is stored under the
  base path of `ENVIRONMENT` (`BookingStorageBasePath`: `local/booking`,
  `prod/booking`), so production and local data never mix. Keys that are empty,
  absolute, contain `..`, `.`, empty segments, backslashes or control characters,
  end in `.meta.json`, have a segment starting with `.upload-`, or are longer than
  900 bytes raise `InvalidFileKeyException`.
- **Methods:** `upload`, `copy`, `move`, `get_bytes`, `stream`, `get_info`, `exists`,
  `list_files` (paged, opaque `next_cursor`), `delete` (missing files are not an
  error), `delete_many`, `delete_prefix` (an empty prefix is refused), `get_path`,
  `get_presigned_url` and `health_check` (run at startup; the service doesn't start
  if the storage is unusable).
- **Synchronous:** the methods block on I/O like the other services. From an
  `async def` route, call them through sync service code or `run_in_threadpool`.

### Giving clients a file

| File | How | Why |
|---|---|---|
| Sensitive (ID proofs, ...) | An authorized route returns `StreamingResponse(storage.stream(key), media_type=...)`. | Authorization runs on every request and the bucket is never exposed. `stream()` raises `StoredFileNotFoundException` before the first byte, so the route can still answer 404. |
| Non-sensitive (hotel photos, ...) | `storage.get_presigned_url(key, download_name=...)` | A link valid for `FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS` (default 300, at most 3600). It can't be revoked and works for anyone holding it until then. |

Locally, links point at `http://files.localhost`, where nginx serves
`/srv/hospitia-files` read-only (`.devcontainer/nginx/conf.d/files.localhost.conf`).
They have the same shape as S3 links, but they are **not signed and don't expire**.

### Configuration

| Variable | Required when |
|---|---|
| `FILE_STORAGE_TYPE` (`local` / `s3`) | always |
| `FILE_STORAGE_PRESIGNED_URL_EXPIRY_SECONDS` | always |
| `FILE_STORAGE_LOCAL_ROOT_DIR`, `FILE_STORAGE_LOCAL_BASE_URL` | `local` |
| `FILE_STORAGE_S3_BUCKET`, `FILE_STORAGE_S3_REGION`, `FILE_STORAGE_S3_ACCESS_KEY_ID`, `FILE_STORAGE_S3_SECRET_ACCESS_KEY` | `s3` |

A missing variable stops the service at startup with the variable names. For
production, create a private bucket (Block Public Access on) and an IAM user
limited to `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject` and `s3:ListBucket`
on it (optionally only under `prod/booking/*`).

### Errors

| Exception | Code | HTTP |
|---|---|---|
| `StoredFileNotFoundException` | `STORED_FILE_NOT_FOUND` (2059) | 404 |
| `FileAlreadyExistsException` | `STORED_FILE_ALREADY_EXISTS` (2060) | 409 |
| `InvalidFileKeyException` | `STORED_FILE_KEY_INVALID` (2061) | 400 |
| `StorageOperationException` | `FILE_STORAGE_OPERATION_FAILED` (2062) | 500 |
| `StorageUnavailableException` | `FILE_STORAGE_UNAVAILABLE` (2063) | 503 |

Messages never contain bucket names, paths or the base path; details are logged.
Credentials and presigned URLs are never logged.

## Media library

The media module stores files such as guest photos and ID images. It is
independent of bookings: features upload files here, then link them to
their own records.

| Method | Path | Access | Purpose |
|---|---|---|---|
| `POST` | `/media/upload` | Admin, Owner, Manager | Multipart `file`, `category` (`guest_photo`, `id_proof`), `source` (`camera`, `upload`); admins also send `organizationGuid`. Stores the file as `pending` media. |
| `GET` | `/media/content?guid=&download=` | Admin, Owner, Manager | Streams an `active` or `replaced` file of the caller's organization (admins: any). `download=true` sends it as an attachment with its original name. Never cached. |

- **Table `media_library`:** GUID (also the object name in storage), organization,
  storage key (`guest-media/<organization guid>/<media guid>.<ext>`, never sent to
  clients), original file name, extension, content type, size, SHA-256, category,
  source, status (`pending` → `active` → `replaced`/`deleted`), soft-delete and audit fields.
- **File types are detected from the content** (JPEG, PNG, WebP, PDF signatures),
  never from the name or the declared type. Guest photos: JPEG, PNG or WebP.
  ID proofs: those or PDF. At most 5 MB (`MEDIA_MAX_FILE_SIZE_BYTES`).
- **Never exposed by URL:** no presigned links are made for media, and in
  development `files.localhost` refuses the `guest-media/` folder. Pending and
  deleted files can't be read.
- The pure rules live in `media_rules`; `media_service` stores and reads files.

### Guest photos and ID images

`guest_media_mappings` links a guest to its photo, ID front and ID back
(`media_type`); one current file per guest and type, replaced files keep their
mapping with `is_current` false. The booking is reached through the guest.

1. The client uploads each file through `/media/upload` (it stays `pending`).
2. `POST /booking/check-in` sends `media: [{guestGuid, mediaType, mediaGuid}]`.
   Every guest needs a photo; every guest with ID proof details needs an ID front
   (back optional). The files are linked and the booking is checked in together,
   all or nothing.
3. While the booking is checked in, `/booking/guest-media/replace` swaps a file;
   the old one is marked `replaced` and kept.
4. Booking details list each guest's current `media` (no URLs); clients read a
   file through `/media/content`.
5. Removing a guest from a booking deletes its mappings and soft-deletes its files.

| Exception | Code | HTTP |
|---|---|---|
| `MediaFileTooLargeException` | `MEDIA_FILE_TOO_LARGE` (2064) | 413 |
| `MediaFileTypeNotAllowedException` | `MEDIA_FILE_TYPE_NOT_ALLOWED` (2065) | 415 |
| `MediaFileEmptyException` | `MEDIA_FILE_EMPTY` (2066) | 400 |
| `MediaNotFoundException` | `MEDIA_NOT_FOUND` (2067) | 404 |
| `BookingCheckInMediaMissingException` | `BOOKING_CHECK_IN_MEDIA_MISSING` (2068) | 400 |
| `GuestMediaNotUsableException` | `GUEST_MEDIA_NOT_USABLE` (2069) | 409 |
| `BookingGuestNotInBookingException` | `BOOKING_GUEST_NOT_IN_BOOKING` (2070) | 400 |
| `GuestMediaChangeNotAllowedException` | `GUEST_MEDIA_CHANGE_NOT_ALLOWED` (2071) | 409 |
| `MediaOrganizationRequiredException` | `MEDIA_ORGANIZATION_REQUIRED` (2072) | 400 |

## Domain names and organization websites

Every organization has a permanent subdomain, its web address
(`<subdomain>.hospitia.in`, locally `<subdomain>.main-client.localhost`), and
can publish a website built in the frontend's website builder (GrapesJS).

### Domain names

- **Table `domain_names`:** GUID, `name` (the lowercase label only, unique) and
  `is_reserved`. **Table `organization_domain_name_mappings`:** one name per
  organization and one organization per name (both unique).
- **Rules** (`domain_name_rules`): 3–30 characters of `a-z`, `0-9` and `-`,
  starting with a letter, ending with a letter or digit, no `--`. Input is
  trimmed and lowercased.
- **Chosen at creation, never changed:** `subdomain` is required by
  `/organization/create-by-owner` and `/organization/create-by-admin` on
  create and ignored on update. The name and its mapping are created in the
  organization's transaction; a name taken by a concurrent request returns
  `DOMAIN_NAME_TAKEN`, never a server error. Reserved names can't be used by
  anyone, admins included. `OrganizationResponse` has `subdomain` and `websiteUrl`.
- **Reserved names:** the migration reserves platform names (`www`, `api`,
  `auth`, `booking`, `admin`, …; see `DOMAIN_NAME_PLATFORM_RESERVED`). Admins
  add and remove reservations.

| Method | Path | Access | Purpose |
|---|---|---|---|
| `GET` | `/domain-name/check-availability?name=` | Admin, Owner | 204 when the name can be used; otherwise invalid, taken or reserved |
| `GET` | `/domain-name/list` | Admin | Paged names (`searchTerm` matches the name or the organization's name; `isReserved` filters) with the assigned organization |
| `POST` | `/domain-name/reserved` | Admin | Reserve `{ name }` |
| `DELETE` | `/domain-name/reserved?guid=` | Admin | Remove a reservation (refused for names that aren't reserved) |

### Websites

- **Table `websites`:** one per organization, with `has_unpublished_changes`.
  **Table `website_versions`:** one `draft` (overwritten on save, with a
  `revision` counter), at most one `published` version, and `archived`
  earlier ones, numbered 1, 2, 3, … in publish order. Partial unique indexes
  enforce one draft and one published version per website.
  **Table `website_assets`:** images uploaded for the website (public).
- **Storage:** content lives in the file storage, never in the database.
  - `websites/<domain name guid>/<version guid>.json`: `{schemaVersion,
    projectData, html, css}` (GrapesJS project data to reopen the editor, and
    the exported HTML/CSS to show the page).
  - `websites/<domain name guid>/assets/<asset guid>.<ext>`: images.
- **Live blocks:** pages store placeholders such as
  `<section data-hospitia-block="room-types" data-show-price="true">` with no
  data copied in; the frontend fills them with current data when the page is
  shown, so price or room changes appear without publishing again.
- **Lifecycle:** create (from a starter template) → save draft (refused when
  `baseRevision` is outdated) → publish (copies the draft into a new numbered
  version; the previous one is archived) → restore (copies a published or
  archived version into the draft; nothing is published).
- **Safety:** saved HTML/CSS may not contain scripts, iframes, objects,
  embeds, `base`/`meta`/`link` tags, inline event handlers or `javascript:`
  URLs, and is at most 2 MB (`WEBSITE_CONTENT_MAX_BYTES`). Frontends must still
  show pages only in a sandboxed iframe without scripts.
- **Scope:** owners and managers manage the website of their active
  organization; admins send `organizationGuid` (any active organization).

| Method | Path | Access | Purpose |
|---|---|---|---|
| `GET` | `/website/list-for-admin` | Admin | Active organizations with subdomain and website status (`none`, `draft_only`, `published`, `published_with_changes`) |
| `GET` | `/website` | Admin, Owner, Manager | Overview: address, draft, live version, published history |
| `POST` | `/website` | Admin, Owner, Manager | Create the website with its first draft `{projectData, html, css}` |
| `GET` / `PUT` | `/website/draft` | Admin, Owner, Manager | Read / save the draft (`PUT` body adds `baseRevision`) |
| `POST` | `/website/publish` | Admin, Owner, Manager | Publish the draft |
| `GET` | `/website/version?guid=` | Admin, Owner, Manager | Any version's content, for preview |
| `POST` | `/website/version/restore` | Admin, Owner, Manager | Copy version `{guid}` into the draft |
| `POST` | `/website/asset/upload` | Admin, Owner, Manager | Multipart `file` (JPEG, PNG or WebP, ≤ 5 MB, detected from content); returns its public `url` |
| `GET` | `/website/live-data` | Admin, Owner, Manager | Current data for the live blocks (for the builder and previews) |
| `GET` | `/public/website?subdomain=` | **Public** | Published HTML/CSS plus live data: organization name, description, address, active room types (price, currency, capacity, amenities, active room count) |
| `GET` | `/public/website/asset?subdomain=&guid=` | **Public** | Streams a website image; cached for a year |

Settings: `ORGANIZATION_SITE_URL_TEMPLATE` (e.g. `https://{subdomain}.hospitia.in`),
`PUBLIC_API_BASE_URL` (used in image links) and `ALLOWED_ORIGIN_REGEX`
(CORS for site origins, e.g. `^https://[a-z0-9-]+\.hospitia\.in$`).

| Exception | Code | HTTP |
|---|---|---|
| `DomainNameInvalidException` | `DOMAIN_NAME_INVALID` (2073) | 400 |
| `DomainNameTakenException` | `DOMAIN_NAME_TAKEN` (2074) | 409 |
| `DomainNameReservedException` | `DOMAIN_NAME_RESERVED` (2075) | 409 |
| `DomainNameRequiredException` | `DOMAIN_NAME_REQUIRED` (2076) | 400 |
| `DomainNameNotFoundException` | `DOMAIN_NAME_NOT_FOUND` (2077) | 404 |
| `DomainNameNotReservedException` | `DOMAIN_NAME_NOT_RESERVED` (2078) | 409 |
| `DomainNameAssignedException` | `DOMAIN_NAME_ASSIGNED` (2079) | 409 |
| `OrganizationSubdomainMissingException` | `ORGANIZATION_SUBDOMAIN_MISSING` (2080) | 409 |
| `WebsiteNotFoundException` | `WEBSITE_NOT_FOUND` (2081) | 404 |
| `WebsiteAlreadyExistsException` | `WEBSITE_ALREADY_EXISTS` (2082) | 409 |
| `WebsiteDraftConflictException` | `WEBSITE_DRAFT_CONFLICT` (2083) | 409 |
| `WebsiteNothingToPublishException` | `WEBSITE_NOTHING_TO_PUBLISH` (2084) | 409 |
| `WebsiteVersionNotFoundException` | `WEBSITE_VERSION_NOT_FOUND` (2085) | 404 |
| `WebsiteContentTooLargeException` | `WEBSITE_CONTENT_TOO_LARGE` (2086) | 413 |
| `WebsiteContentNotAllowedException` | `WEBSITE_CONTENT_NOT_ALLOWED` (2087) | 400 |
| `WebsiteAssetTypeNotAllowedException` | `WEBSITE_ASSET_TYPE_NOT_ALLOWED` (2088) | 400 |
| `WebsiteAssetTooLargeException` | `WEBSITE_ASSET_TOO_LARGE` (2089) | 413 |
| `WebsiteAssetEmptyException` | `WEBSITE_ASSET_EMPTY` (2090) | 400 |
| `PublicSiteNotFoundException` | `PUBLIC_SITE_NOT_FOUND` (2091) | 404 |
| `PublicSiteNotPublishedException` | `PUBLIC_SITE_NOT_PUBLISHED` (2092) | 404 |
| `PublicSiteAssetNotFoundException` | `PUBLIC_SITE_ASSET_NOT_FOUND` (2093) | 404 |
| `WebsiteOrganizationRequiredException` | `WEBSITE_ORGANIZATION_REQUIRED` (2094) | 400 |

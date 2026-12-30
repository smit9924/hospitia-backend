"""
Pure domain-name rules: normalizing and validating a subdomain label, and
building an organization's website address.

Nothing here touches the database, so every rule can be tested on its own;
`domain_name_service` applies them.
"""

import re

from booking.core.config import settings
from booking.exceptions.definitions.domain_name_exceptions import (
    DomainNameInvalidException,
)
from booking.types.constants import (
    DOMAIN_NAME_MAX_LENGTH,
    DOMAIN_NAME_MIN_LENGTH,
    DOMAIN_NAME_PATTERN,
)

_DOMAIN_NAME_RE = re.compile(DOMAIN_NAME_PATTERN)


def normalize_domain_name(name: str) -> str:
    """Trim and lowercase a subdomain typed by a user."""
    return name.strip().lower()


def ensure_valid_domain_name(name: str) -> str:
    """Normalize a subdomain and check it follows the naming rules.

    A valid name has 3–30 characters of `a-z`, `0-9` and `-`, starts with a
    letter, ends with a letter or digit, and has no `--`.

    Returns
    -------
    str
        The normalized name.

    Raises
    ------
    DomainNameInvalidException
        If the name breaks a rule.
    """
    normalized = normalize_domain_name(name)
    if not DOMAIN_NAME_MIN_LENGTH <= len(normalized) <= DOMAIN_NAME_MAX_LENGTH:
        raise DomainNameInvalidException()
    if _DOMAIN_NAME_RE.fullmatch(normalized) is None:
        raise DomainNameInvalidException()
    return normalized


def build_site_url(subdomain: str) -> str:
    """Full address of an organization's website, from `ORGANIZATION_SITE_URL_TEMPLATE`."""
    return settings.ORGANIZATION_SITE_URL_TEMPLATE.format(subdomain=subdomain)

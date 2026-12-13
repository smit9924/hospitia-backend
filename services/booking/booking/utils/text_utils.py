"""Text normalizers for request validation (used with Pydantic `BeforeValidator`)."""

import re

# Whitespace, "-", "(" and ")", which people type between the digits of a number.
_PHONE_SEPARATORS = re.compile(r"[\s()-]")


def strip_text(value: object) -> object:
    """Trim surrounding whitespace from text; other values pass through unchanged.

    Parameters
    ----------
    value : object
        Raw input value.

    Returns
    -------
    object
        The trimmed text, or the value unchanged when it is not a string.
    """
    return value.strip() if isinstance(value, str) else value


def strip_and_uppercase_text(value: object) -> object:
    """Trim surrounding whitespace from text and uppercase it; other values pass through unchanged.

    Parameters
    ----------
    value : object
        Raw input value.

    Returns
    -------
    object
        The trimmed, uppercased text, or the value unchanged when it is not
        a string.
    """
    return value.strip().upper() if isinstance(value, str) else value


def blank_text_to_none(value: object) -> object:
    """Treat empty or whitespace-only text as "not provided".

    Parameters
    ----------
    value : object
        Raw input value.

    Returns
    -------
    object
        ``None`` for blank text, otherwise the value unchanged.
    """
    if isinstance(value, str) and not value.strip():
        return None
    return value


def strip_phone_separators(value: object) -> object:
    """Remove whitespace, hyphens and parentheses from a phone number; other values pass through unchanged.

    Parameters
    ----------
    value : object
        Raw input value.

    Returns
    -------
    object
        The text without separators (e.g. "(98450)-12345" becomes
        "9845012345"), or the value unchanged when it is not a string.
    """
    return _PHONE_SEPARATORS.sub("", value) if isinstance(value, str) else value

"""Date helpers shared across the service."""

from datetime import UTC, date, datetime


def utc_today() -> date:
    """Return today's date in UTC, the server's reference date.

    Returns
    -------
    date
        Today's date in UTC.
    """
    return datetime.now(UTC).date()

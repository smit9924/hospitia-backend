"""
Shared pytest setup for the booking service.

`booking.core.config` builds `settings` from the service `.env` at import
time and fails if a required variable is missing. When no `.env` exists
(for example on a fresh clone or in CI), the development values of
`.sample.env` are used instead, so the tests never need real secrets.
"""

import os
from pathlib import Path

from dotenv import dotenv_values

SERVICE_DIR = Path(__file__).resolve().parent.parent

if not (SERVICE_DIR / ".env").exists():
    for name, value in dotenv_values(SERVICE_DIR / ".sample.env").items():
        if value:
            os.environ.setdefault(name, value)

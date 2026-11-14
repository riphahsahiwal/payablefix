"""Top-level test config: point the app at the test database.

Set before any ``ap_invoice`` import (settings load at import time).
Unit tests never touch the DB; integration tests use ``ap_invoice_test``.
"""

import os

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql://postgres:postgres@127.0.0.1:5432/ap_invoice_test",
)

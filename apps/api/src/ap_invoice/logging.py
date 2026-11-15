"""Structured application logging (Phase 3, item 3).

One JSON object per line on stdout. Every line carries ``request_id``
(from a contextvar set by ``RequestIdMiddleware``), so any error
envelope's ``request_id`` traces to the log lines for that request.

What is NEVER logged: credentials (passwords, tokens, secrets),
invoice money values, vendor names, invoice numbers, document text,
query strings, request/response bodies, and ``Authorization`` headers.
Call sites log IDs and counts only — the structured ``extra`` fields
are restricted to a whitelist below. A redacting formatter is a
second line of defence: it scrubs ``key=value`` pairs whose key looks
like a secret, in case a future call site slips one in.
"""

import json
import logging
import re
import sys
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

request_id_var: ContextVar[str | None] = ContextVar(
    "ap_invoice_request_id", default=None
)


def set_request_id(value: str) -> Any:
    """Set the request ID for the current context; returns a reset token."""
    return request_id_var.set(value)


def reset_request_id(token: Any) -> None:
    """Restore the previous request ID (end of request)."""
    request_id_var.reset(token)


def get_request_id() -> str | None:
    """Current request ID, or None outside a request."""
    return request_id_var.get()


# Structured extra fields a call site may attach to a log record.
# Anything else in ``extra`` is dropped by the formatter, so a new
# field cannot smuggle invoice data into the logs by accident.
EXTRA_FIELDS = frozenset(
    {
        "event",
        "method",
        "path",
        "status",
        "duration_ms",
        "code",
        "invoice_id",
        "exception_id",
        "user_id",
        "file_bytes",
        "decision",
    }
)

_SECRET_KEY = (
    r"password|passwd|pwd|token|secret|api[-_]?key|authorization|"
    r"bearer|jwt|credential|access[-_]?key|refresh[-_]?token"
)
# `"key": "value"` / `key=value` / `key: value` where the key looks secret.
_SECRET_PAIR_RE = re.compile(
    rf'(?i)(["\']?({_SECRET_KEY})["\']?\s*[:=]\s*["\']?)[^"\'\s,}}]+'
)
_BEARER_RE = re.compile(r"(?i)(Bearer\s+)\S+")


def redact(text: str) -> str:
    """Scrub secret-looking values from a log message (defence in depth).

    Call sites must not log secrets at all; this only catches slips.
    The Bearer pattern runs first: otherwise the pair pattern would
    redact the word ``Bearer`` and leave the token itself behind.
    """
    text = _BEARER_RE.sub(r"\1[REDACTED]", text)
    return _SECRET_PAIR_RE.sub(r"\1[REDACTED]", text)


class JsonFormatter(logging.Formatter):
    """Single-line JSON: timestamp, level, logger, message, request_id."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": redact(record.getMessage()),
            "request_id": get_request_id() or "req_unknown",
        }
        for key in EXTRA_FIELDS:
            if key in record.__dict__:
                payload[key] = record.__dict__[key]
        if record.exc_info:
            payload["exc"] = redact(self.formatException(record.exc_info))
        return json.dumps(payload, default=str)


_configured = False


def configure_logging(level: str = "INFO") -> None:
    """Configure the root logger once: JSON lines on stdout.

    Uvicorn's access log is quieted to WARNING — the request middleware
    now logs every request itself in JSON, so the access log would only
    duplicate it (and it logs full paths with query strings).
    """
    global _configured
    if _configured:
        # Handler already installed: only the level may change.
        logging.getLogger().setLevel(
            getattr(logging, level.upper(), logging.INFO)
        )
        return
    level_no = getattr(logging, level.upper(), logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level_no)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    """Module logger (same ``logging.getLogger(__name__)`` convention)."""
    return logging.getLogger(name)

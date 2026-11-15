"""Unit tests for structured JSON logging (Phase 3, item 3)."""

import io
import json
import logging

from ap_invoice.logging import (
    JsonFormatter,
    configure_logging,
    get_request_id,
    redact,
    reset_request_id,
    set_request_id,
)


def _format_record(msg: str, **kwargs) -> dict:
    record = logging.LogRecord(
        name="ap_invoice.test",
        level=logging.INFO,
        pathname="test.py",
        lineno=1,
        msg=msg,
        args=(),
        exc_info=None,
    )
    for key, value in kwargs.items():
        setattr(record, key, value)
    return json.loads(JsonFormatter().format(record))


def test_formatter_emits_single_line_json_with_request_id():
    token = set_request_id("req_abc123")
    try:
        line = _format_record("invoice uploaded")
    finally:
        reset_request_id(token)
    assert line["request_id"] == "req_abc123"
    assert line["level"] == "INFO"
    assert line["logger"] == "ap_invoice.test"
    assert line["msg"] == "invoice uploaded"
    assert "ts" in line


def test_formatter_without_request_context_uses_unknown():
    assert get_request_id() is None
    line = _format_record("outside a request")
    assert line["request_id"] == "req_unknown"


def test_formatter_keeps_whitelisted_extra_fields_only():
    line = _format_record(
        "invoice uploaded",
        event="invoice_uploaded",
        invoice_id="inv-1",
        file_bytes=1234,
        vendor_name="Acme Supplies Ltd",
        total="1000.00",
    )
    assert line["event"] == "invoice_uploaded"
    assert line["invoice_id"] == "inv-1"
    assert line["file_bytes"] == 1234
    # Not whitelisted: a call site cannot smuggle invoice data in.
    assert "vendor_name" not in line
    assert "total" not in line


def test_redact_scrubs_passwords_tokens_and_bearers():
    assert redact("login password=hunter2 failed") == "login password=[REDACTED] failed"
    assert redact('{"access_token": "eyJabc.def"}') == '{"access_token": "[REDACTED]"}'
    assert redact("api_key=sk-live-1234") == "api_key=[REDACTED]"
    assert redact("Authorization: Bearer eyJabc.def.ghi") == (
        "Authorization: [REDACTED] [REDACTED]"
    )
    assert redact("Authorization: Bearer abc") == "Authorization: [REDACTED] [REDACTED]"
    # Innocent text is untouched.
    assert redact("invoice uploaded id=inv-1") == "invoice uploaded id=inv-1"


def test_configure_logging_sets_level_and_is_idempotent():
    # main.py already configured logging once at import (INFO); a later
    # call must still honour the level but never add a second handler.
    configure_logging("DEBUG")
    assert logging.getLogger().level == logging.DEBUG
    first_handlers = list(logging.getLogger().handlers)
    configure_logging("INFO")
    assert logging.getLogger().level == logging.INFO
    assert list(logging.getLogger().handlers) == first_handlers


def test_json_lines_are_parseable_end_to_end():
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger("ap_invoice.test_e2e")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    try:
        token = set_request_id("req_xyz")
        try:
            logger.info("hello", extra={"event": "test_event", "invoice_id": "i-1"})
        finally:
            reset_request_id(token)
    finally:
        logger.removeHandler(handler)
    line = json.loads(stream.getvalue().strip())
    assert line["msg"] == "hello"
    assert line["request_id"] == "req_xyz"
    assert line["event"] == "test_event"

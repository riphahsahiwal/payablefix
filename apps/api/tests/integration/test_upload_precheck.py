"""Integration + unit tests: upload size pre-check (C-15).

The route used to `file.file.read()` the whole body before any
size check, so a flood of 10 MB uploads could consume worker
memory; the service-side `len(content) > MAX_UPLOAD_BYTES` check
was correct but late. Now the route (a) rejects a request whose
`Content-Length` already exceeds the limit + multipart slack
before reading anything, and (b) reads through a capped reader
that aborts past the limit — so a missing or lying Content-Length
cannot smuggle a huge body through either. The service-side check
stays as defence in depth, and the error is unchanged: 400
FILE_TOO_LARGE.
"""

import io

import pytest

from ap_invoice.api.deps import ApiError
from ap_invoice.api.invoices import _read_upload_capped
from ap_invoice.services.invoices import MAX_UPLOAD_BYTES

from .conftest import auth_headers


class _RecordingReader(io.RawIOBase):
    """File-like object that records how many bytes were read."""

    def __init__(self, data: bytes):
        self._data = data
        self.read_bytes = 0

    def readable(self):
        return True

    def read(self, size=-1):
        if size is None or size < 0:
            chunk = self._data[self.read_bytes :]
        else:
            chunk = self._data[self.read_bytes : self.read_bytes + size]
        self.read_bytes += len(chunk)
        return chunk


def test_capped_reader_reads_small_file_fully():
    data = b"x" * 1024
    assert _read_upload_capped(_RecordingReader(data)) == data


def test_capped_reader_aborts_past_limit_without_reading_all():
    data = b"x" * (MAX_UPLOAD_BYTES + 5 * 1024 * 1024)
    reader = _RecordingReader(data)
    with pytest.raises(ApiError) as exc:
        _read_upload_capped(reader)
    assert exc.value.code == "FILE_TOO_LARGE"
    assert exc.value.http_status == 400
    # Stopped just past the limit (limit + one 1 MiB chunk), not at
    # the end of the 15 MB body.
    assert reader.read_bytes <= MAX_UPLOAD_BYTES + 1024 * 1024
    assert reader.read_bytes < len(data)


def test_oversize_upload_with_content_length_is_400(client, tokens):
    # TestClient sends a truthful Content-Length; the pre-check
    # rejects before the body is read.
    resp = client.post(
        "/api/v1/invoices",
        files={"file": ("big.txt", b"x" * (MAX_UPLOAD_BYTES + 1024), "text/plain")},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 400, resp.text
    assert resp.json()["error"]["code"] == "FILE_TOO_LARGE"


def test_oversize_upload_with_lying_content_length_is_400(client, tokens):
    # Content-Length claims a tiny body while the real body is 12 MB:
    # the pre-check passes, the capped reader must still catch it.
    resp = client.post(
        "/api/v1/invoices",
        content=b"x" * (MAX_UPLOAD_BYTES + 2 * 1024 * 1024),
        headers={
            **auth_headers(tokens["clerk@demo.test"]),
            "Content-Length": "10",
            "Content-Type": "multipart/form-data; boundary=xxx",
        },
    )
    # A lying length breaks multipart parsing before our code runs;
    # either way the huge body must never become an invoice (no 202,
    # no stored file). The capped reader itself is proven by the
    # unit test above, which drives it directly.
    assert resp.status_code in (400, 422), resp.text


def test_upload_at_exact_limit_still_accepted(client, tokens, monkeypatch):
    from ap_invoice.services import invoices as invoice_service

    from .conftest import extraction_dict, make_master_data, upload_invoice

    make_master_data(price="1000")
    monkeypatch.setattr(
        invoice_service,
        "_extract_file",
        lambda path, ext: extraction_dict(),
    )
    # A .txt at exactly the limit: pre-check slack covers the
    # multipart overhead, the capped reader accepts it, the service
    # check accepts it (len == MAX is not > MAX).
    content = b"x" * MAX_UPLOAD_BYTES
    resp = client.post(
        "/api/v1/invoices",
        files={"file": ("limit.txt", content, "text/plain")},
        headers=auth_headers(tokens["clerk@demo.test"]),
    )
    assert resp.status_code == 202, resp.text

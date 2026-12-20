"""Optional read-only sample for a missing scheduled probe. No login attempts."""

import json
import re
import socket
import ssl
import time
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

from monitor_windows import INTERVAL, _NoRedirect

LOGIN = "https://payablefix.netlify.app/login"
HEALTH = "https://payablefix.onrender.com/health"
MIN_SCHEMA = "20261125120002_set_approval_limit_revoke_anon.sql"


def _health(payload):
    try:
        obj = json.loads(payload)
    except (ValueError, RecursionError, OverflowError):
        return "invalid_json"
    if not isinstance(obj, dict) or obj.get("service") != "ap-invoice-api":
        return "service"
    if obj.get("db") != "up":
        return "database"
    if obj.get("status") != "ok":
        return "degraded"
    if obj.get("llm_provider") != "none" or obj.get("erp_adapter") != "mock":
        return "integration"
    version = obj.get("schema_version")
    if (
        not isinstance(version, str)
        or not re.fullmatch(r"[0-9]{14}_[a-z0-9_]+\.sql", version)
        or version < MIN_SCHEMA
    ):
        return "schema"
    return "ok"


def _http(status):
    if status == 429:
        return "rate_limited"
    if 300 <= status < 400:
        return "redirect"
    if 500 <= status < 600:
        return "server_error"
    return "http_error"


def _transport(exc):
    if isinstance(exc, URLError):
        exc = exc.reason
    if isinstance(exc, TimeoutError):
        return "timeout"
    if isinstance(exc, ssl.SSLError):
        return "tls"
    if isinstance(exc, socket.gaierror):
        return "dns"
    if isinstance(exc, HTTPException):
        return "protocol"
    return "connection"


def _save_wait(root, observed, headers):
    """Keep a normalized deadline, never response headers, identifiers or bodies."""
    value = headers.get("Retry-After", "").strip()
    until = None
    try:
        if re.fullmatch(r"[0-9]+", value):
            until = observed + timedelta(seconds=int(value))
        elif value:
            date = parsedate_to_datetime(value)
            if date.tzinfo is not None:
                until = date.astimezone(UTC)
    except (ValueError, OverflowError, TypeError):
        pass
    record = {
        "observed_utc": observed.isoformat(),
        "until_utc": until.isoformat() if until and until > observed else None,
        "origin_header": bool(headers.get("X-Render-Origin-Server")),
    }
    temp = root / "health-wait.tmp"
    temp.write_text(json.dumps(record), encoding="utf8")
    temp.replace(root / "health-wait.json")


def health_wait(root, now):
    """Never turn a damaged wait record into permission to send another GET."""
    path = root / "health-wait.json"
    try:
        if path.stat().st_size > 1024:
            raise ValueError("Invalid health wait")
        record = json.loads(path.read_text(encoding="utf8"))
    except FileNotFoundError:
        return None
    if (
        not isinstance(record, dict)
        or set(record) != {"observed_utc", "until_utc", "origin_header"}
        or type(record["origin_header"]) is not bool
    ):
        raise ValueError("Invalid health wait")
    observed = datetime.fromisoformat(record["observed_utc"])
    # Status timestamps mark poll start. The response arrives during the
    # four-minute Windows task, potentially after that same poll's timestamp.
    if observed.tzinfo is None or observed > now + timedelta(minutes=4):
        raise ValueError("Invalid observation time")
    if record["until_utc"] is None:
        return None
    until = datetime.fromisoformat(record["until_utc"])
    if until.tzinfo is None or until <= observed:
        raise ValueError("Invalid health wait deadline")
    return until if now < until else None


def _read(request, url, limit, timeout):
    req = Request(
        url, headers={"User-Agent": "PayableFix-monitor", "Cache-Control": "no-cache"}
    )
    status = None
    try:
        with request(req, timeout=timeout) as response:
            status = response.status
            if status != 200:
                return _http(status), status, getattr(response, "headers", None)
            payload = response.read(limit + 1)
            length = getattr(response, "headers", {}).get("Content-Length")
            if len(payload) > limit or (
                length is not None and len(payload) != int(length)
            ):
                return "size", status, None
            if url == LOGIN:
                return (
                    ("ok" if b"Every mismatch, explained" in payload else "login_copy"),
                    status,
                    None,
                )
            return _health(payload), status, None
    except HTTPError as exc:
        # urllib raises even for ordinary 4xx/5xx responses. Never read an error body.
        exc.close()
        return _http(exc.code), exc.code, exc.headers
    except (OSError, HTTPException) as exc:
        return _transport(exc), status, None
    except (ValueError, OverflowError):
        return "protocol", status, None


def _timed(request, url, limit, timeout):
    started = time.monotonic_ns()
    reason, status, headers = _read(request, url, limit, timeout)
    elapsed = (time.monotonic_ns() - started) // 1_000_000
    return reason, status, elapsed, headers


def site_checks_enabled(root):
    """Only a single, explicit boolean can enable optional public requests."""
    try:
        with (root / "fallback.json").open("rb") as file:
            raw = file.read(1025)
        if len(raw) > 1024:
            return False
        # Preserve duplicate keys. A later true must never override a preceding false.
        config = json.loads(raw.decode("utf8"), object_pairs_hook=tuple)
        if not isinstance(config, tuple) or len(config) != 1:
            return False
        name, value = config[0]
        return name == "public_gets" and value is True
    except (OSError, ValueError, RecursionError):
        return False


def _slot(root, start):
    return root / "observations" / start.astimezone(UTC).strftime("%Y%m%dT%H%MZ.json")


def _valid_measurement(record, endpoint):
    elapsed = record[endpoint + "_ms"]
    status = record[endpoint + "_http"]
    label = record[endpoint]
    if (
        type(elapsed) is not int
        or elapsed < 0
        or (
            status is not None and (type(status) is not int or not 100 <= status <= 599)
        )
    ):
        return False
    if status is not None and status != 200:
        return label == _http(status)
    if label == "window_closed":
        return status is None and endpoint == "health" and elapsed == 0
    if label in ("timeout", "tls", "dns", "protocol", "connection"):
        return True
    expected = (
        ("login_copy",)
        if endpoint == "login"
        else (
            "invalid_json",
            "service",
            "database",
            "degraded",
            "integration",
            "schema",
        )
    )
    return status == 200 and label in ("ok", "size", *expected)


def recorded(root, start, now):
    """Read both the original coarse receipt and current measurements without probing."""
    pending = {"start": start.isoformat(), "result": "unverified"}
    try:
        path = _slot(root, start)
        if path.stat().st_size > 4096:
            return pending
        record = json.loads(path.read_text(encoding="utf8"))
        base = {"start", "checked_utc", "login", "health", "result"}
        if not isinstance(record, dict) or not base.issubset(record):
            return pending
        if (
            record["start"] != start.isoformat()
            or not start + INTERVAL / 2
            <= datetime.fromisoformat(record["checked_utc"])
            < start + INTERVAL
            or datetime.fromisoformat(record["checked_utc"]) > now
        ):
            return pending
        if set(record) == base:
            if not all(
                record[key] in ("ok", "http_error", "invalid", "unavailable")
                for key in ("login", "health")
            ):
                return pending
        elif set(record) != base | {
            "login_ms",
            "login_http",
            "health_ms",
            "health_http",
        } or not all(_valid_measurement(record, key) for key in ("login", "health")):
            return pending
        healthy = record["login"] == record["health"] == "ok"
        return (
            record
            if record["result"] == ("success" if healthy else "failed")
            else pending
        )
    except FileNotFoundError:
        return None
    except (ValueError, OSError, TypeError, RecursionError, OverflowError):
        return pending


def supplemental(root, report, now):
    """Count local samples once per closed slot, separate from scheduled coverage."""
    counts = {
        "attempted": 0,
        "failed": 0,
        "unverified": 0,
        "additional_success": 0,
        "unobserved": 0,
    }
    for slot in report:
        sample = recorded(root, datetime.fromisoformat(slot["start"]), now)
        if sample is None or sample["result"] == "unverified":
            counts["unverified"] += int(sample is not None)
            counts["unobserved"] += int(slot["status"] == "missed")
            continue
        counts["attempted"] += 1
        if sample["result"] == "success":
            counts["additional_success"] += int(slot["status"] == "missed")
        else:
            counts[sample["result"]] += 1
    return counts


def observe(root: Path, start: datetime, now: datetime, request=None):
    """Reserve before sending either GET. A crash or a corrupt record cannot grant a retry."""
    # The GitHub read can take long enough to cross the six-hour boundary.
    live = request is None
    if live:
        now = datetime.now(UTC)
    if not site_checks_enabled(root) or not INTERVAL / 2 <= now - start < INTERVAL:
        return None
    start = start.astimezone(UTC)
    if start.hour % 6 or start.minute != 17 or start.second or start.microsecond:
        raise ValueError("Invalid UTC slot")
    path = _slot(root, start)
    if health_wait(root, now):
        return recorded(root, start, now)
    path.parent.mkdir(mode=0o700, exist_ok=True)
    pending = {"start": start.isoformat(), "result": "unverified"}
    try:
        with path.open("x", encoding="utf8") as slot:
            json.dump(pending, slot)
    except FileExistsError:
        return recorded(root, start, now) or pending
    request = request or build_opener(ProxyHandler({}), _NoRedirect()).open
    login, login_http, login_ms, _ = _timed(request, LOGIN, 2_000_000, 25)
    if login_ms >= (start + INTERVAL - now).total_seconds() * 1000 or (
        live and datetime.now(UTC) >= start + INTERVAL
    ):
        health, health_http, health_ms = "window_closed", None, 0
    else:
        health, health_http, health_ms, headers = _timed(request, HEALTH, 65536, 90)
        if health_http in (429, 503):
            observed = datetime.now(UTC) if live else now
            _save_wait(root, observed.astimezone(UTC), headers or {})
    record = {
        **pending,
        "checked_utc": now.astimezone(UTC).isoformat(),
        "login": login,
        "login_http": login_http,
        "login_ms": login_ms,
        "health": health,
        "health_http": health_http,
        "health_ms": health_ms,
        "result": "success" if login == health == "ok" else "failed",
    }
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(record, indent=2), encoding="utf8")
    temp.replace(path)
    return record

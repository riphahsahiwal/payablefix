"""Optional read-only sample for a missing scheduled probe. No login attempts."""

import json
import re
from datetime import UTC, datetime
from http.client import HTTPException
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

from monitor_windows import INTERVAL, _NoRedirect

LOGIN = "https://payablefix.netlify.app/login"
HEALTH = "https://payablefix.onrender.com/health"
MIN_SCHEMA = "20261125120002_set_approval_limit_revoke_anon.sql"


def _valid_health(payload):
    obj = json.loads(payload)
    if not isinstance(obj, dict):
        return False
    version = obj.get("schema_version")
    return (
        obj.get("status") == "ok"
        and obj.get("db") == "up"
        and obj.get("service") == "ap-invoice-api"
        and obj.get("llm_provider") == "none"
        and obj.get("erp_adapter") == "mock"
        and isinstance(version, str)
        and re.fullmatch(r"[0-9]{14}_[a-z0-9_]+\.sql", version) is not None
        and version >= MIN_SCHEMA
    )


def _get(request, url, limit, timeout):
    req = Request(
        url, headers={"User-Agent": "PayableFix-monitor", "Cache-Control": "no-cache"}
    )
    try:
        with request(req, timeout=timeout) as response:
            if response.status != 200:
                return "http_error"
            payload = response.read(limit + 1)
            length = getattr(response, "headers", {}).get("Content-Length")
            if len(payload) > limit or (
                length is not None and len(payload) != int(length)
            ):
                return "invalid"
        valid = (
            b"Every mismatch, explained" in payload
            if url == LOGIN
            else _valid_health(payload)
        )
        return "ok" if valid else "invalid"
    except (OSError, HTTPException, ValueError, RecursionError, OverflowError):
        return "unavailable"


def _enabled(root):
    try:
        config = json.loads((root / "fallback.json").read_text(encoding="utf8"))
        return isinstance(config, dict) and config.get("public_gets") is True
    except (OSError, ValueError, RecursionError):
        return False


def observe(root: Path, start: datetime, now: datetime, request=None):
    """Reserve before any I/O to the hosts. Even a crash cannot grant a retry."""
    if not _enabled(root) or not INTERVAL / 2 <= now - start < INTERVAL:
        return None
    start = start.astimezone(UTC)
    if start.hour % 6 or start.minute != 17 or start.second or start.microsecond:
        raise ValueError("Invalid UTC slot")
    folder = root / "observations"
    folder.mkdir(mode=0o700, exist_ok=True)
    path = folder / start.strftime("%Y%m%dT%H%MZ.json")
    pending = {"start": start.isoformat(), "result": "unverified"}
    try:
        with path.open("x", encoding="utf8") as slot:
            json.dump(pending, slot)
    except FileExistsError:
        try:
            record = json.loads(path.read_text(encoding="utf8"))
            if (
                isinstance(record, dict)
                and set(record) == {"start", "checked_utc", "login", "health", "result"}
                and record["start"] == start.isoformat()
                and start + INTERVAL / 2
                <= datetime.fromisoformat(record["checked_utc"])
                <= now
                and all(
                    record[k] in ("ok", "http_error", "invalid", "unavailable")
                    for k in ("login", "health")
                )
                and record["result"]
                == (
                    "success"
                    if record["login"] == record["health"] == "ok"
                    else "failed"
                )
            ):
                return record
        except (ValueError, OSError, TypeError, RecursionError):
            pass
        return pending
    request = request or build_opener(ProxyHandler({}), _NoRedirect()).open
    login = _get(request, LOGIN, 2_000_000, 25)
    health = _get(request, HEALTH, 65536, 60)
    record = {
        **pending,
        "checked_utc": now.astimezone(UTC).isoformat(),
        "login": login,
        "health": health,
        "result": "success" if login == health == "ok" else "failed",
    }
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(record, indent=2), encoding="utf8")
    temp.replace(path)
    return record

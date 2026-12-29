"""Local-only silent display for the installed PayableFix monitor."""

import json
import sys
from datetime import UTC, datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import monitor_watch as watch
from monitor_fallback import health_wait, site_checks_enabled
from monitor_windows import INTERVAL, window_start

PKT = timezone(timedelta(hours=5))
LIMIT = 336
HISTORY_ERRORS = {
    "limited": "GitHub limited or denied the request.",
    "upstream": "GitHub returned an HTTP error.",
    "timeout": "GitHub did not respond in time.",
    "connection": "The connection to GitHub failed.",
    "invalid": "The run history was incomplete or invalid.",
}
KINDS = {
    "success": (
        "Passed",
        "The last closed window passed. Review weekly coverage for earlier gaps.",
    ),
    "recovered": (
        "Monitoring resumed",
        "A scheduled check passed and the previous incident cleared. Earlier gaps stay in the weekly count.",
    ),
    "unverified": (
        "Unverified",
        "Windows could not verify GitHub history. The service state is unknown. Check the next poll.",
    ),
    "fallback_failed": (
        "Local check failed",
        "Windows could not verify one or both endpoints. Check the individual results below and wait for the next scheduled run.",
    ),
    "missed": (
        "Missed check",
        "No scheduled run appeared in the last closed window. A missed check leaves service availability unknown.",
    ),
    "failed": (
        "Scheduled check failed",
        "Inspect the latest failed step in the public monitoring workflow.",
    ),
    "retried": (
        "Rerun recorded",
        "Review the first attempt before relying on the rerun.",
    ),
    "late": (
        "Late check",
        "The run finished after its window closed. Its result cannot fill the gap.",
    ),
    "incomplete": (
        "Check incomplete",
        "A scheduled check had not finished when its window closed.",
    ),
    "stalled": (
        "Check stalled",
        "A scheduled job has been incomplete for at least one hour.",
    ),
    "catchup": (
        "Earlier gap found",
        "Windows found a missed check between polls. Review closed windows.",
    ),
    "pending": ("Pending", "This window is still open."),
}
REASONS = {
    "ok": "Passed",
    "unverified": "Unverified",
    "unavailable": "Unavailable",
    "http_error": "HTTP error",
    "invalid": "Invalid response",
    "window_closed": "Window closed",
    "timeout": "Timeout",
    "dns": "DNS error",
    "tls": "TLS error",
    "server_error": "Server error",
    "rate_limited": "Rate limited",
    "redirect": "Redirect",
    "connection": "Connection error",
    "protocol": "Protocol error",
    "login_copy": "Unexpected login page",
    "size": "Response too large",
    "invalid_json": "Invalid JSON",
    "service": "Unknown service",
    "database": "Database check failed",
    "degraded": "Degraded",
    "integration": "Configuration mismatch",
    "schema": "Schema marker mismatch",
}


def stamp(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("Timestamp requires an offset")
    return dt.astimezone(UTC).isoformat()


def local(value):
    if not value:
        return "—"
    return (
        datetime.fromisoformat(value)
        .astimezone(PKT)
        .strftime("%d %b %Y · %I:%M %p")
        .replace("· 0", "· ")
    )


def label(value):
    return KINDS.get(value, KINDS["unverified"])[0]


def summary(data):
    def result(key):
        key = data.get(key)
        return key if key in KINDS else "unverified"

    sample = data.get("fallback") or {}
    count = data.get("successful")
    row = {
        "at": stamp(data["checked_utc"]),
        "kind": result("kind"),
        "current": result("current"),
        "latest": result("latest"),
        "count": count if type(count) is int and 0 <= count <= 28 else None,
        "sample_at": stamp(sample["checked_utc"])
        if sample.get("checked_utc")
        else None,
    }
    for key in ("login", "health"):
        row[key] = REASONS.get(sample.get(key), "Unverified") if sample else "—"
        http = sample.get(key + "_http")
        ms = sample.get(key + "_ms")
        if type(http) is int and 100 <= http <= 599:
            row[key] += f" · HTTP {http}"
        if type(ms) is int and 0 <= ms < 1000000:
            row[key] += f" · {ms / 1000:.1f}s"
    return row


def previous(root, example):
    path = root / "history.json"
    if not path.exists():
        return []
    try:
        if path.stat().st_size > 500000:
            raise ValueError
        rows = json.loads(path.read_text(encoding="utf8"))
        if not isinstance(rows, list):
            raise TypeError
        for row in rows:
            if not isinstance(row, dict) or set(row) != set(example):
                raise ValueError
            stamp(row["at"])
            if row["sample_at"]:
                stamp(row["sample_at"])
            if any(row[k] not in KINDS for k in ("kind", "current", "latest")):
                raise ValueError
            if any(
                not isinstance(row[k], str) or len(row[k]) > 90
                for k in ("health", "login")
            ):
                raise ValueError
            if row["count"] is not None and (
                type(row["count"]) is not int or not 0 <= row["count"] <= 28
            ):
                raise ValueError
        return rows
    except (ValueError, KeyError, TypeError, RecursionError, OverflowError):
        path.rename(
            root
            / (
                "history-damaged-"
                + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")
                + ".json"
            )
        )
        return []


def score(row):
    return f"{row['count']} / 28" if row["count"] is not None else "Unknown"


def _later_confirmation(root, data):
    """Display a separate, validated one-off check. Never use it for scoring."""
    path = root / "health-confirmation.json"
    try:
        if path.stat().st_size > 512:
            return None
        receipt = json.loads(path.read_text(encoding="utf8"))
        if (
            not isinstance(receipt, dict)
            or set(receipt) != {"checked_utc", "status", "validation"}
            or receipt["status"] != 200
            or receipt["validation"] != "ok"
        ):
            return None
        sample = data["fallback"]
        end = datetime.fromisoformat(sample["checked_utc"]) + timedelta(
            milliseconds=sample.get("login_ms", 0) + sample.get("health_ms", 0)
        )
        checked = datetime.fromisoformat(receipt["checked_utc"])
        if end < checked <= datetime.fromisoformat(data["checked_utc"]):
            return local(checked.isoformat())
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        pass
    return None


def sleep_bounds(raw):
    """Use only a pair of ordered timestamps. Ignore wake source details."""
    from xml.etree import ElementTree

    try:
        if not raw or len(raw) > 65536:
            return None
        doc = ElementTree.fromstring(raw)
        times = []
        for key in ("SleepTime", "WakeTime"):
            (entry,) = doc.findall(f".//{{*}}EventData/{{*}}Data[@Name='{key}']")
            times.append(datetime.fromisoformat(stamp(entry.text)))
        if times[0] < times[1]:
            return tuple(times)
    except (TypeError, ValueError, OverflowError, ElementTree.ParseError):
        pass
    return None


def last_sleep():
    """Read the latest system resume record without changing the task or replaying polls."""
    if sys.platform != "win32":
        return None
    import ctypes
    import subprocess

    try:
        path = ctypes.create_unicode_buffer(32768)
        size = ctypes.windll.kernel32.GetSystemDirectoryW(path, len(path))
        if not 0 < size < len(path):
            return None
        result = subprocess.run(
            [
                str(Path(path.value) / "wevtutil.exe"),
                "qe",
                "System",
                "/q:*[System[Provider[@Name='Microsoft-Windows-Power-Troubleshooter'] and EventID=1]]",
                "/rd:true",
                "/c:1",
                "/f:xml",
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=4,
            check=True,
        )
        return sleep_bounds(result.stdout)
    except (OSError, subprocess.SubprocessError, AttributeError):
        return None


def _local_gap(older, newer, data):
    """Relate elapsed poll time to verified six-hour closures without replay."""
    start = datetime.fromisoformat(older)
    end = datetime.fromisoformat(newer)
    minutes = (end - start) // timedelta(minutes=1)
    # Leave five minutes for polling jitter. Only Windows can confirm missed triggers.
    estimate = (minutes - 5) // 30
    unit = "poll" if estimate == 1 else "polls"
    sleep = last_sleep()
    note = ""
    if sleep and start <= sleep[0] < sleep[1] <= end:
        pause, resume = sleep
        note = (
            f"<p>Windows recorded sleep from {local(pause.isoformat())} to "
            f"{local(resume.isoformat())} PKT. Polling resumed "
            f"{(end - resume) // timedelta(minutes=1)} minutes after wake. "
            "No missed poll was replayed.</p>"
        )
    coverage = "Full GitHub coverage for this gap is unknown."
    if data.get("successful") is not None and data.get("last_closed_utc"):
        step = timedelta(hours=6)
        last = datetime.fromisoformat(stamp(data["last_closed_utc"]))
        if last - 27 * step <= start < end < last + 2 * step:
            issues = {datetime.fromisoformat(stamp(i["start"])) for i in data["issues"]}
            slots = {last - i * step for i in range(28)}
            closed = {s for s in slots if start < s + step <= end}
            if not closed:
                coverage = "No GitHub windows closed during this gap."
            elif len(closed) == 1:
                coverage = "The GitHub window that closed during this gap " + (
                    "passed." if closed.isdisjoint(issues) else "did not pass."
                )
            else:
                coverage = f"{len(closed - issues)} of {len(closed)} GitHub windows passed during this gap."
    return (
        '<section class="card"><div class="note"><h2>Latest local gap</h2>'
        f"<p>{local(older)} to {local(newer)} PKT</p>"
        f"<p>{minutes} minutes between checks, about {estimate} local {unit} missed. "
        f"{coverage} Local gaps do not change the weekly score.</p>{note}</div></section>"
    )


def _delayed(row):
    """A late start is provisional until the window closes."""
    if row["current"] != "pending" or row["count"] is None:
        return False
    when = datetime.fromisoformat(row["at"])
    return when - window_start(when) >= INTERVAL / 2


def render(root, rows, data):
    current = rows[0]
    kind = current["kind"]
    tone = (
        "ok"
        if kind in ("success", "recovered")
        else "bad"
        if kind in ("failed", "fallback_failed")
        else "check"
    )
    if current["count"] != 28 and tone == "ok":
        tone = "check"
    sample = next((r for r in rows if r["sample_at"]), None)
    sampletext = "No local sample recorded"
    if sample:
        sampletext = f"{local(sample['sample_at'])} PKT &nbsp; · &nbsp; Login {escape(sample['login'])} &nbsp; · &nbsp; API {escape(sample['health'])}"
    why = KINDS[kind][1]
    reason = data.get("history_error")
    if kind == "unverified" and isinstance(reason, str) and reason in HISTORY_ERRORS:
        why = (
            "History check failed. "
            + HISTORY_ERRORS[reason]
            + " Site health is unknown."
        )
    title = label(kind)
    if (
        current["current"] == "success"
        and current["latest"] in ("failed", "retried", "missed", "late", "incomplete")
        and kind == current["latest"]
    ):
        title = "Current probe passed"
        why = (
            "GitHub reports success in the open window. The previous closed window "
            "still has a gap. Check the individual steps before counting a recovery."
        )
        tone = "check"
    delayed = _delayed(current)
    if delayed and kind in ("success", "recovered"):
        title = "Scheduled run delayed"
        tone = "check"
        why = (
            "No scheduled run has appeared after three hours. "
            "This window is still open. Check again after the next poll."
        )
    if (
        kind == "fallback_failed"
        and (data.get("fallback") or {}).get("health") == "rate_limited"
    ):
        confirmation = _later_confirmation(root, data)
        if confirmation:
            why = (
                f"HTTP 429 limited the Windows check. One-time API check passed at {confirmation} PKT. "
                "The API and database responded then. Scheduled recovery is still unconfirmed."
            )
        else:
            why = "HTTP 429 limited the API check. API health is unknown. Wait for a newer scheduled probe. Windows will not repeat this request."
    try:
        until = health_wait(root, datetime.fromisoformat(current["at"]))
        if until:
            why += f" Retry-After pauses local site checks until {local(until.isoformat())} PKT."
    except (OSError, ValueError, TypeError, RecursionError, OverflowError):
        why += " The local rate-limit record needs review. Site checks are on hold."
    records = []
    local_gap = ""
    for index, row in enumerate(rows):
        elapsed = ""
        if index + 1 < len(rows):
            interval = datetime.fromisoformat(row["at"]) - datetime.fromisoformat(
                rows[index + 1]["at"]
            )
            if interval >= timedelta(minutes=45):
                if not local_gap:
                    local_gap = _local_gap(rows[index + 1]["at"], row["at"], data)
                elapsed = (
                    f" · {interval // timedelta(minutes=1)} min between local polls"
                )
        records.append(
            "<tr>"
            + "".join(
                "<td>" + escape(v) + "</td>"
                for v in (
                    local(row["at"]),
                    label(row["kind"]) + elapsed,
                    "Delayed" if _delayed(row) else label(row["current"]),
                    label(row["latest"]),
                    score(row),
                    row["health"] if row["sample_at"] else "—",
                )
            )
            + "</tr>"
        )
    missing = []
    for issue in reversed(data.get("issues", [])):
        missing.append(
            "<li>"
            + local(stamp(issue["start"]))
            + " · "
            + label(issue["status"])
            + "</li>"
        )
    gaptext = (
        "Closed window details unavailable."
        if current["count"] is None
        else "No gaps recorded."
        if not missing
        else "<ul>" + "".join(missing) + "</ul>"
    )
    page = (ROOT / "silent-template.html").read_text(encoding="utf8")
    boundary = datetime.fromisoformat(current["at"])
    slot = window_start(boundary) + INTERVAL
    outlook = (
        "Closed windows passed"
        if current["count"] == 28
        else "Weekly coverage is unknown."
        if current["count"] is None
        else "Review the gaps below."
    )
    if missing and current["count"] is not None and data.get("last_closed_utc"):
        newest = max(datetime.fromisoformat(stamp(i["start"])) for i in data["issues"])
        earliest = newest + timedelta(hours=6 * 29)
        remaining = 1 + (earliest - slot) // timedelta(hours=6)
        if 1 <= remaining <= 28:
            plural = "" if remaining == 1 else "s"
            outlook = f"28/28 requires {remaining} more successful window{plural}. Earliest possible finish {local(earliest.isoformat())} PKT."
    if (
        current["current"] in ("failed", "retried", "late")
        and current["count"] is not None
    ):
        earliest = slot + 28 * INTERVAL
        outlook = (
            f"A clean week can start with the next window. Earliest possible finish "
            f"{local(earliest.isoformat())} PKT."
        )
    mode = (
        "Optional site checks are on. Windows can sample the site once when a run is missing after three hours."
        if site_checks_enabled(root)
        else "GitHub only. Windows site checks are off. Any local result below is from an earlier check."
    )
    fields = {
        "AT": current["at"],
        "WHEN": local(current["at"]),
        "TONE": tone,
        "TITLE": title,
        "WHY": why,
        "OUTLOOK": outlook,
        "COVERAGE": score(current),
        "OPEN": "Delayed" if delayed else label(current["current"]),
        "CLOSED": label(current["latest"]),
        "NEXT": local(slot.isoformat()),
        "SAMPLE": sampletext,
        "MODE": mode,
        "GAPS": gaptext,
        "LOCAL_GAP": local_gap,
        "RECORDS": "".join(records),
        "COUNT": str(len(records)),
    }
    for k, v in fields.items():
        page = page.replace("{{" + k + "}}", v)
    tmp = root / "status.html.tmp"
    tmp.write_text(page, encoding="utf8")
    tmp.replace(root / "status.html")


def publish(root):
    data = watch.load_state(root)
    row = summary(data)
    old = previous(root, row)
    rows = [row] + [r for r in old if r["at"] != row["at"]][: LIMIT - 1]
    watch.save(root, "history.json", rows)
    render(root, rows, data)


def poll(root, now, **offline):
    code = watch.check(root, now, silent=True, **offline)
    publish(root)
    return code


if __name__ == "__main__":
    if sys.argv[1:] == ["--render-only"]:
        publish(ROOT)
    elif not sys.argv[1:]:
        sys.exit(poll(ROOT, datetime.now(UTC)))
    else:
        sys.exit(2)

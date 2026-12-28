"""Per-user Windows watcher. Alerts stay on this desktop."""

import argparse
import json
import sys
from datetime import UTC, datetime, timedelta
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError

# Installed next to a pinned copy of the scorer, launched with Python -I -S.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from monitor_fallback import observe as observe_site
from monitor_fallback import recorded, supplemental
from monitor_windows import (
    GUARDED,
    INTERVAL,
    _utc,
    fetch_schedule,
    latest_week,
    scheduled_probes,
    windows,
)


def save(root, name, value):
    new = root / (name + ".tmp")
    new.write_text(json.dumps(value, indent=2), encoding="utf8")
    new.replace(root / name)


def load_state(root):
    try:
        state = json.loads((root / "status.json").read_text(encoding="utf8"))
        return state if isinstance(state, dict) else {}
    except (OSError, ValueError):
        return {}


def popup(kind, text):
    """One visible, time-limited window. Closing it never implies acknowledgement."""
    import tkinter as tk
    from tkinter import ttk

    result = "timed_out"
    window = tk.Tk()
    window.title("PayableFix | " + ("TEST ALERT" if kind == "test" else "Monitoring"))
    window.attributes("-topmost", True)
    window.resizable(False, False)
    frame = ttk.Frame(window, padding=24)
    frame.pack()
    heading = {
        "test": "TEST ALERT",
        "recovered": "Monitoring resumed",
        "unverified": "Unable to verify monitoring",
    }.get(kind, "Monitoring needs attention")
    ttk.Label(frame, text=heading, font=("Segoe UI", 14, "bold")).pack(anchor="w")
    ttk.Label(
        frame, text=text, font=("Segoe UI", 10), wraplength=395, justify="left"
    ).pack(anchor="w", pady=14)

    def finish(action):
        nonlocal result
        result = action
        window.destroy()

    ttk.Button(frame, text="Acknowledge", command=lambda: finish("acknowledged")).pack(
        anchor="e"
    )
    window.protocol("WM_DELETE_WINDOW", lambda: finish("dismissed"))
    window.update_idletasks()
    x = max(0, (window.winfo_screenwidth() - window.winfo_reqwidth()) // 2)
    y = max(0, (window.winfo_screenheight() - window.winfo_reqheight()) // 2)
    window.geometry(f"+{x}+{y}")
    window.lift()
    window.after(600000 if kind == "test" else 60000, lambda: finish("timed_out"))
    window.mainloop()
    return result


def test_alert(root, notify=popup):
    receipt = {"started_utc": datetime.now(UTC).isoformat(), "delivery": "pending"}
    save(root, "test-alert.json", receipt)
    try:
        outcome = notify(
            "test",
            "Click Acknowledge to confirm you saw this PayableFix test. "
            "This is a test only. This window will close after 10 minutes.",
        )
    except Exception:  # noqa: BLE001 - an unavailable desktop cannot confirm delivery.
        outcome = "error"
    save(
        root,
        "test-alert.json",
        {
            **receipt,
            "at": datetime.now(UTC).isoformat(),
            "delivery": outcome,
            "received": outcome == "acknowledged",
        },
    )
    return outcome


def _warning(sample):
    failures = []
    for key, label in (("login", "Login page"), ("health", "API health")):
        reason = sample.get(key)
        if not reason or reason == "ok":
            continue
        status = sample.get(key + "_http")
        details = f" (HTTP {status})" if status else ""
        duration = sample.get(key + "_ms")
        if duration is not None:
            details += f" after {duration / 1000:.1f}s"
        failures.append(f"{label} check reported {reason.replace('_', ' ')}{details}.")
    return (
        " ".join(failures or ["The independent site check could not be verified."])
        + " Check the delayed GitHub probe."
    )


def _active_sample(sample, runs, current, start):
    if (
        not sample
        or sample["result"] == "success"
        or current["status"] in ("failed", "retried")
    ):
        return False
    # An older green run discovered late is not evidence of recovery.
    if "checked_utc" not in sample:
        return True
    checked = datetime.fromisoformat(sample["checked_utc"]) + timedelta(
        milliseconds=sample.get("login_ms", 0) + sample.get("health_ms", 0)
    )
    return not any(
        row["event"] == "schedule"
        and row["conclusion"] == "success"
        and row.get("run_attempt", 1) == 1
        and checked <= datetime.fromisoformat(row["created_at"]) < start + INTERVAL
        for row in runs
    )


def _history_error(exc):
    """Keep only an allowlisted category. HTTP exceptions can contain URLs."""
    if isinstance(exc, HTTPError):
        if exc.code in (403, 429):
            return "limited"
        return "upstream"
    if isinstance(exc, URLError):
        exc = exc.reason
    if isinstance(exc, TimeoutError):
        return "timeout"
    if isinstance(exc, (OSError, HTTPException, str)):
        return "connection"
    return "invalid"


def check(
    root, now, fetch=fetch_schedule, notify=popup, observe=observe_site, *, silent=False
):
    prior = load_state(root)
    checked = now.isoformat()
    state = {
        "checked_utc": checked,
        "successful": None,
        "expected": 28,
        "latest": "unverified",
        "issues": [],
        "delivery": "none",
    }
    reading_history = True
    try:
        report_data = fetch(now)
        report = latest_week(report_data, now)
        probes = scheduled_probes(report_data["workflow_runs"])
        start = datetime.fromisoformat(report[-1]["start"]) + INTERVAL
        current = windows(report_data["workflow_runs"], start, 1)[0]
        state["current"] = (
            "pending" if current["status"] == "missed" else current["status"]
        )
        reading_history = False
        sample = recorded(root, start, now)
        previous_sample = prior.get("fallback")
        if (
            sample is None
            and isinstance(previous_sample, dict)
            and previous_sample.get("start") == current["start"]
        ):
            sample = {"start": current["start"], "result": "unverified"}
        # A v2 run created at or beyond the enforced handoff cannot send
        # traffic. Never infer this from its completion time or a retry.
        starts = [
            r for r in probes if start <= _utc(r["created_at"]) < start + INTERVAL
        ]
        late_failure = (
            current["status"] == "failed"
            and len(starts) == 1
            and starts[0].get("display_title") == GUARDED
            and starts[0].get("path") == ".github/workflows/monitoring.yml"
            and starts[0].get("head_branch") == "main"
            and starts[0].get("run_attempt") == 1
            and starts[0].get("conclusion") == "failure"
            and start + INTERVAL / 2 <= _utc(starts[0]["created_at"]) <= now
        )
        if (
            (current["status"] == "missed" or late_failure)
            and sample is None
            and now - start >= INTERVAL / 2
        ):
            sample = observe(root, start, now)
        # A clock boundary does not resolve an HTTP error. Read the original
        # reservation again, never replay either request. Keep it across an
        # intervening outage of the GitHub metadata service.
        if sample is None and isinstance(previous_sample, dict):
            old_start = datetime.fromisoformat(previous_sample["start"])
            if old_start < start and previous_sample.get("result") == "failed":
                earlier = recorded(root, old_start, now)
                if (
                    earlier
                    and earlier.get("result") == "failed"
                    and _active_sample(earlier, probes, current, start)
                ):
                    sample = earlier
        if sample:
            state["fallback"] = sample
        state["supplemental"] = supplemental(root, report, now)
        issues = [slot for slot in report if slot["status"] != "success"]
        latest = report[-1]
        if current["status"] in ("failed", "retried"):
            latest = current
        state.update(
            successful=sum(s["status"] == "success" for s in report),
            latest=report[-1]["status"],
            last_closed_utc=report[-1]["start"],
            issues=issues,
        )
        code = int(bool(issues) or latest is current)
        kind = latest["status"]
        incident = latest["start"] + " " + kind if kind != "success" else ""
        # A machine may sleep through a gap and wake after the next success.
        known = prior.get("last_closed_utc")
        if not incident and known:
            missed = [s for s in issues if s["start"] > known]
            if missed:
                kind = "catchup"
                incident = missed[-1]["start"] + " catchup"
            elif (
                prior.get("kind") == "catchup"
                and prior.get("delivery") not in ("acknowledged", "silent")
                and any(
                    s["start"] + " catchup" == prior.get("incident") for s in issues
                )
            ):
                kind, incident = "catchup", prior["incident"]
        text = (
            f"The latest monitoring window has status {kind}. "
            if kind != "catchup"
            else "A new gap was found between checks. "
        ) + (
            f"{state['successful']} of 28 closed windows passed. Review GitHub Actions for PayableFix. A missing check does not prove an outage."
        )
        # A queued probe or an old green slot cannot clear a failed site check.
        fallback_id = (sample or {}).get("start", current["start"]) + " fallback_failed"
        if _active_sample(sample, probes, current, start) or (
            not sample
            and prior.get("incident") == fallback_id
            and current["status"] != "success"
        ):
            code = 1
            kind, incident = "fallback_failed", fallback_id
            text = _warning(sample or {})
        elif current["status"] == "incomplete" and any(
            row["event"] == "schedule"
            and row.get("conclusion") is None
            and start
            <= datetime.fromisoformat(row["created_at"])
            <= now - timedelta(hours=1)
            for row in probes
        ):
            code = 1
            kind, incident = "stalled", current["start"] + " stalled"
            text = "A scheduled GitHub check has been incomplete for at least an hour. Review the job before relying on it."
    except (
        OSError,
        HTTPException,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        OverflowError,
    ) as exc:
        code = 2
        kind = incident = "unverified"
        if reading_history:
            state["history_error"] = _history_error(exc)
        state["last_closed_utc"] = prior.get("last_closed_utc")
        if prior.get("fallback"):
            state["fallback"] = prior["fallback"]
        if prior.get("kind") == "unverified":
            state["previous_alert"] = prior.get("previous_alert")
        elif prior.get("incident"):
            state["previous_alert"] = {
                k: prior.get(k) for k in ("incident", "delivery", "alert_utc")
            }
        text = "Unable to verify scheduled checks. Check network access and the public PayableFix Actions history."
    if not incident and prior.get("incident") and prior.get("kind") != "catchup":
        kind = "recovered"
        text = f"Monitoring resumed. {state['successful']} of 28 closed windows passed. Review the weekly record for earlier gaps."
    previous_alert = prior.get("previous_alert")
    if (
        kind != "unverified"
        and isinstance(previous_alert, dict)
        and previous_alert.get("incident") == incident
    ):
        prior = previous_alert
    same = bool(incident) and prior.get("incident") == incident
    state.update(incident=incident, kind=kind)
    if same:
        state.update(delivery=prior.get("delivery"), alert_utc=prior.get("alert_utc"))
    try:
        interval = timedelta(hours=6 if kind == "unverified" else 1)
        recent = (
            timedelta(0) <= now - datetime.fromisoformat(prior["alert_utc"]) < interval
        )
    except (KeyError, TypeError, ValueError):
        recent = False
    suppress = same and (
        state["delivery"] == "acknowledged"
        or (state["delivery"] in ("dismissed", "timed_out") and recent)
    )
    if silent and (incident or kind == "recovered"):
        # A history entry never asserts the owner has read the message. Keep
        # the original incident time across repeated unattended observations.
        state["delivery"] = "silent"
        state["alert_utc"] = state.get("alert_utc") or checked
    elif (incident or kind == "recovered") and not suppress:
        state["alert_utc"] = checked
        try:
            state["delivery"] = notify(kind, text)
        except Exception:  # noqa: BLE001 - the desktop may be unavailable. Retry on the next check.
            state["delivery"] = "error"
            code = 2
    save(root, "status.json", state)
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test-alert", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    if args.test_alert:
        return 0 if test_alert(root) == "acknowledged" else 2
    return check(root, datetime.now(UTC))


if __name__ == "__main__":
    raise SystemExit(main())

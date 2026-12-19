"""Independent, per-user Windows watcher. No site requests or outbound messages."""

import argparse
import json
import sys
from datetime import UTC, datetime, timedelta
from http.client import HTTPException
from pathlib import Path

# Installed next to a pinned copy of the scorer, launched with Python -I -S.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from monitor_windows import INTERVAL, fetch_schedule, latest_week, windows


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
    window.after(60000, lambda: finish("timed_out"))
    window.mainloop()
    return result


def test_alert(root, notify=popup):
    outcome = notify(
        "test",
        "PayableFix monitoring test. No incident has been reported by this test. This window will close after one minute.",
    )
    save(
        root,
        "test-alert.json",
        {"at": datetime.now(UTC).isoformat(), "delivery": outcome},
    )
    return outcome


def check(root, now, fetch=fetch_schedule, notify=popup):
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
    try:
        report_data = fetch(now)
        report = latest_week(report_data, now)
        start = datetime.fromisoformat(report[-1]["start"]) + INTERVAL
        current = windows(report_data["workflow_runs"], start, 1)[0]
        issues = [slot for slot in report if slot["status"] != "success"]
        latest = report[-1]
        if current["status"] in ("failed", "retried"):
            latest = current
            issues.append(current)
        state.update(
            successful=sum(s["status"] == "success" for s in report),
            latest=latest["status"],
            last_closed_utc=report[-1]["start"],
            issues=issues,
        )
        code = int(bool(issues))
        kind = latest["status"]
        incident = latest["start"] + " " + kind if kind != "success" else ""
        # A machine may sleep through a gap and wake after the next success.
        known = prior.get("last_closed_utc")
        if not incident and known:
            missed = [s for s in issues if s["start"] > known]
            if missed:
                kind = "catchup"
                incident = missed[-1]["start"] + " catchup"
        text = (
            f"The latest monitoring window has status {kind}. "
            if kind != "catchup"
            else "A new gap was found between checks. "
        ) + (
            f"{state['successful']} of 28 closed windows passed. Review GitHub Actions for PayableFix. A missing check does not prove an outage."
        )
    except (
        OSError,
        HTTPException,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        OverflowError,
    ):
        code = 2
        kind = incident = "unverified"
        state["last_closed_utc"] = prior.get("last_closed_utc")
        text = "Unable to verify scheduled checks. Check network access and the public PayableFix Actions history."
    if not incident and prior.get("incident") and prior.get("kind") != "catchup":
        kind = "recovered"
        text = f"The latest scheduled window passed. {state['successful']} of 28 closed windows passed. Earlier gaps remain in the weekly record."
    same = bool(incident) and prior.get("incident") == incident
    state.update(incident=incident, kind=kind)
    if same:
        state.update(delivery=prior.get("delivery"), alert_utc=prior.get("alert_utc"))
    try:
        recent = now - datetime.fromisoformat(prior["alert_utc"]) < timedelta(hours=6)
    except (KeyError, TypeError, ValueError):
        recent = False
    suppress = same and (
        state["delivery"] == "acknowledged"
        or (state["delivery"] in ("dismissed", "timed_out") and recent)
    )
    if (incident or kind == "recovered") and not suppress:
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
        test_alert(root)
        return 0
    return check(root, datetime.now(UTC))


if __name__ == "__main__":
    raise SystemExit(main())

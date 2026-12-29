"""Offline acceptance tests against the pinned Windows monitor."""

import json
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import monitor_silent as ui

NOW = datetime(2026, 12, 19, 10, 30, tzinfo=UTC)


def report(good=False):
    runs = []
    if good:
        runs = [
            {
                "event": "schedule",
                "id": i + 1,
                "created_at": (NOW - timedelta(hours=i * 6, minutes=2)).isoformat(),
                "conclusion": "success",
                "run_attempt": 1,
            }
            for i in range(29)
        ]
    return {"total_count": len(runs), "workflow_runs": runs}


class TestSilent(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def state(self):
        return json.loads((self.root / "status.json").read_text(encoding="utf8"))

    def history(self):
        return json.loads((self.root / "history.json").read_text(encoding="utf8"))

    def page(self):
        return (self.root / "status.html").read_text(encoding="utf8")

    def test_warning_and_recovery_are_silent(self):
        with patch.dict(sys.modules, {"tkinter": None}):
            self.assertEqual(ui.poll(self.root, NOW, fetch=lambda _: report()), 1)
            self.assertEqual(self.state()["delivery"], "silent")
            self.assertEqual(self.state()["kind"], "missed")
            self.assertIn("Missed", self.page())
            self.assertEqual(
                ui.poll(
                    self.root, NOW + timedelta(minutes=30), fetch=lambda _: report(True)
                ),
                0,
            )
            self.assertEqual(self.state()["kind"], "recovered")
            self.assertEqual(self.state()["delivery"], "silent")
            self.assertIn("28 / 28", self.page())
            self.assertEqual(len(self.history()), 2)
            self.assertIn("Missed", self.page())

    def test_unknown_and_failure(self):
        def bad(*args):
            raise ValueError("private data")

        def sample(*args):
            return {
                "result": "failed",
                "login": "ok",
                "health": "timeout",
                "checked_utc": NOW.isoformat(),
                "start": args[1].isoformat(),
            }

        self.assertEqual(
            ui.poll(self.root, NOW, fetch=lambda _: report(), observe=sample), 1
        )
        self.assertEqual(self.state()["kind"], "fallback_failed")
        self.assertIn("Timeout", self.page())
        self.assertEqual(
            ui.poll(self.root, NOW + timedelta(minutes=30), fetch=bad, observe=bad), 2
        )
        self.assertEqual(self.state()["delivery"], "silent")
        self.assertIn("Unverified", self.page())
        self.assertNotIn("private data", self.page())
        self.assertIn("Timeout", self.page())

    def test_unavailable_history_never_claims_closed_windows_passed(self):
        ui.poll(self.root, NOW, fetch=lambda _: report(True))
        self.assertIn("Closed windows passed", self.page())
        self.assertEqual(
            ui.poll(self.root, NOW + timedelta(minutes=1), fetch=lambda _: None), 2
        )
        self.assertIn("Weekly coverage is unknown", self.page())
        self.assertNotIn("Closed windows passed", self.page())
        self.assertNotIn("Scheduled run delayed", self.page())

    def test_local_mode_is_visible_and_rendering_never_checks_the_site(self):
        ui.poll(self.root, NOW, fetch=lambda _: report(True))
        saved = self.state()
        settings = self.root / "fallback.json"
        for value in (
            None,
            "broken",
            '{"public_gets":false}',
            '{"public_gets":false,"public_gets":true}',
        ):
            if value:
                settings.write_text(value, encoding="utf8")
            ui.publish(self.root)
            self.assertIn("GitHub only", self.page())
            self.assertIn("Windows site checks are off", self.page())
        settings.write_text('{"public_gets":true}', encoding="utf8")
        ui.publish(self.root)
        self.assertIn("Optional site checks are on", self.page())
        self.assertNotIn("GitHub only", self.page())
        self.assertEqual(saved, self.state())
        self.assertEqual(len(self.history()), 1)
        self.assertFalse((self.root / "observations").exists())

    def test_delayed_start_warns_at_halfway_then_clears_without_weekly_credit(self):
        data = report(True)
        last = data["workflow_runs"].pop(0)
        data["total_count"] -= 1
        midpoint = NOW.replace(hour=9, minute=17)
        ui.poll(self.root, midpoint - timedelta(seconds=1), fetch=lambda _: data)
        self.assertNotIn("Scheduled run delayed", self.page())
        self.assertIn("Pending", self.page())
        ui.poll(self.root, midpoint, fetch=lambda _: data)
        self.assertIn("Scheduled run delayed", self.page())
        self.assertIn("Delayed", self.page())
        self.assertIn("28 / 28", self.page())
        self.assertEqual(self.state()["current"], "pending")
        self.assertEqual(self.state()["successful"], 28)
        self.assertFalse((self.root / "observations").exists())
        data["workflow_runs"].insert(0, last)
        data["total_count"] += 1
        ui.poll(self.root, NOW, fetch=lambda _: data)
        self.assertNotIn("Scheduled run delayed", self.page())
        self.assertEqual(self.state()["current"], "success")
        self.assertEqual(self.state()["successful"], 28)
        self.assertIn("Delayed", self.page())

    def test_delay_keeps_wait_deadline_and_failure_visible(self):
        data = report(True)
        data["workflow_runs"].pop(0)
        data["total_count"] -= 1
        with patch.object(ui, "health_wait", return_value=NOW + timedelta(hours=2)):
            ui.poll(self.root, NOW, fetch=lambda _: data)
            self.assertIn("Retry-After pauses local site checks", self.page())
        data["workflow_runs"][0]["conclusion"] = "failure"
        ui.poll(self.root, NOW + timedelta(minutes=30), fetch=lambda _: data)
        self.assertIn("Scheduled check failed", self.page())
        self.assertNotIn("Scheduled run delayed", self.page())
        self.assertIn("Delayed", self.page())

    def test_render_only_preserves_state_and_deduplicates(self):
        state = {
            "checked_utc": NOW.isoformat(),
            "kind": "fallback_failed",
            "delivery": "acknowledged",
            "successful": 14,
            "current": "pending",
            "latest": "success",
            "unknown": "private-token",
            "fallback": {"login": "ok", "health": "<script>bad</script>"},
        }
        ui.watch.save(self.root, "status.json", state)
        for _ in range(2):
            ui.publish(self.root)
        self.assertEqual(self.state(), state)
        self.assertEqual(len(self.history()), 1)
        self.assertIn("14 / 28", self.page())
        self.assertNotIn("private-token", str(self.history()) + self.page())
        self.assertNotIn("<script>bad", str(self.history()) + self.page())
        self.assertIn("default-src 'none'", self.page())
        self.assertIn("stale", self.page())

    def test_resume_records_elapsed_gap_without_filling_missing_windows(self):
        ui.poll(self.root, NOW, fetch=lambda _: report())
        ui.poll(self.root, NOW + timedelta(minutes=119), fetch=lambda _: report())
        self.assertIn("119 min between local polls", self.page())
        self.assertIn("0 / 28", self.page())
        self.assertEqual(len(self.history()), 2)

    def test_overnight_gap_survives_catchup_and_keeps_schedules_separate(self):
        for minutes in (-520, -30, 0):
            ui.poll(
                self.root,
                NOW + timedelta(minutes=minutes),
                fetch=lambda _: report(True),
            )
        self.assertIn("490 minutes", self.page())
        self.assertIn("about 16 local polls", self.page())
        self.assertIn(
            "The GitHub window that closed during this gap passed.", self.page()
        )
        self.assertEqual(len(self.history()), 3)
        self.assertEqual(self.state()["successful"], 28)
        ui.poll(self.root, NOW + timedelta(minutes=30), fetch=lambda _: report())
        self.assertIn(
            "The GitHub window that closed during this gap did not pass.", self.page()
        )
        self.assertEqual(self.state()["successful"], 0)

    def test_gap_does_not_infer_success_from_unavailable_or_expired_history(self):
        ui.poll(self.root, NOW - timedelta(days=9), fetch=lambda _: report())
        ui.poll(self.root, NOW, fetch=lambda _: report(True))
        self.assertIn("Full GitHub coverage for this gap is unknown", self.page())
        ui.poll(self.root, NOW + timedelta(minutes=30), fetch=lambda _: None)
        self.assertIn("Full GitHub coverage for this gap is unknown", self.page())

    def test_two_closed_windows_can_disagree_during_local_sleep(self):
        now = NOW.replace(hour=13)
        ui.poll(self.root, now - timedelta(minutes=490), fetch=lambda _: report())
        ui.poll(self.root, now, fetch=lambda _: report(True))
        self.assertIn("2 of 2 GitHub windows passed", self.page())
        partial = report(True)
        partial["workflow_runs"].pop(0)
        partial["total_count"] -= 1
        ui.poll(self.root, now + timedelta(minutes=30), fetch=lambda _: partial)
        self.assertIn("1 of 2 GitHub windows passed", self.page())

    def test_normal_poll_spacing_is_not_a_local_gap(self):
        for delay in (0, 30, 63):
            ui.poll(self.root, NOW + timedelta(minutes=delay), fetch=lambda _: report())
        self.assertNotIn("min between local polls", self.page())
        self.assertNotIn("Latest local gap", self.page())

    def test_silent_incident_does_not_claim_prior_acknowledgement(self):
        ui.poll(self.root, NOW, fetch=lambda _: report())
        state = self.state()
        state["delivery"] = "acknowledged"
        ui.watch.save(self.root, "status.json", state)
        ui.poll(self.root, NOW + timedelta(minutes=10), fetch=lambda _: report())
        self.assertEqual(self.state()["delivery"], "silent")
        self.assertEqual(self.state()["incident"], state["incident"])

    def test_cap(self):
        ui.watch.save(
            self.root,
            "history.json",
            [
                ui.summary(
                    {
                        "checked_utc": (
                            NOW - timedelta(minutes=30 * (i + 1))
                        ).isoformat(),
                        "kind": "success",
                    }
                )
                for i in range(340)
            ],
        )
        ui.watch.save(
            self.root,
            "status.json",
            {"checked_utc": NOW.isoformat(), "kind": "unverified"},
        )
        ui.publish(self.root)
        self.assertEqual(len(self.history()), 336)
        self.assertEqual(self.history()[0]["at"], NOW.isoformat())

    def test_malformed_history_does_not_hide_new_sample(self):
        (self.root / "history.json").write_text("bad json", encoding="utf8")
        self.assertEqual(ui.poll(self.root, NOW, fetch=lambda _: report()), 1)
        self.assertIn("Missed", self.page())
        self.assertIn("history", self.page().lower())
        self.assertTrue(any(self.root.glob("history-damaged*")))

    def test_resume_matches_only_a_gap_spanning_the_actual_sleep(self):
        before = "2026-12-29T06:27:01+00:00"
        after = "2026-12-29T09:05:00+00:00"
        event = b'<Event xmlns="urn:example"><EventData><Data Name="SleepTime">2026-12-29T06:34:03.9449079Z</Data><Data Name="WakeTime">2026-12-29T09:02:03.8716494Z</Data><Data Name="WakeSourceText">private</Data></EventData></Event>'
        sleep = ui.sleep_bounds(event)
        with patch.object(ui, "last_sleep", return_value=sleep):
            html = ui._local_gap(before, after, {})
            self.assertIn("about 5 local polls", html)
            self.assertIn("Windows recorded sleep", html)
            self.assertIn("11:34 AM", html)
            self.assertIn("2:02 PM", html)
            self.assertNotIn("private", html)
            self.assertNotIn(
                "recorded sleep", ui._local_gap(before, "2026-12-29T08:27:01+00:00", {})
            )
        for invalid in [
            b"",
            b"<Event/>",
            event.replace(b"09:02", b"03:02"),
            event.replace(b"WakeTime", b"SleepTime"),
        ]:
            self.assertIsNone(ui.sleep_bounds(invalid))

    def test_open_success_after_failure_does_not_clear_the_gap(self):
        data = report(True)
        data["workflow_runs"][1]["conclusion"] = "failure"
        ui.poll(self.root, NOW, fetch=lambda _: data)
        self.assertIn("Current probe passed", self.page())
        self.assertIn("27 / 28", self.page())
        self.assertEqual(self.state()["latest"], "failed")
        self.assertIn("Scheduled check failed", self.page())

    def test_failed_open_probe_forecast_excludes_current_window(self):
        data = report(True)
        data["workflow_runs"][0]["conclusion"] = "failure"
        ui.poll(self.root, NOW, fetch=lambda _: data)
        self.assertIn("28 / 28", self.page())
        finish = ui.window_start(NOW) + 29 * ui.INTERVAL
        self.assertIn(ui.local(finish.isoformat()), self.page())
        self.assertIn("next window", self.page())
        self.assertNotIn("Closed windows passed", self.page())


if __name__ == "__main__":
    unittest.main()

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


if __name__ == "__main__":
    unittest.main()

"""Run the actual probe steps with in-process shell fakes. No host traffic."""

import json
import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/monitoring.yml"
STEPS = yaml.safe_load(WORKFLOW.read_text(encoding="utf8"))["jobs"]["probe"]["steps"]
HEALTH = {
    "status": "ok",
    "db": "up",
    "service": "ap-invoice-api",
    "llm_provider": "none",
    "erp_adapter": "mock",
    "schema_version": "20261125120003_auth_user_credential_revoke_anon.sql",
    "extra": "PRIVATE-SENTINEL",
}


def shell(tmp_path, body, scenario, step=1):
    (tmp_path / "fixture").write_text(json.dumps(body), encoding="utf8")
    # curl always writes a body, even on transport failure, to simulate a partial transfer.
    prefix = """
    curl() {
      echo attempt >> counts
      while [[ $# -gt 0 ]]; do
        if [[ "$1" == "-o" ]]; then cp fixture "$2"; fi
        if [[ "$1" == "-D" && "$MODE" = limited ]]; then
          printf 'HTTP/2 429\r\nX-Render-Origin-Server: PRIVATE-SENTINEL\r\nRetry-After: %s\r\n\r\n' "${BACKOFF:-}" > "$2"
        fi
        if [[ "$1" == "-D" && "$MODE" = unavailable ]]; then
          printf 'HTTP/2 503\r\nrEtRy-AfTeR: %s\r\n\r\n' "$BACKOFF" > "$2"
        fi
        shift
      done
      case "$MODE" in
        transport) return 28 ;;
        partial) printf 200; return 18 ;;
        redirected) printf 302 ;;
        cold) if [[ $(wc -l < counts) -lt 3 ]]; then return 28; else printf 200; fi ;;
        denied) printf 403 ;;
        limited) printf 429; return 22 ;;
        unavailable)
          if [[ $(wc -l < counts) -eq 1 ]]; then printf 503; return 22; fi
          printf 200 ;;
        cold_then_limited)
          if [[ $(wc -l < counts) -eq 1 ]]; then printf 503; else printf 429; fi
          return 22 ;;
        *) printf 200 ;;
      esac
    }
    sleep(){ echo "$1" >> waits; }
    date() {
      if [[ "${FAKE_BOUNDARY:-}" = 1 ]]; then
        if [[ -s counts ]]; then echo 1900000000; else echo 1899999700; fi
      else
        command date "$@"
      fi
    }
    python3(){ python "$@"; }
    """
    script = STEPS[step]["run"].replace("/tmp/", "./")
    bash = "C:/Program Files/Git/bin/bash.exe" if os.name == "nt" else "bash"
    result = subprocess.run(
        [bash, "--noprofile", "--norc", "-c", prefix + script],
        cwd=tmp_path,
        env={
            **{k: v for k, v in os.environ.items() if k not in {"BASH_ENV", "ENV"}},
            "MODE": scenario,
            "GITHUB_RUN_ID": os.getenv("GITHUB_RUN_ID", "51752202265"),
            "GITHUB_EVENT_NAME": os.getenv("GITHUB_EVENT_NAME", "workflow_dispatch"),
        },
        # Git Bash plus child processes took over 34 s on the Windows PC.
        # This watchdog only bounds the offline harness. Fake curl and sleep
        # still exercise the workflow's original limits and exact call counts.
        timeout=90 if os.name == "nt" else 15,
        capture_output=True,
        text=True,
        check=False,
    )
    assert "PRIVATE-SENTINEL" not in result.stdout + result.stderr
    (tmp_path / "output").write_text(result.stdout + result.stderr, encoding="utf8")
    return result.returncode


def test_cold_start_waits_twice_before_an_actual_success(tmp_path):
    assert shell(tmp_path, HEALTH, "cold") == 0
    assert (tmp_path / "waits").read_text().splitlines() == ["90", "90"]


def test_rate_limit_is_not_a_cold_start(tmp_path):
    assert shell(tmp_path, HEALTH, "limited") != 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"]
    assert not (tmp_path / "waits").exists()


@pytest.mark.parametrize(
    "advice,expected",
    [
        ("137", "137s"),
        ("2\r\nRetry-After: 3", "unknown"),
        ("PRIVATE-SENTINEL", "unknown"),
    ],
)
def test_429_reports_only_safe_metadata(tmp_path, monkeypatch, advice, expected):
    monkeypatch.setenv("BACKOFF", advice)
    assert shell(tmp_path, HEALTH, "limited") != 0
    output = (tmp_path / "output").read_text()
    assert "origin_header=present" in output and f"retry_after={expected}" in output
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"]
    assert not (tmp_path / "waits").exists()


def test_200_with_interrupted_transfer_is_not_a_cold_start(tmp_path):
    assert shell(tmp_path, HEALTH, "partial") != 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"]


def test_spread_scheduled_checks_without_extra_requests(tmp_path, monkeypatch):
    monkeypatch.setenv("GITHUB_EVENT_NAME", "schedule")
    monkeypatch.setenv("PROBE_DEADLINE", "2000000000")
    monkeypatch.setenv("GITHUB_RUN_ID", "51752202265")
    monkeypatch.setenv("FAKE_BOUNDARY", "1")
    assert shell(tmp_path, HEALTH, "ok") == 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"]
    assert 65 <= int((tmp_path / "waits").read_text()) <= 145


@pytest.mark.parametrize("delay,wait", [("30", "90"), ("117", "117"), ("180", "180")])
def test_service_backoff_respects_cold_start_floor(tmp_path, monkeypatch, delay, wait):
    monkeypatch.setenv("BACKOFF", delay)
    assert shell(tmp_path, HEALTH, "unavailable") == 0
    assert (tmp_path / "waits").read_text().splitlines() == [wait]


@pytest.mark.parametrize(
    "delay", ["181", "PRIVATE-SENTINEL", "0\r\nRetry-After: 140", "-5"]
)
def test_excessive_or_unclear_backoff_never_retries(tmp_path, monkeypatch, delay):
    monkeypatch.setenv("BACKOFF", delay)
    assert shell(tmp_path, HEALTH, "unavailable") != 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"]
    assert not (tmp_path / "waits").exists()


def test_rate_limit_stops_an_in_progress_cold_start_retry(tmp_path):
    assert shell(tmp_path, HEALTH, "cold_then_limited") != 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"] * 2
    assert (tmp_path / "waits").read_text().splitlines() == ["90"]


@pytest.mark.parametrize("deadline", ["", "one", "1000000000"])
def test_expired_or_missing_deadline_blocks_all_traffic(
    tmp_path, monkeypatch, deadline
):
    monkeypatch.setenv("GITHUB_EVENT_NAME", "schedule")
    monkeypatch.setenv("PROBE_DEADLINE", deadline)
    assert shell(tmp_path, HEALTH, "ok", 0) != 0
    assert not (tmp_path / "counts").exists()


def test_three_transport_failures_never_accept_a_partial_file(tmp_path):
    assert shell(tmp_path, HEALTH, "transport") != 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"] * 3
    assert (tmp_path / "waits").read_text().splitlines() == ["90", "90"]


@pytest.mark.parametrize(
    "mode,patch",
    [
        ("redirected", {}),
        ("ok", {"service": "other"}),
        ("ok", {"status": "bad"}),
        ("ok", {"db": "degraded"}),
        ("ok", {"llm_provider": "external"}),
        ("ok", {"erp_adapter": "real"}),
        ("ok", {"schema_version": "invalid"}),
    ],
)
def test_unhealthy_responses_do_not_print_the_body(tmp_path, mode, patch):
    assert shell(tmp_path, HEALTH | patch, mode) != 0


@pytest.mark.parametrize(
    "payload,ok",
    [
        (
            {"error": {"code": "FORBIDDEN", "message": "Password login is disabled"}},
            True,
        ),
        ({"extra": "FORBIDDEN Password login is disabled"}, False),
        ({"error": {"code": "OTHER", "message": "Password login is disabled"}}, False),
    ],
)
def test_auth_error_requires_expected_shape(tmp_path, payload, ok):
    assert (shell(tmp_path, payload, "denied", 2) == 0) is ok


@pytest.mark.parametrize("reason", ["denied", "redirected"])
def test_no_cold_start_retry_for_a_permanent_response(tmp_path, reason):
    assert shell(tmp_path, HEALTH, reason) != 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"]
    assert not (tmp_path / "waits").exists()


@pytest.mark.parametrize("step", [1, 2])
def test_later_steps_check_window_before_access(tmp_path, monkeypatch, step):
    monkeypatch.setenv("GITHUB_EVENT_NAME", "schedule")
    monkeypatch.setenv("PROBE_DEADLINE", "1000000000")
    assert shell(tmp_path, HEALTH, "ok", step) != 0
    assert not (tmp_path / "counts").exists()


@pytest.mark.parametrize("step,mode", [(0, "ok"), (1, "cold")])
def test_boundary_crossed_between_requests(tmp_path, monkeypatch, step, mode):
    monkeypatch.setenv("GITHUB_EVENT_NAME", "schedule")
    monkeypatch.setenv("PROBE_DEADLINE", "1900000000")
    monkeypatch.setenv("FAKE_BOUNDARY", "1")
    assert shell(tmp_path, HEALTH, mode, step) != 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"]


def test_scheduled_success_inside_window(tmp_path, monkeypatch):
    monkeypatch.setenv("GITHUB_EVENT_NAME", "schedule")
    monkeypatch.setenv("PROBE_DEADLINE", "2000000000")
    monkeypatch.setenv("FAKE_BOUNDARY", "1")
    assert shell(tmp_path, HEALTH, "ok") == 0


def test_scheduled_probe_refuses_to_start_with_less_than_request_budget(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("GITHUB_EVENT_NAME", "schedule")
    monkeypatch.setenv("PROBE_DEADLINE", "1899999730")
    monkeypatch.setenv("FAKE_BOUNDARY", "1")
    assert shell(tmp_path, HEALTH, "ok") != 0
    assert not (tmp_path / "counts").exists()


@pytest.mark.parametrize("identity", ["52430192650", "1", "999999999999999999"])
def test_scheduled_limit_never_retries_even_after_spreading(
    tmp_path, monkeypatch, identity
):
    monkeypatch.setenv("GITHUB_EVENT_NAME", "schedule")
    monkeypatch.setenv("GITHUB_RUN_ID", identity)
    monkeypatch.setenv("PROBE_DEADLINE", "2000000000")
    monkeypatch.setenv("FAKE_BOUNDARY", "1")
    assert shell(tmp_path, HEALTH, "limited") != 0
    assert (tmp_path / "counts").read_text().splitlines() == ["attempt"]
    assert 65 <= int((tmp_path / "waits").read_text()) <= 145


def test_offline_shell_is_bounded_and_ignores_user_startup_files(monkeypatch, tmp_path):
    monkeypatch.setenv("BASH_ENV", "should-not-run")
    monkeypatch.setenv("ENV", "should-not-run")
    calls = []

    def capture(args, **kw):
        calls.append(kw)
        return subprocess.CompletedProcess(args, 0, "", "")

    monkeypatch.setattr(subprocess, "run", capture)
    assert shell(tmp_path, HEALTH, "cold") == 0
    assert len(calls) == 1
    assert not {"BASH_ENV", "ENV"} & calls[0]["env"].keys()
    assert calls[0]["timeout"] == (90 if os.name == "nt" else 15)

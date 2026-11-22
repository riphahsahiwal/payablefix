"""N-05: local validation of the Render blueprint (``render.yaml``).

The blueprint is applied in the Render dashboard, so a wrong
``dockerfilePath``, ``healthCheckPath``, ``plan`` or ``autoDeploy``
fails only at deploy time. This test pins the fields the CI
``render-blueprint`` job (drafted on ``work/24pct-ci-gate``) asserts,
against the repo itself — plus the C-12 corrections: the live
service is ``payablefix`` (the old failed service was
``ap-invoice-api``, D-13) and the frontend runs on Netlify, not
Vercel. The CI job itself is not wired here; that stays with the
CI proposal.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]


def _blueprint() -> dict:
    text = (ROOT / "render.yaml").read_text()
    assert "Vercel" not in text, (
        "render.yaml still names Vercel — the frontend is on Netlify (C-12)"
    )
    data = yaml.safe_load(text)
    assert isinstance(data, dict)
    services = data["services"]
    assert len(services) == 1, f"expected exactly one service, got {len(services)}"
    return services[0]


def test_render_blueprint_service_identity():
    svc = _blueprint()
    assert svc["type"] == "web"
    assert svc["runtime"] == "docker"
    # C-12: the live service is payablefix; ap-invoice-api is the
    # old FAILED service (D-13) — the blueprint must not name it.
    assert svc["name"] == "payablefix"


def test_render_blueprint_build_and_health():
    svc = _blueprint()
    assert svc["dockerfilePath"] == "apps/api/Dockerfile"
    assert (ROOT / svc["dockerfilePath"]).is_file()
    assert svc["dockerContext"] == "."
    assert svc["healthCheckPath"] == "/health"
    assert svc["plan"] == "free"
    # The blueprint must never auto-deploy: deploys are founder-approved.
    assert svc["autoDeploy"] is False

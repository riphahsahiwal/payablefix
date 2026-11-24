"""B-04: /health reports the exact schema version from
public.schema_migrations instead of the table-existence heuristic
(v1-not-applied / v1-applied / v1+v2-applied), which could not tell
which migrations were actually applied.
"""

import psycopg

from .conftest import TEST_DSN

_HEURISTIC_VALUES = {"v1-not-applied", "v1-applied", "v1+v2-applied"}


def test_health_schema_version_is_latest_applied_migration(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["db"] == "up"
    with psycopg.connect(TEST_DSN, autocommit=True) as conn, conn.cursor() as cur:
        cur.execute("SELECT max(filename) FROM public.schema_migrations")
        latest = cur.fetchone()[0]
    assert latest is not None, "test DB recorded no migrations"
    assert body["schema_version"] == latest


def test_health_schema_version_is_not_the_old_heuristic(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["schema_version"] not in _HEURISTIC_VALUES

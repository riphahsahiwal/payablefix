"""Stream B (master mission) — db-init.sh guard pins (static).

The REAL evidence for these guards is the drills in
``~/workspace/release2-exec-logs/master-mission/scratch-b/``
(drill-b-clobber.log, drill-c-portclash.log, drill-d-symlink.log).
These tests pin the guard code so a later edit cannot silently drop
it; they do not replace the drills.

D-B3 (2026-11-28): a DANGLING --pgdata symlink passed the
``[ -e "$PGDATA" ]`` clobber check (``-e`` is false for a dangling
symlink) and initdb then failed with "could not create directory …
File exists". The guard must also test ``-L``.

D-B4 (2026-11-28): a --port already held by another cluster failed
only at ``pg_ctl start`` ("could not start server / Examine the log
output") — the reason ("could not bind … Address already in use")
lived only in the new cluster's logfile. The script now pre-flights
the port with pg_isready and fails with a plain message before
running initdb.
"""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
DB_INIT = REPO_ROOT / "scripts" / "db-init.sh"


def test_clobber_guard_covers_symlinks():
    """D-B3: the refuse-to-clobber check must catch dangling symlinks."""
    text = DB_INIT.read_text(encoding="utf-8")
    assert '[ -L "$PGDATA" ]' in text, "clobber guard must test -L as well as -e"


def test_port_preflight_before_initdb():
    """D-B4: the script must refuse an occupied port before initdb."""
    text = DB_INIT.read_text(encoding="utf-8")
    assert "already in use" in text
    assert "pg_isready" in text
    # The port refusal must come before the initdb invocation.
    assert text.index("already in use") < text.index('"$PG_BIN/initdb"')

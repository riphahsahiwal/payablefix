"""Database access: small connection pool + RLS context.

``psycopg_pool`` is not a project dependency, so the pool here is a
bounded ``queue.SimpleQueue`` of ``psycopg`` connections (FastAPI runs
sync endpoints in a thread pool, so a queue is sufficient). Every
connection handed out is a plain transaction (``autocommit=False``);
services own commit/rollback. ``set_rls_context`` sets the JWT-claims
setting the RLS policies read via ``auth.uid()`` — it is transaction
scoped (``SET LOCAL``), so pooled connections cannot leak one user's
identity into another request.
"""

import queue
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any
from uuid import UUID

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Json

from ap_invoice.config import settings
from ap_invoice.domain.audit import to_jsonable

_MAX_CONNECTIONS = 5
_GET_TIMEOUT_SECONDS = 30

_pool: queue.SimpleQueue[psycopg.Connection[Any]] | None = None
_pool_size = 0
_pool_lock = threading.Lock()


def _new_connection() -> psycopg.Connection[Any]:
    """Open one connection with dict rows and manual transactions."""
    return psycopg.connect(settings.database_url, row_factory=dict_row, autocommit=False)


def _borrow() -> psycopg.Connection[Any]:
    global _pool_size
    pool = _pool
    assert pool is not None
    try:
        return pool.get_nowait()
    except queue.Empty:
        pass
    with _pool_lock:
        if _pool_size < _MAX_CONNECTIONS:
            _pool_size += 1
            return _new_connection()
    return pool.get(timeout=_GET_TIMEOUT_SECONDS)


def _return(conn: psycopg.Connection[Any]) -> None:
    global _pool_size
    pool = _pool
    assert pool is not None
    if conn.closed:
        with _pool_lock:
            _pool_size -= 1
        return
    pool.put(conn)


def get_pool() -> queue.SimpleQueue[psycopg.Connection[Any]]:
    """Lazily create the module-level connection pool."""
    global _pool
    if _pool is None:
        _pool = queue.SimpleQueue()
    return _pool


def close_pool() -> None:
    """Close all pooled connections (tests / shutdown)."""
    global _pool, _pool_size
    if _pool is not None:
        while True:
            try:
                conn = _pool.get_nowait()
            except queue.Empty:
                break
            conn.close()
        _pool = None
        _pool_size = 0


@contextmanager
def get_conn() -> Iterator[psycopg.Connection[Any]]:
    """Yield a pooled connection; commit on success, rollback on error."""
    get_pool()
    conn = _borrow()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        _return(conn)


def set_rls_context(conn: psycopg.Connection[Any], user_id: UUID) -> None:
    """Set ``request.jwt.claims`` for this transaction (RLS reads it).

    SET LOCAL (``is_local=true``) scopes the value to the current
    transaction, so one request's identity cannot leak into another
    on a pooled connection. Postgres quirk, verified 2026-11-15: a
    committed SET LOCAL leaves the setting as an EMPTY STRING for the
    rest of the session (RESET / SET TO DEFAULT / set_config(NULL)
    cannot unset it again). That is harmless because ``auth.uid()``
    treats '' as NULL (migration 20261115130001), so a query that
    runs without a context sees zero rows instead of erroring — but
    every request must still call this before any tenant query.
    """
    import json

    claims = json.dumps({"sub": str(user_id)})
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('request.jwt.claims', %s, true)", (claims,))


def jsonb(value: Any) -> Json:
    """Wrap a value for a ``jsonb`` column (Decimal/date/UUID safe)."""
    return Json(to_jsonable(value))

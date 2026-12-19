-- Permission repair only. No migration bookkeeping. Use psql -X on a
-- separately approved database. Without a matching explicit database name
-- the whole rehearsal, including all privilege checks, is rolled back.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '30s';
SET LOCAL search_path = pg_catalog, pg_temp;
\ir db-release-permissions-body.sql
\if :{?commit_permissions_for}
  SELECT current_database() = :'commit_permissions_for' AS confirmed \gset
  \if :confirmed
    COMMIT;
  \else
    ROLLBACK;
    DO $$ BEGIN RAISE EXCEPTION 'Database confirmation mismatch'; END $$;
  \endif
\else
  ROLLBACK;
\endif

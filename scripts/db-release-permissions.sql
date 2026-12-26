-- Permission repair only. No migration bookkeeping. Use psql -X on a
-- separately approved database. Committing requires a database name and
-- the reviewed ledger size. Verify the provider project separately.
\set ON_ERROR_STOP on
BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '30s';
SET LOCAL search_path = pg_catalog, pg_temp;
-- Exact filenames matter: two files have the same timestamp prefix.
DO $check$
DECLARE
  total integer;
  full_schema boolean;
  base_tables text[] := ARRAY[
    'tenants','memberships','vendors','purchase_orders','po_lines','goods_receipts',
    'grn_lines','contracts','contract_prices','invoices','invoice_lines','extraction_runs',
    'match_results','exceptions','approvals','erp_postings','audit_events','llm_calls',
    'jobs','tenant_settings','revoked_tokens','schema_migrations'
  ];
  item text;
  rel regclass;
BEGIN
  IF current_setting('server_version_num')::int < 170000 THEN
    RAISE EXCEPTION 'This release check requires PostgreSQL 17 or newer';
  END IF;
  IF (SELECT count(*) FROM pg_roles WHERE rolname IN
       ('anon','authenticated','service_role','ap_invoice_app')) <> 4
     OR EXISTS (SELECT FROM pg_roles WHERE rolname='ap_invoice_app'
       AND (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb OR rolreplication OR NOT rolcanlogin))
     OR EXISTS (SELECT FROM pg_attribute WHERE attrelid='auth.users'::regclass
       AND attname='password_hash' AND attnum>0 AND NOT attisdropped)
     OR has_any_column_privilege('ap_invoice_app','auth.users','SELECT,INSERT,UPDATE,REFERENCES')
     OR has_table_privilege('ap_invoice_app','auth.users','DELETE,TRUNCATE,TRIGGER,MAINTAIN')
  THEN RAISE EXCEPTION 'Role or hosted Auth shape mismatch'; END IF;

  LOCK TABLE public.schema_migrations IN SHARE MODE;
  SELECT count(*) INTO total FROM public.schema_migrations;
  full_schema := total = 21;
  IF total NOT IN (14,21) OR EXISTS (
    WITH expected(seq, filename) AS (
  VALUES
    (1, '20261114120000_v1_core_schema.sql'),
    (2, '20261114130001_tenant_settings.sql'),
    (3, '20261114130002_fix_memberships_rls.sql'),
    (4, '20261114130003_explanation_source.sql'),
    (5, '20261115130000_force_rls_app_role.sql'),
    (6, '20261115130001_fix_auth_uid_empty_claims.sql'),
    (7, '20261123120000_decider_membership_lookup.sql'),
    (8, '20261123120001_membership_lookup_revoke_anon.sql'),
    (9, '20261123120002_auth_user_by_id_revoke_anon.sql'),
    (10, '20261125120000_p5_financial_policy.sql'),
    (11, '20261125120000_session_revocation.sql'),
    (12, '20261125120001_membership_limit_admin.sql'),
    (13, '20261125120002_set_approval_limit_revoke_anon.sql'),
    (14, '20261125120003_auth_user_credential_revoke_anon.sql'),
    (15, '20261129120001_evaluation_trials.sql'),
    (16, '20261129120002_evaluation_two_seats_supabase.sql'),
    (17, '20261129120003_evaluation_trial_seat_ambiguity_fix.sql'),
    (18, '20261129120004_evaluation_trial_seat_ambiguity_fix2.sql'),
    (19, '20261130120000_evaluation_operator_role.sql'),
    (20, '20261218120000_serialize_trial_seats.sql'),
    (21, '20261218130000_trial_permissions.sql')

    ), delta AS (
      (SELECT filename FROM expected WHERE seq <= total
       EXCEPT ALL SELECT filename FROM public.schema_migrations)
      UNION ALL
      (SELECT filename FROM public.schema_migrations
       EXCEPT ALL SELECT filename FROM expected WHERE seq <= total)
    ) SELECT FROM delta
  ) THEN RAISE EXCEPTION 'Migration ledger mismatch'; END IF;

  IF (to_regclass('public.evaluation_feedback') IS NOT NULL) <> full_schema
    OR (to_regclass('public.evaluation_invites') IS NOT NULL) <> full_schema
    OR (SELECT count(*) FROM pg_attribute WHERE attrelid='public.tenants'::regclass
          AND attname IN ('is_trial','trial_expires_at') AND attnum>0 AND NOT attisdropped)
          <> (CASE WHEN full_schema THEN 2 ELSE 0 END)
    OR EXISTS (SELECT FROM pg_proc WHERE pronamespace='public'::regnamespace
        AND proname='auth_user_credential')
    OR NOT EXISTS (SELECT FROM pg_trigger WHERE tgrelid='public.audit_events'::regclass
        AND tgname='audit_events_no_update' AND tgenabled IN ('O','A') AND tgtype=27
        AND tgfoid='public.prevent_audit_mutation()'::regprocedure)
  THEN RAISE EXCEPTION 'Schema does not match release ledger'; END IF;
  IF full_schema THEN
    base_tables := base_tables || ARRAY['evaluation_feedback','evaluation_invites'];
  END IF;
  FOREACH item IN ARRAY base_tables LOOP
    rel := to_regclass('public.' || item);
    IF NOT EXISTS (SELECT FROM pg_class WHERE oid=rel AND relkind='r'
        AND relowner=current_user::regrole
        AND (item='schema_migrations' OR (relrowsecurity AND relforcerowsecurity)))
    THEN RAISE EXCEPTION 'Missing table, owner or forced RLS mismatch on %', item; END IF;
  END LOOP;
  IF EXISTS (SELECT FROM pg_roles r WHERE r.rolname IN
       ('anon','authenticated','service_role','ap_invoice_app')
       AND (has_schema_privilege(r.oid,'public','CREATE') OR
         EXISTS (SELECT FROM pg_roles parent WHERE parent.oid<>r.oid
          AND pg_has_role(r.oid,parent.oid,'SET') AND NOT pg_has_role(r.oid,parent.oid,'USAGE'))))
  THEN RAISE EXCEPTION 'Unexpected schema creation or switchable role'; END IF;
END
$check$;

-- Check the reviewed schema under the same ledger lock as the filename
-- comparison. An unexpected upgrade must stop even on a supported schema.
\if :{?commit_permissions_for}
  \if :{?commit_schema_files}
    SELECT count(*)::text = :'commit_schema_files' AS schema_confirmed
      FROM public.schema_migrations \gset
    \if :schema_confirmed
    \else
      DO $$ BEGIN RAISE EXCEPTION 'Schema confirmation mismatch'; END $$;
    \endif
  \else
    DO $$ BEGIN RAISE EXCEPTION 'Schema confirmation required'; END $$;
  \endif
\endif

-- The existing migration is an idempotent ACL policy. Reuse the statements
-- without recording an upgrade or executing any trial DDL.
\ir ../supabase/migrations/20261218130000_trial_permissions.sql
REVOKE ALL ON SEQUENCE public.audit_events_id_seq
  FROM PUBLIC, anon, authenticated, service_role, ap_invoice_app;
GRANT USAGE, SELECT ON SEQUENCE public.audit_events_id_seq TO ap_invoice_app;

DO $verify$
DECLARE
  actor name;
  app boolean;
  obj record;
  privilege text;
  allowed boolean;
  full_schema boolean := to_regclass('public.evaluation_invites') IS NOT NULL;
  signatures text[] := ARRAY['auth_user_by_id(uuid)','membership_for_user(uuid,uuid)',
    'set_approval_limit(uuid,uuid,numeric)','prevent_audit_mutation()'];
  signature text;
  routine regprocedure;
BEGIN
  IF full_schema THEN
    signatures := signatures || ARRAY[
      'issue_evaluation_invite(uuid,uuid,text,text,text,text,numeric,timestamptz,text,text,uuid)',
      'check_evaluation_invite(text)','redeem_evaluation_invite(text,text,text,text)',
      'provision_trial_membership(text,text,uuid,text)','provision_trial_seat(uuid,uuid,text)',
      'list_trial_tenants()','list_all_evaluation_feedback()','delete_trial_tenant(uuid)'];
  END IF;
  IF (SELECT count(*) FROM pg_proc WHERE pronamespace='public'::regnamespace
      AND proname IN ('auth_user_by_id','membership_for_user','set_approval_limit',
        'prevent_audit_mutation','issue_evaluation_invite','check_evaluation_invite',
        'redeem_evaluation_invite','provision_trial_membership','provision_trial_seat',
        'list_trial_tenants','list_all_evaluation_feedback','delete_trial_tenant'))
      <> cardinality(signatures)
  THEN RAISE EXCEPTION 'Missing or unexpected function overload'; END IF;

  FOREACH actor IN ARRAY ARRAY['anon','authenticated','service_role','ap_invoice_app'] LOOP
    app := actor = 'ap_invoice_app';
    FOR obj IN SELECT oid,relname FROM pg_class WHERE relnamespace='public'::regnamespace
        AND relname IN ('tenants','memberships','vendors','purchase_orders','po_lines',
        'goods_receipts','grn_lines','contracts','contract_prices','invoices','invoice_lines',
        'extraction_runs','match_results','exceptions','approvals','erp_postings','audit_events',
        'llm_calls','jobs','tenant_settings','revoked_tokens','schema_migrations',
        'evaluation_feedback','evaluation_invites')
    LOOP
      FOREACH privilege IN ARRAY ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE',
                                      'TRIGGER','REFERENCES','MAINTAIN'] LOOP
        allowed := app AND obj.relname <> 'evaluation_invites' AND CASE privilege
          WHEN 'SELECT' THEN true
          WHEN 'INSERT' THEN obj.relname <> 'schema_migrations'
          WHEN 'UPDATE' THEN obj.relname NOT IN ('schema_migrations','evaluation_feedback','revoked_tokens')
          WHEN 'DELETE' THEN obj.relname IN ('exceptions','invoice_lines','match_results','revoked_tokens')
          ELSE false END;
        IF has_table_privilege(actor,obj.oid,privilege) IS DISTINCT FROM allowed
          OR has_table_privilege(actor,obj.oid,privilege || ' WITH GRANT OPTION')
        THEN RAISE EXCEPTION 'Unexpected % for % on %', privilege, actor, obj.relname; END IF;
        IF privilege IN ('SELECT','INSERT','UPDATE','REFERENCES') THEN
          IF has_any_column_privilege(actor,obj.oid,privilege) IS DISTINCT FROM allowed
            OR has_any_column_privilege(actor,obj.oid,privilege || ' WITH GRANT OPTION')
          THEN RAISE EXCEPTION 'Unexpected column grant on %', obj.relname; END IF;
        END IF;
      END LOOP;
    END LOOP;
    FOREACH signature IN ARRAY signatures LOOP
      routine := to_regprocedure('public.' || signature);
      allowed := app AND split_part(signature,'(',1) NOT IN
        ('prevent_audit_mutation','redeem_evaluation_invite','provision_trial_seat');
      IF routine IS NULL OR NOT EXISTS (SELECT FROM pg_proc WHERE oid=routine
          AND proowner=current_user::regrole AND prosecdef=(proname<>'prevent_audit_mutation'))
        OR has_function_privilege(actor,routine,'EXECUTE') IS DISTINCT FROM allowed
        OR has_function_privilege(actor,routine,'EXECUTE WITH GRANT OPTION')
      THEN RAISE EXCEPTION 'Routine mismatch for % on %', actor, signature; END IF;
    END LOOP;
    FOREACH privilege IN ARRAY ARRAY['SELECT','USAGE','UPDATE'] LOOP
      IF has_sequence_privilege(actor,'public.audit_events_id_seq',privilege)
           IS DISTINCT FROM (app AND privilege <> 'UPDATE')
        OR has_sequence_privilege(actor,'public.audit_events_id_seq',privilege || ' WITH GRANT OPTION')
      THEN RAISE EXCEPTION 'Unexpected audit sequence privilege for %', actor; END IF;
    END LOOP;
  END LOOP;
END
$verify$;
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

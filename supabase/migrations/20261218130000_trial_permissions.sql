-- Permissions only. Also included by role bootstrap and restore, where
-- pg_restore --no-privileges loses ACLs and functions regain PUBLIC execute.
-- Keep pre-trial restores usable and leave unrelated public objects alone.
do $permissions$
declare
  app_exists boolean := to_regrole('ap_invoice_app') is not null;
  stub boolean := exists (
    select 1 from pg_attribute
    where attrelid = to_regclass('auth.users') and attname = 'password_hash'
      and attnum > 0 and not attisdropped
  );
  grantees text;
  rel text;
  rights text;
  routine regprocedure;
  signature text;
  platform_role name;
begin
  -- Supabase can grant roles directly. Revoking PUBLIC alone misses them.
  -- The API uses ap_invoice_app. Storage and Auth use separate schemas.
  select 'PUBLIC' || coalesce(', ' || string_agg(quote_ident(rolname), ', '), '')
    into grantees
  from pg_roles where rolname in ('anon', 'authenticated', 'service_role', 'ap_invoice_app');

  foreach rel in array array[
    'tenants', 'memberships', 'vendors', 'purchase_orders', 'po_lines',
    'goods_receipts', 'grn_lines', 'contracts', 'contract_prices', 'invoices',
    'invoice_lines', 'extraction_runs', 'match_results', 'exceptions', 'approvals',
    'erp_postings', 'audit_events', 'llm_calls', 'jobs', 'tenant_settings',
    'revoked_tokens', 'evaluation_invites', 'evaluation_feedback', 'schema_migrations'
  ] loop
    continue when to_regclass('public.' || rel) is null;
    execute format('revoke all on table public.%I from %s', rel, grantees);
    -- Unexpected inherited rights require owner review. Do not change role
    -- memberships or silently continue with an exposed application table.
    for platform_role in select rolname from pg_roles
      where rolname in ('anon', 'authenticated', 'service_role')
    loop
      if has_table_privilege(platform_role, 'public.' || rel,
          'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')
        or has_any_column_privilege(platform_role, 'public.' || rel, 'SELECT,INSERT,UPDATE,REFERENCES')
      then
        raise exception 'Unexpected inherited access to % for %', rel, platform_role;
      end if;
    end loop;
    continue when not app_exists or rel = 'evaluation_invites';
    rights := case
      when rel = 'schema_migrations' then 'select'
      when rel = 'evaluation_feedback' then 'select, insert'
      when rel = 'revoked_tokens' then 'select, insert, delete'
      when rel in ('invoice_lines', 'exceptions', 'match_results') then 'select, insert, update, delete'
      else 'select, insert, update'
    end;
    execute format('grant %s on table public.%I to ap_invoice_app', rights, rel);
  end loop;

  -- Remove grants on every overload, then allow only known entry points.
  -- provision_trial_seat is private to its two SECURITY DEFINER callers.
  for routine in
    select oid::regprocedure from pg_proc
    where pronamespace = 'public'::regnamespace and prokind = 'f'
      and proname in (
        'auth_user_by_id', 'auth_user_credential', 'membership_for_user',
        'set_approval_limit', 'prevent_audit_mutation', 'provision_trial_seat',
        'issue_evaluation_invite', 'check_evaluation_invite', 'redeem_evaluation_invite',
        'provision_trial_membership', 'list_trial_tenants',
        'list_all_evaluation_feedback', 'delete_trial_tenant'
      )
  loop
    execute format('revoke all on function %s from %s', routine, grantees);
    if exists (
      select 1 from pg_roles
      where rolname in ('anon', 'authenticated', 'service_role', 'ap_invoice_app')
        and has_function_privilege(oid, routine::oid, 'EXECUTE')
    ) then
      raise exception 'Unexpected inherited execute privilege on %', routine;
    end if;
  end loop;

  if app_exists then
    if exists (
      select 1 from pg_class
      where relnamespace = 'public'::regnamespace and relname in (
        'evaluation_invites', 'evaluation_feedback', 'revoked_tokens', 'schema_migrations'
      ) and (
        has_table_privilege('ap_invoice_app', oid, 'TRUNCATE,REFERENCES,TRIGGER')
        or has_any_column_privilege('ap_invoice_app', oid, 'UPDATE,REFERENCES')
        or (relname <> 'revoked_tokens' and has_table_privilege('ap_invoice_app', oid, 'DELETE'))
        or (relname in ('evaluation_invites', 'schema_migrations')
            and has_any_column_privilege('ap_invoice_app', oid, 'INSERT'))
        or (relname = 'evaluation_invites' and has_any_column_privilege('ap_invoice_app', oid, 'SELECT'))
      )
    ) then
      raise exception 'Unexpected inherited app privileges on restricted tables';
    end if;
    foreach signature in array array[
      'auth_user_by_id(uuid)', 'membership_for_user(uuid,uuid)',
      'set_approval_limit(uuid,uuid,numeric)',
      'issue_evaluation_invite(uuid,uuid,text,text,text,text,numeric,timestamptz,text,text,uuid)',
      'check_evaluation_invite(text)', 'provision_trial_membership(text,text,uuid,text)',
      'list_trial_tenants()', 'list_all_evaluation_feedback()', 'delete_trial_tenant(uuid)',
      -- Only the local auth stub stores password_hash.
      case when stub then 'auth_user_credential(text)' end,
      case when stub then 'redeem_evaluation_invite(text,text,text,text)' end
    ] loop
      routine := to_regprocedure('public.' || signature);
      if routine is not null then
        execute format('grant execute on function %s to ap_invoice_app', routine);
      end if;
    end loop;
  end if;
end;
$permissions$;

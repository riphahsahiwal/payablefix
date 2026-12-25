-- Synthetic extension for the disposable suite only. No production migration.
DO $guard$
BEGIN
  IF current_database() <> 'ap_invoice_test' THEN
    RAISE EXCEPTION 'requires the disposable database';
  END IF;
END $guard$;
CREATE SCHEMA pf_review;
REVOKE ALL ON SCHEMA pf_review FROM PUBLIC;

CREATE TABLE pf_review.batches (
    tenant_id uuid NOT NULL REFERENCES public.tenants(id),
    id uuid NOT NULL,
    actor uuid NOT NULL,
    digest text NOT NULL,
    summary jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id,id),
    UNIQUE (tenant_id,digest)
);
CREATE TABLE pf_review.sources (
    tenant_id uuid NOT NULL REFERENCES public.tenants(id),
    source_key text NOT NULL,
    case_id uuid NOT NULL,
    actor uuid NOT NULL,
    PRIMARY KEY (tenant_id,source_key)
);
CREATE TABLE pf_review.revisions (
    tenant_id uuid NOT NULL REFERENCES public.tenants(id),
    case_id uuid NOT NULL,
    version integer NOT NULL CHECK (version > 0),
    batch_id uuid NOT NULL,
    actor uuid NOT NULL,
    body jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id,case_id,version),
    FOREIGN KEY (tenant_id,batch_id) REFERENCES pf_review.batches(tenant_id,id)
);
CREATE TABLE pf_review.commands (
    tenant_id uuid NOT NULL REFERENCES public.tenants(id),
    actor uuid NOT NULL,
    key_hash text NOT NULL,
    body_hash text NOT NULL,
    response jsonb NOT NULL,
    PRIMARY KEY (tenant_id,actor,key_hash)
);

DO $policies$
DECLARE
    relation text;
    reader text := $q$ tenant_id IN (
        SELECT m.tenant_id FROM public.memberships m JOIN public.tenants t ON t.id=m.tenant_id
        WHERE m.user_id=auth.uid() AND t.is_synthetic AND NOT t.is_trial
        AND m.role IN ('ap_clerk','approver','admin')) $q$;
    admin_only text := $q$ tenant_id IN (
        SELECT m.tenant_id FROM public.memberships m JOIN public.tenants t ON t.id=m.tenant_id
        WHERE m.user_id=auth.uid() AND t.is_synthetic AND NOT t.is_trial AND m.role='admin') $q$;
    writing text;
BEGIN
    IF EXISTS (SELECT FROM pg_roles WHERE rolname='ap_invoice_app') THEN
        GRANT USAGE ON SCHEMA pf_review TO ap_invoice_app;
    END IF;
    FOREACH relation IN ARRAY ARRAY['batches','sources','revisions','commands'] LOOP
        EXECUTE format('ALTER TABLE pf_review.%I ENABLE ROW LEVEL SECURITY',relation);
        EXECUTE format('ALTER TABLE pf_review.%I FORCE ROW LEVEL SECURITY',relation);
        EXECUTE format('REVOKE ALL ON pf_review.%I FROM PUBLIC',relation);
        EXECUTE format('CREATE POLICY tenant_read ON pf_review.%I FOR SELECT USING (%s)', relation,
            CASE WHEN relation='commands' THEN reader || ' AND actor=auth.uid()'
                 WHEN relation IN ('batches','sources') THEN admin_only ELSE reader END);
        writing := CASE WHEN relation='commands' THEN reader
                   WHEN relation='revisions' THEN admin_only || ' OR (' || reader || ' AND body->>''action''=''note'')'
                   ELSE admin_only END;
        EXECUTE format('CREATE POLICY tenant_append ON pf_review.%I FOR INSERT WITH CHECK (actor=auth.uid() AND (%s))', relation,writing);
        IF EXISTS (SELECT FROM pg_roles WHERE rolname='ap_invoice_app') THEN
            EXECUTE format('GRANT SELECT, INSERT ON pf_review.%I TO ap_invoice_app',relation);
        END IF;
    END LOOP;
END $policies$;

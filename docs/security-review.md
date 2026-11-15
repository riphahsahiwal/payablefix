# Security review (2026-11-15, updated for Phase 2 priorities 1–5)

Scope: authentication, authorization, tenant isolation, file access,
secrets, production configuration. Reviewed by reading the code and
running the tests; findings are marked **fixed**, **documented** (a
pilot/hosting step, not a code change), or **accepted** (a known
limitation with a stated boundary).

## Closed in Phase 2 (2026-11-15)

### A. RLS is bypassed by the superuser database connection (HIGH) — CLOSED
Fixed by Priority 1. The app now connects as the non-superuser role
`ap_invoice_app` (no BYPASSRLS, no superuser) and migration
`20261115130000_force_rls_app_role.sql` sets `FORCE ROW LEVEL
SECURITY` on all 20 tenant tables. A second migration
(`20261115130001_fix_auth_uid_empty_claims.sql`) fixed the
`auth.uid()` failure that FORCE RLS exposed: a committed `SET
LOCAL` leaves `request.jwt.claims` as the empty string `''` for the
rest of a pooled session, and the old `auth.uid()` raised
`''::jsonb` errors. Verified empirically (scratch table, since
dropped): superuser bypasses FORCE RLS, the app role is fully
enforced — no context → 0 rows / INSERT RLS error, cross-tenant
UPDATE → 0 rows, DELETE → permission denied. The app role's DELETE
grant is scoped to exactly `{invoice_lines, exceptions,
match_results}` (the correction/re-match flow's derived rows);
`audit_events` stays append-only (no DELETE grant + no-update
trigger). Covered by `tests/integration/test_rls_app_role.py` (12
tests) plus the 5 cross-tenant tests in `test_rls.py` — full suite
green (API 215 passed, 2 skipped at the P2 re-validation).

**SECURITY DEFINER note** (why the two lookup functions exist and
why they are safe): the app role has no SELECT on `auth.users`, so
login and `_load_user` resolve users through two SECURITY DEFINER
functions, `public.auth_user_by_id(uuid)` and
`public.auth_user_credential(text)`. Both are `REVOKE FROM PUBLIC`
with EXECUTE granted only to the app role; both are single
read-only SELECTs with no dynamic SQL and no search_path
dependence (schema-qualified); the credential function returns
only the password hash for one email and exists only where the
stub's `password_hash` column exists. On hosted Supabase the
credential function is a no-op (GoTrue owns `auth.users`) and the
service user is created in the dashboard instead. This is the
documented exception to "no SECURITY DEFINER" guidance: the
alternative (granting the app role SELECT on auth.users) would
expose every user's hash to every app query.

### F. Hosted authentication is Supabase Auth, not the stub (P2) — CLOSED
Fixed by Priority 2. `supabase_auth.py::verify_supabase_token`
accepts both Supabase signing modes: legacy HS256 via
`SUPABASE_JWT_SECRET` and current ES256/RS256 via JWKS at
`{SUPABASE_URL}/auth/v1/.well-known/jwks.json` (1 h cache, stale
cache reused on fetch failure, unknown `kid` forces one refetch;
any fetch failure with no cache fails closed). It checks signature,
`exp`, `aud="authenticated"`, `iss={SUPABASE_URL}/auth/v1`, and
requires exp/sub/aud/iss. The startup guard now refuses the stub
provider in `production`/`staging`/`pilot` even with a strong
secret, and requires a real SUPABASE_URL there. Under
`auth_provider=supabase` the stub `/auth/login` returns 403 before
any credential check or rate-limit consumption, and memberships
always come from this project's DB under the caller's RLS context —
a valid token alone grants no tenant access (a valid token for a
user with no membership → 403). A token from one provider never
verifies under the other. Verified with locally signed tokens (no
live Supabase project exists yet — creating one is a founder step):
15 unit tests + 12 integration tests, including expiry/wrong-aud/
wrong-iss/stub-token rejection, unknown-kid 401, and ES256 /me.
The web login page still posts to the stub `/auth/login` (disabled
in the pilot) — wiring it to Supabase Auth is owed before pilot
users can sign in via the web UI (see `docs/pilot-prep.md`).

## Fixed in this review

### 1. Non-dev environments refuse the default JWT secret (fixed)
The local JWT stub shipped with a public default secret
(`dev-only-secret-change-me`, 25 bytes) and nothing stopped a hosted
deployment from running on it — anyone who knows the value can forge
tokens for any user. `config.py` now has a startup guard: with
`APP_ENV` set to `production`, `staging` or `pilot`, the process
fails to start on the default secret or on any secret shorter than
32 bytes. Tested in `tests/unit/test_config.py` (4 tests). **Phase 2
update:** the guard now also refuses the stub provider entirely in
hosted envs (see F above) — the pilot does not use `JWT_SECRET` at
all, so there is no pilot secret to generate for it. The stub secret
remains a local-dev-only value.

### 2. Login rate limit is per-account as well as per-IP (fixed)
The login limit (5 per 60 s) was keyed only on client IP, and the IP
comes from `X-Forwarded-For`, which the client controls — an attacker
rotating IPs could brute-force one account past it. Login is now
also limited per account (5 per 60 s per email). Tested in
`tests/integration/test_security.py`:
`test_login_rate_limited_per_account_not_just_per_ip` — five failed
logins lock the account even after the IP bucket is cleared, and a
different account is unaffected.

### 3. Duplicate-file error lost its constructor (fixed, regression)
Found by the concurrency tests, not the review: a priority-1 edit
misplaced `DuplicateFileError.__init__`, so every duplicate upload
(se sequential or concurrent) raised `TypeError` → 500 instead of
409 `DUPLICATE_FILE`. Restored under its class; the orphaned copy
inside `_change_value` was removed. Covered by
`test_upload_duplicate_file_409` and the concurrent duplicate test.

### 4. Concurrent ERP posts with different keys double-posted (fixed)
`post_invoice` read the invoice once, so two simultaneous posts with
different idempotency keys both saw status `approved` and both
inserted a posting. The invoice row is now locked (`SELECT ... FOR
UPDATE`) for the posting transaction, and the same-key race is
closed by `ON CONFLICT DO NOTHING` + replay in `erp.post_draft`.
Covered by the concurrency tests (7 tests, green across 3 runs).

## Verified sound (no change)

- **No user enumeration on login**: unknown user and wrong password
  return the same 401. Passwords are PBKDF2-HMAC-SHA256, 210k
  iterations, per-user salt, constant-time compare.
- **Authorization**: every endpoint requires a role via `require_roles`
  (upload = clerk/admin, decide/post = approver/admin, viewer is
  read-only). Segregation of duties is enforced in `decide_exception`
  (uploader and last field editor cannot decide; approval limits
  apply). Covered by the security and flow tests, including the
  clerk SoD 403.
- **Tenant isolation at the app layer AND the database layer**:
  every repo query is tenant-scoped, `X-Tenant-ID` only selects
  among the caller's own memberships (a non-member tenant is a 403),
  and — since Phase 2 P1 — the app role's connections are also
  enforced by FORCE RLS (see finding A above). Cross-tenant access
  is covered by 5 tests in `test_rls.py` and 12 in
  `test_rls_app_role.py`.
- **File access**: the download endpoint resolves the stored path,
  requires it to stay under `storage_dir` (symlink-aware), requires
  the file to exist, and is tenant-scoped through the invoice lookup.
  Uploads validate extension + magic bytes + 10 MB cap, and files are
  stored under their SHA-256, never under a user-supplied name.
- **Error handling**: the unhandled-exception handler returns a
  generic envelope with a correlation ID, never a stack trace.
- **CORS**: origins come from `CORS_ORIGINS` (localhost:3000 by
  default); no `allow_credentials` — auth uses a Bearer token.
- **Audit trail**: every state change writes an audit row in the same
  transaction; the chain is hash-linked and `verify_chain` is checked
  in the backup drill and the flow tests.
- **MCP server**: stdio transport only (no network listener), six
  read-only tools, tenant-scoped, one audit row per call (verified in
  the final validation; the envelope-hash fix of 2026-11-15 holds).
  The MCP service user (`mcp-service@ap-invoice.internal`) has an
  unusable password hash and can never log in; its RLS context is
  set on every connection and `resolve_tenant_id` raises if it has
  no membership in the tenant (P1, tested).
- **Container image** (P3): non-root user (uid 10001), no OCR
  packages in the image, HEALTHCHECK on `/health`. The image was
  build-verified with buildah; one real bug found and fixed (the
  default storage dir resolved to `/storage`, unwritable by the
  non-root user — the Dockerfile now sets
  `STORAGE_DIR=/app/storage/invoice-originals`).

## Open findings (pilot/hosting steps, not code)

### G. render.yaml sets APP_ENV=prod, which the startup guard does not recognise (HIGH — pre-deploy fix)
The guard's hosted set is `production` / `staging` / `pilot`.
`render.yaml` sets `APP_ENV: prod`, so a deploy from the blueprint
as written would run with NONE of the hosted guards (stub provider
allowed, weak-secret check skipped). **Fix `render.yaml` to
`production` (or `pilot`) before applying the blueprint.** Flagged
in `docs/DEPLOYMENT.md`, `docs/deployment-architecture.md` and
`docs/pilot-prep.md`; `scripts/validate-pilot-env.sh` also fails on
a non-pilot APP_ENV. This is the single most dangerous remaining
configuration item.

### H. No application logging (MEDIUM — recommendation, not implemented)
`main.py` configures no logging and no route/service logs anything
(the only `logger.` calls are the explainer and the MCP server).
Uvicorn's access log is the only request record, so an error
envelope's `request_id` cannot be traced to a log line. See
`docs/observability-review.md` for the recommended patch (log
`ApiError` + unhandled exceptions with their request_id in the
existing handlers). Not implemented in Phase 2 — it needs its own
verification pass.

### B. Tokens cannot be revoked; 8-hour lifetime (MEDIUM)
A stolen token is valid for up to 8 hours; there is no refresh or
revocation list (logout only discards the token client-side). For
the pilot, shorten `JWT_EXPIRY_HOURS` (2 hours is reasonable for a
pilot) and, when Supabase Auth replaces the stub, use its session
revocation. **Phase 2 update:** Supabase Auth is now the hosted
auth (finding F) — revocation is a dashboard action in Supabase,
and the stub's 8-hour lifetime is local-dev only. Do not lengthen
the lifetime.

### C. In-memory rate limiter does not share state (LOW)
The limiter is per-process. With more than one API worker, each has
its own buckets. Acceptable for a single-worker pilot; a shared store
(Redis/Upstash) is needed before horizontal scaling.

### D. Demo accounts use a shared weak password (DEV ONLY)
The five demo accounts all use `demo1234`. They exist only in the
local seed. The pilot must create real accounts with individual
strong passwords and delete the demo accounts from any hosted
database. Never seed demo accounts into a hosted environment.

### E. No account lockout beyond rate limiting (LOW)
Five failed logins per minute per account is the only brute-force
control; there is no progressive lockout or alerting. Acceptable for
the pilot with the per-account limit; add alerting (and consider
lockout) before opening the pilot beyond the founder's team.

## Secrets inventory (what the code actually reads)

From `config.py` + `.env.example` (trimmed 2026-11-15 — keys no code
reads were removed: `LLM_API_KEY`, `LLM_MODEL`, `OLLAMA_*`,
`LANGFUSE_*`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`):

| Secret / setting | Used for | Production handling |
|---|---|---|
| `AUTH_PROVIDER` | `stub` (local) or `supabase` (hosted) | `supabase` in the pilot; the stub is refused in hosted envs |
| `SUPABASE_URL` | Supabase project URL; also the JWKS + `iss` base | Render dashboard; must be a real project URL in hosted envs |
| `SUPABASE_JWT_SECRET` | HS256 verification for legacy Supabase projects | Only for legacy HS256 projects; empty for current ES256/JWKS projects |
| `JWT_SECRET` | HS256 token signing (local stub ONLY) | Local dev only — never set for the pilot; guarded by the startup check |
| `DATABASE_URL` | Postgres connection (app role `ap_invoice_app`) | Hosted DB URL with the app role (finding A, closed); never in the repo |
| `ADMIN_DATABASE_URL` | Superuser DSN for seed/migrations only | Local dev only; never a dashboard secret |
| `CORS_ORIGINS` | Allowed browser origins | Deployed web origin(s) only |
| `OCR_ENGINE` | Which OCR engine runs | `text_layer` for the pilot (scans go to manual entry — see `docs/ocr-safety.md`); `tesseract` is the candidate after a real-document eval |
| `LLM_PROVIDER` | Reported in /health only | `none` — no provider is wired; no API key exists or is needed |

No secrets are in Git, logs or config files. `.env` is gitignored;
verify with `git status` before any commit that touches the repo root.

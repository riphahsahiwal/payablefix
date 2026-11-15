# Security review (2026-11-15)

Scope: authentication, authorization, tenant isolation, file access,
secrets, production configuration. Reviewed by reading the code and
running the tests; findings are marked **fixed**, **documented** (a
pilot/hosting step, not a code change), or **accepted** (a known
limitation with a stated boundary).

## Fixed in this review

### 1. Non-dev environments refuse the default JWT secret (fixed)
The local JWT stub shipped with a public default secret
(`dev-only-secret-change-me`, 25 bytes) and nothing stopped a hosted
deployment from running on it — anyone who knows the value can forge
tokens for any user. `config.py` now has a startup guard: with
`APP_ENV` set to `production`, `staging` or `pilot`, the process
fails to start on the default secret or on any secret shorter than
32 bytes. Tested in `tests/unit/test_config.py` (4 tests). The pilot
still needs a real secret generated and stored in the password
manager (founder step).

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
- **Tenant isolation at the app layer**: every repo query is
  tenant-scoped, `X-Tenant-ID` only selects among the caller's own
  memberships (a non-member tenant is a 403), and cross-tenant
  access is covered by 5 tests. See the RLS finding below — the app
  layer is the control that is actually enforced today.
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

## Open findings (pilot/hosting steps, not code)

### A. RLS is bypassed by the superuser database connection (HIGH)
The app connects as the local Postgres superuser. Superusers bypass
row-level security even when it is forced, and no migration sets
`FORCE ROW LEVEL SECURITY`. The RLS policies therefore do **not**
enforce anything for the app's connections today; tenant isolation
rests entirely on the app layer (verified by tests, but a single
unscoped query would leak across tenants). Before any hosted pilot:
create a dedicated non-superuser database role for the app, grant it
only the tables it needs, and add `FORCE ROW LEVEL SECURITY` on the
tenant tables — then re-run the cross-tenant tests against that role.
Do not add `FORCE RLS` alone while connecting as superuser; it
changes nothing for that connection. Also audit the queries that run
before `set_rls_context` (notably login's `auth.users` lookup) so a
forced policy cannot lock out legitimate logins.

### B. Tokens cannot be revoked; 8-hour lifetime (MEDIUM)
A stolen token is valid for up to 8 hours; there is no refresh or
revocation list (logout only discards the token client-side). For the
pilot, shorten `JWT_EXPIRY_HOURS` (2 hours is reasonable for a
pilot) and, when Supabase Auth replaces the stub, use its session
revocation. Do not lengthen the lifetime.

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
| `JWT_SECRET` | HS256 token signing (local stub) | Strong random ≥ 32 bytes, password manager; guarded by the startup check |
| `DATABASE_URL` | Postgres connection | Hosted DB URL with the non-superuser app role (finding A); never in the repo |
| `SUPABASE_URL` | Defined but unused locally | Needed only when Supabase Auth/storage land |
| `CORS_ORIGINS` | Allowed browser origins | Deployed web origin(s) only |
| `OCR_ENGINE` | Which OCR engine runs | `tesseract` for the light hosted worker; `text_layer` for the demo |
| `LLM_PROVIDER` | Reported in /health only | `none` — no provider is wired; no API key exists or is needed |

No secrets are in Git, logs or config files. `.env` is gitignored;
verify with `git status` before any commit that touches the repo root.

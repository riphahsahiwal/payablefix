# P0 Security — 27% Program Work Log

Workstream: P0-SECURITY · Branch: `work/27pct-p0-security` · Worktree:
`~/workspace/ap-invoice-exception-agent-worktrees/27pct-p0`
Base: `origin/main` @ `23d622d` (RC-3 released 2026-11-22).
Scope: directive §6 (a)–(e). No merge, no deploy, no customer contact, $0.

## Start state (2026-11-22 ~00:46 PKT)

- Worktree at `23d622d`, branch `work/27pct-p0-security`, clean.
  Symlinks in place: root `.env`, `apps/api/.venv`, `apps/web/node_modules`.
- Pre-existing guard coverage (verified by reading, not assumed):
  F1 decision guards in `services/exceptions.py` (NULL/zero/negative/
  NaN totals, NULL/NaN/negative/zero limits, non-PKR currency incl.
  admin, over-limit, SoD uploader + last-field-editor, role gate,
  replay-vs-409, `FOR UPDATE` concurrency) — covered by
  `test_decision_guards.py` (21 tests) and `test_concurrency.py`.
  Posting re-verification in `services/erp_posting.py` (current
  total/currency/limit, decider membership, poster SoD) — covered by
  `test_reliability.py` + `test_erp_posting.py`.
- RLS: `FORCE ROW LEVEL SECURITY` on all tenant tables, app role
  `ap_invoice_app` non-superuser, no BYPASSRLS, no SELECT on
  `auth.users`, DELETE only on `invoice_lines`/`exceptions`/
  `match_results` — covered by `test_rls_app_role.py` + `test_rls.py`.
- Auth: stub HS256 (8 h) / Supabase ES256+JWKS or HS256, role from
  memberships (never token claims), login rate limit 5/60 s per IP
  AND per email, `auth_user_credential` SECURITY DEFINER lookup.
  Hosted config guarded: `render.yaml` sets `APP_ENV=pilot` +
  `AUTH_PROVIDER=supabase`; stub + hosted env refuses to start.
- Web: `ap_token` is a JS-readable `SameSite=Lax` session cookie by
  design (documented trade-off, HttpOnly SSR hardening deferred);
  Supabase session mirrored into the same cookie via a cookie-backed
  storage adapter (no localStorage). CSP: production
  `script-src 'self' 'unsafe-inline'` (no `unsafe-eval`), dev-only
  `unsafe-eval` exception (RC-3). No `dangerouslySetInnerHTML` /
  inline `<script>` in app code (grep, 2026-11-22).

## Actions

1. Read `AGENTS.md`, `verification-before-completion`, `security-review`,
   `test-driven-development` skills in full; traced decision, posting,
   auth, RLS, cookie/CSP and storage flows.
2. Fresh audit of decision guards + API layer + auth/session + CORS/CSP
   + multi-tenancy (findings in `docs/security/AUDIT_27PCT.md`).
3. Live production header check (curl, read-only, 2026-11-22 ~00:51 PKT):
   `https://payablefix.netlify.app/login` returns
   `Content-Security-Policy: default-src 'self'; script-src 'self'
   'unsafe-inline'; ...` — **no `unsafe-eval`** — plus `nosniff`,
   `DENY`, HSTS. Netlify deploy `6b01eda00da4112d6b93b5c8` @ `23d622d`.
4. Nonce-CSP feasibility research (Next.js 15 App Router): per-request
   nonce via `middleware.ts` + `x-nonce` + `'strict-dynamic'` is the
   documented path, but it forces every matched route dynamic
   (`headers()` in layout), needs a Report-Only rollout first, and
   needs a production-build verification pass this workstream cannot
   run against the shared E2E ports. NOT implemented; recorded as
   founder decision FD-P0-3 with exact spike steps.
5. Wrote adversarial tests FIRST (TDD red):
   `apps/api/tests/integration/test_p0_adversarial.py` — 22 tests
   (verification count; the implementation note said 21 — pytest
   collects 22 `def test_` functions)
   (§1 resurrection ×2, §2 privilege escalation ×7, §3 transitions/
   validation/replay ×6, §4 multi-tenancy ×2, §5 auth/session ×3,
   plus unauthenticated-access test). Tests 1, 2, 6 are RED on the
   `23d622d` baseline (see §Findings).
6. Minimal fixes (green step, only where a failing test proved a defect):
   - `services/exceptions.py`: a rejection is final — approving the
     last open exception no longer flips a rejected (or posted)
     invoice to `approved`.
   - `services/erp_posting.py`: posting re-verification refuses when
     any exception on the invoice was rejected (`EXCEPTION_REJECTED`,
     403), even from an inconsistent stored state.
   - `auth.py`: stub JWT decode now requires `exp` + `sub` claims
     (PyJWT otherwise accepts exp-less tokens forever).
7. E2E header/cookie spec (Playwright, no DevTools):
   `apps/web/e2e/security-headers.spec.ts` — 5 tests (verification
   count; the implementation note said 4) (live hardening
   headers, `ap_token` attributes incl. known non-HttpOnly state,
   logout deletes the cookie + routes stay locked, garbage token
   treated as unauthenticated, unauthenticated API 401s).
8. Extended `apps/web/__tests__/security-headers.test.tsx`: production
   `script-src` has no `unsafe-eval` (pins the documented residual
   `unsafe-inline`); dev branch keeps the `unsafe-eval` exception.

## Files changed

- `apps/api/src/ap_invoice/services/exceptions.py` (Fix 1)
- `apps/api/src/ap_invoice/services/erp_posting.py` (Fix 2)
- `apps/api/src/ap_invoice/auth.py` (Fix 3)
- `apps/api/src/ap_invoice/services/repo.py` (Fix 4 — verification-found, see D-4)
- `apps/api/tests/integration/test_p0_adversarial.py` (NEW, 22 tests)
- `apps/web/e2e/security-headers.spec.ts` (NEW, 5 tests)
- `apps/web/__tests__/security-headers.test.tsx` (+2 tests)
- `docs/security/AUDIT_27PCT.md` (NEW, audit report)
- `docs/project/27PCT_P0_LOG.md` (this file)

Not touched: other services, `.github/workflows`, `docs/recovery`,
`docs/commercial`, `eval/`, `docs/operations`, `docs/compliance`,
`next.config.ts` (nonce NOT implemented — see FD-P0-3).

## Findings (HIGH-confidence only; detail in AUDIT_27PCT.md)

- D-1 (HIGH, fixed): reject-then-approve resurrects a rejected
  invoice to `approved` — a human refusal silently overridden.
- D-2 (HIGH, fixed): posting re-verification trusted invoice status
  + latest approval only — an `approved` invoice with a rejected
  exception posted successfully.
- D-3 (MEDIUM, fixed): stub JWT decode accepted tokens with no `exp`
  claim (never-expiring token).
- D-4 (HIGH, found + fixed in verification, not in the implementation
  pass): correcting an approved invoice 500s — `PATCH /invoices/{id}/
  fields` hits `ForeignKeyViolation: exceptions_match_result_id_fkey`
  in `delete_open_exceptions_and_matches`, which deleted ALL match
  results while decided exceptions (kept as history) still reference
  them. Approved invoices are correctable by design (only posted/
  rejected are terminal), so every correction of an approved invoice
  — and of any invoice with a decided exception — failed. Fix: the
  match-results DELETE now keeps rows still referenced by a remaining
  exception (`NOT EXISTS` on `exceptions.match_result_id`). Same fix
  also covers the rematch path, which shares the helper.
- Two new-test assertion bugs, fixed in verification (test-only, no
  production change): the audit-UPDATE test expected
  `InsufficientPrivilege`, but UPDATE is GRANTED to the app role
  (`db-create-app-role.sql` grants UPDATE on all public tables) —
  the block is the absence of an UPDATE RLS policy under FORCE RLS
  (0 rows touched; the `audit_events_no_update` trigger is the
  backstop). The test now asserts `rowcount == 0` + payloads
  unchanged + chain intact. The login-envelope test compared full
  JSON bodies, which can never be equal because `request_id` is
  per-request; it now compares the envelope minus `request_id`.
- K-1 (KNOWN, not fixed here): `ap_token` + Supabase session cookies
  are JS-readable by design; XSS can steal a live token. HttpOnly
  SSR cookies are the planned hardening (founder-gated change).
- K-2 (KNOWN, not fixed here): issued access tokens stay valid until
  expiry after logout (8 h stub / 1 h Supabase); no revocation list.
- O-1..O-3: observations (login timing oracle, Idempotency-Key value
  never stored, `connect-src` still lists `http://localhost:8000`
  in production).

## Tests — exact counts (full runs vs reruns distinguished)

Verification run by P0-VERIFICATION agent, 2026-11-22 ~01:00–02:10 PKT.
Worktree `~/workspace/ap-invoice-exception-agent-worktrees/27pct-p0`,
branch `work/27pct-p0-security`, base `23d622d`. All logs in
`~/workspace/27pct-p0-verify-logs/` (outside the repo). Backup patch
of the pre-verification uncommitted tree:
`~/workspace/27pct-p0-backup.patch`.

- RED-GREEN (revert-fix rerun, new adversarial file only):
  - RED — 3 guard files reverted (`auth.py`, `erp_posting.py`,
    `exceptions.py`), `pytest tests/integration/test_p0_adversarial.py`:
    **6 failed, 16 passed** (22 tests, 124.94 s).
    Log: `red-adversarial.log`.
    Expected defect failures (exact modes):
    - `test_reject_then_approve_second_exception_keeps_invoice_rejected`:
      `AssertionError: assert 'approved' == 'rejected'` — the approve
      flipped the rejected invoice to `approved` (D-1).
    - `test_posting_refused_when_any_exception_rejected`:
      `assert 200 == 403` — POST returned 200 with a draft
      (`{"status":"posted","draft_id":"MOCK-..."}`) (D-2).
    - `test_token_without_expiry_is_rejected`: `assert 200 == 401` —
      exp-less token returned the `/auth/me` profile (D-3).
    Unexpected failures (same run, independent of the reverted files —
    all three persisted GREEN, see below):
    - `test_correcting_approved_invoice_...`: PATCH fields → 500
      `INTERNAL_ERROR`, `ForeignKeyViolation:
      exceptions_match_result_id_fkey` in
      `delete_open_exceptions_and_matches` (D-4).
    - `test_audit_events_cannot_be_updated_...`: `Failed: DID NOT
      RAISE InsufficientPrivilege` — UPDATE is granted; RLS blocks
      it (0 rows), not the grant.
    - `test_login_unknown_email_...`: full-body equality failed —
      `request_id` differs per request (`req_a56d...` vs
      `req_e27f...`).
  - RESTORE — fix re-applied from the backup patch; verified
    byte-identical to the pre-revert tracked diff
    (`git diff HEAD` vs backup, 4 files, 81 insertions, 7 deletions).
  - GREEN — same file, fix restored: **3 failed, 19 passed**
    (125.34 s). Log: `green-adversarial.log`. The 3 defect tests
    pass; the same 3 unexpected failures persist (proving they are
    independent of the D-1/D-2/D-3 fixes).
- Verification fixes (small, safe, test-covered; §6 of the task):
  - `repo.py`: match-results DELETE keeps rows referenced by remaining
    exceptions (D-4). `test_p0_adversarial.py`: audit test asserts
    `rowcount == 0` + unchanged payloads (real RLS mechanism);
    login test compares the envelope minus `request_id`; unused
    `import pytest` removed; one blank line added for `ruff format`.
  - 3-fixed-tests rerun: **3 passed** (20.66 s).
    Log: `green-3-fixed.log`.
- FULL API SUITE (pre-fix tree, fix restored, `pytest -q`):
  **3 failed, 333 passed, 3 skipped**, 267 warnings, 965.55 s.
  Log: `full-api.log`. The only failures were the 3 unexpected
  P0-adversarial tests above; no pre-existing test failed.
- FULL API SUITE RERUN (after the 3 verification fixes, `pytest -q`):
  **336 passed, 3 skipped, 0 failed**, 267 warnings, 994.48 s.
  Log: `full-api-rerun.log`. NOTE: one whitespace-only blank line
  was added to `test_p0_adversarial.py` (ruff format) after this
  rerun started; it changes no code — the final file-level run
  below covers the exact committed tree.
- FINAL adversarial file run (exact committed tree):
  **22 passed**, 42 warnings, 120.30 s. Log:
  `green-adversarial-final.log`.
- FULL WEB VITEST (`pnpm exec vitest run`): **21 files, 131 passed,
  0 failed** (70.03 s). Log: `vitest-full.log`. Includes
  `security-headers.test.tsx` (3 tests: 1 pre-existing + 2 new).
- E2E (Playwright config, servers started/stopped by the runner):
  - `e2e/security-headers.spec.ts`: **6 passed** (1 setup +
    5 spec tests, 2.6 m). Log: `e2e-security-headers.log`.
  - `e2e/login.spec.ts`: **5 passed** (2.0 m). Log: `e2e-login.log`.
  - Full E2E suite NOT run (out of scope for this stream).
  - E2E servers confirmed stopped afterwards (ports 3000/8000 down).
- Lint / types (slot-free re-checks on the final tree):
  - `ruff check src tests`: **All checks passed!**
    Log: `ruff.log`.
  - `ruff format --check` on the changed Python files: test file
    clean; `repo.py` has ONE pre-existing unformatted hunk
    (line ~236, `invoiced_qty` dict) that is also unformatted at
    HEAD — left untouched. Repo-wide `ruff format --check`: 25 files
    would be reformatted (pre-existing; `make lint` does not run
    format).
  - `mypy src`: **Success: no issues found in 42 source files.**
    Log: `mypy.log`.
  - `tsc --noEmit`: exit 0, clean. Log: `tsc.log`.
  - `pnpm lint` (eslint): clean, no findings. Log: `eslint.log`.
- Slot-free checks from the implementation pass (unchanged):
  `py_compile` on the 4 Python files OK; `ruff check` + `ruff format`
  on the 4 Python files OK (1 import-sort fix applied).

## Commits

- `4ce3309` (branch `work/27pct-p0-security`, base `23d622d`):
  "security(P0): fix reject-resurrection, posting-over-rejection,
  exp-less stub tokens, correction FK 500 [skip netlify]" — 9 files,
  +1474/−10. (First committed as `049dbe0`, amended once to record
  this SHA in the log.) Pushed to `origin` (branch only, no PR,
  no merge).

## Limitations

- E2E runs against `next dev` (dev CSP with `unsafe-eval`); the
  production CSP is verified by the vitest branch test + the live
  Netlify header check, not by a production-build browser run.
- The nonce-CSP spike was assessed, not implemented (FD-P0-3).
- No hosted Supabase Auth live test: stub-mode tests only; the
  Supabase verifier path is covered by existing unit/integration
  tests (`test_supabase_auth.py`, `test_auth_supabase.py`), unchanged.
- Login timing oracle (O-2) noted, not fixed: no reliable TDD test
  exists for a timing property; the fix (dummy-hash verify) is a
  one-line hardening for a follow-up.

## Blockers

- None. Test slot required before final verification (coordinator).

## Founder decisions needed

- FD-P0-1: approve the "rejection is final" semantics (Fix 1/2) — or
  prefer the stricter alternative (409 on any decision for a
  terminal invoice's open exceptions)? The implemented behaviour
  keeps deciding remaining exceptions possible; the alternative
  strands them open in the queue.
- FD-P0-2: approve the HttpOnly SSR cookie hardening as a follow-up
  (K-1)? It changes the auth architecture (server-side session
  handling) and needs its own design + E2E pass.
- FD-P0-3: approve the nonce-based CSP spike (middleware + layout
  `headers()` + Report-Only rollout + production-build E2E)?
- FD-P0-4: zero/negative totals (credit notes) still have no approved
  workflow — unchanged by this workstream; still needs a separately
  specified workflow before any such invoice can be approved/posted.

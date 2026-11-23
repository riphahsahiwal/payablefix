# Final security / financial review — PayableFix pre-release verification (§11)

- **Tree reviewed:** `work/21pct-final-integrated` @ `ae0e7578feff51ba3de1221680e831e5313e48db`,
  tree `a61139be42238b3a5ba8f2be5ea40795fb36a775` (re-verified by `git rev-parse` in the
  worktree before any work; `main` is `23d622d`, untouched).
- **Worktree / branch:** `~/workspace/ap-invoice-exception-agent-worktrees/preflight-sec`,
  branch `work/preflight-sec` (from `ae0e757`, no other commits on the branch at review time).
- **Date:** 2026-11-23. **Reviewer:** §11 worker (preflight program, coordinator-verified reporting).
- **Method:** read the code on this exact tree (did not trust prior reports); re-ran the
  targeted adversarial / terminal-state / financial-authorization / RLS / ERP test files
  on this tree under the shared test lock; applied the `security-review` skill
  (HIGH-confidence findings only) and `verification-before-completion` (no claim without
  fresh evidence). Prior work re-verified, not re-trusted: P6 security
  (`docs/project/21PCT_P6_SECURITY.md`), P7 ERP, P10 gaps, P13 legal review, and the
  deliverables-branch founder register (`work/24pct-final-deliverables` @ `0e3322a`).
- **Scope:** full security + financial model on the final tree. No merge, no deploy, no
  hosted change, no financial action, no customer contact, no real data, $0 spent.

## Verdict (one paragraph)

No HIGH-confidence vulnerability was found, and every financial control in §1 passed
on fresh test evidence on this tree (169 passed in the focused financial batch, 0 failed;
see §2). The financial model is fail-closed where it matters: approved invoices are
terminal for correction, rematch, and exception decisions (409 `INVOICE_TERMINAL`, no
Admin exception); approval and posting re-verify total / currency / limit / membership /
segregation of duties against *current* state; there is no auto-approval path anywhere.
The one material governance gap is the Admin role itself: a single Admin membership
carries every power except foreign-currency approval, and nothing in code limits who
may hold it — which is why the key deliverable of this review is the least-privilege
proposal in §3 / `ADMIN_LEAST_PRIVILEGE_PROPOSAL.md`, and why the interim safety rule
is: **do not provision any Admin membership until the founder explicitly decides FR-38.**
The known auth residuals (JS-readable tokens, no access-token revocation list) are
unchanged from P6, bounded by the 1 h token lifetime + per-request membership re-check,
and must not be fixed by a silent architectural change — see §4. No production code
was changed by this review (§5).

## §1 — Financial controls: per-control verification

All controls verified in code on `ae0e757` AND by the fresh focused runs in §2.
"Evidence" names the test file + test(s); counts are from the fresh runs.

| # | Control | Code truth on this tree | Evidence (fresh run, this tree) | Result |
|---|---|---|---|---|
| F-01 | Approved invoices terminal for direct correction | `services/invoices.py:1012-1040` — status `posted`/`rejected`/`approved` → 409 `INVOICE_TERMINAL`. Service takes no role: no Admin bypass by design (comment cites ADR-0008 Option A). | `test_sec_option_a.py` (17): `test_approver_correcting_approved_invoice_is_refused_409`, `test_correcting_posted_invoice_refused_for_approver_and_admin`, `test_correcting_approved_invoice_refused_for_every_field_route`, `test_repeated_correction_attempts_on_approved_all_refused_no_audit`, `test_concurrent_corrections_on_approved_all_refused_state_unchanged`; `test_p0_adversarial.py`: `test_admin_correcting_approved_invoice_is_refused_409`, `test_correcting_approved_invoice_is_refused_409_and_state_unchanged` | PASS |
| F-02 | No Admin exception to the terminal rule (rematch) | `services/invoices.py:1234-1262` — same terminal set → 409 `INVOICE_TERMINAL`, incl. admin. | `test_sec_option_a.py`: `test_rematch_approved_invoice_refused_for_admin`, `test_concurrent_rematches_on_approved_all_refused`; `test_p6_security.py`: `test_approver_rematch_approved_invoice_is_409`; `test_p0_adversarial.py`: `test_rematch_approved_invoice_is_refused_409` | PASS |
| F-03 | No phantom exception decisions | `services/exceptions.py:199-212` — open exception on an `approved`/`posted` invoice → 409 `INVOICE_TERMINAL` for every role (deciding it would silently un-approve). `rejected` invoices NOT covered: deciding their open exceptions is the normal flow. | `test_sec_option_a.py`: `test_reject_on_phantom_open_exception_of_approved_invoice_is_refused`, `test_approve_on_phantom_open_exception_of_approved_invoice_is_refused`, `test_decide_on_phantom_open_exception_of_posted_invoice_is_refused`, `test_decide_on_open_exception_of_rejected_invoice_still_allowed`; `test_sec_option_a.py`: `test_audit_chain_intact_after_blocked_attempts` | PASS |
| F-04 | No silent reopening (rejection is final) | `services/exceptions.py:324-353` — approving remaining exceptions after a rejection records the decisions but must not flip the invoice to `approved` (`rejected_count == 0` required); a posted invoice never flips back. | `test_p0_adversarial.py`: `test_reject_then_approve_second_exception_keeps_invoice_rejected`, `test_posting_refused_when_any_exception_rejected`; `test_concurrency.py`: `test_concurrent_approve_and_reject_one_wins_one_audit_event` (in `test_p0_adversarial.py`) | PASS |
| F-05 | No reuse of stale approvals (posting-time reauthorization) | `services/erp_posting.py:_verify_approval_still_valid` (:116-227) re-verifies against current state: approval record exists, no rejected exception, decider still a member (via SECURITY DEFINER `membership_for_user`, P6-01), F1 guards on current total/currency/limit. | `test_sec_financial_adversarial.py`: `test_posting_refused_when_total_nan_after_approval`, `test_posting_refused_when_total_negative_after_approval`, `test_posting_refused_when_decider_limit_nan_after_approval`, `test_posting_refused_when_decider_limit_missing_after_approval`; `test_erp_posting.py`: `test_post_by_non_approver_is_rejected_and_not_audited_as_post` | PASS |
| F-06 | Correct HTTP 409 responses | Terminal → 409 `INVOICE_TERMINAL`; decided exception re-decided with a different body → 409 `CONFLICT`; same key, different invoice → 409 `IDEMPOTENCY_REPLAY_MISMATCH`; second post with a new key → 409 `CONFLICT`. | `test_sec_option_a.py` (409s above); `test_decision_guards.py`: `test_repeated_decision_conflicts_and_replays`; `test_erp_posting.py`: `test_same_key_different_invoice_is_409`, `test_second_post_with_new_key_is_409_conflict` | PASS |
| F-07 | Rejection of invalid totals | Decision F1 guards (`services/exceptions.py:237-280`): missing / non-finite / ≤ 0 total, missing or non-PKR currency, NULL/non-finite approver limit, over-limit — all block APPROVE for every role incl. admin (admin exempt from the *limit* only). Correction validation (`services/invoices.py:1051-1096`): header + line amounts finite, non-negative, fit `numeric(18,4)`; currency 1–3 chars; vendor must exist in-tenant; tax rate 0–1. Zero total stays storable; approval of it stays blocked at F1. | `test_decision_guards.py` (20): `test_null_total_blocks_approval_but_not_rejection`, `test_zero_total_blocks_approval_but_not_rejection`, `test_negative_total_blocks_approval_but_not_rejection`, `test_nan_total_blocks_approval_but_not_rejection`, `test_infinity_total_is_rejected_by_the_schema`, `test_nan_limit_blocks_approval_but_not_rejection`, `test_negative_limit_blocks_approval`, `test_zero_limit_blocks_approval`, `test_at_limit_approves`, `test_under_limit_valid_pkr_approves`, `test_admin_approves_supported_pkr`; `test_sec_financial_adversarial.py` (20): `test_patch_total_nan_is_400_and_invoice_unchanged`, `test_patch_total_infinity_is_400`, `test_patch_total_negative_is_400`, `test_patch_total_oversized_is_400_not_500`, `test_patch_line_amount_negative_is_400`, `test_patch_line_qty_nan_is_400`, `test_patch_total_zero_stores_but_approval_still_blocked` | PASS |
| F-08 | Currency fail-closed (PKR only, no conversion) | `SUPPORTED_CURRENCY = "PKR"` (`services/exceptions.py:40`); approve + post both refuse NULL/non-PKR with `CURRENCY_NOT_SUPPORTED`; no exchange rate anywhere. Admin cannot approve a foreign-currency invoice (may reject/defer). | `test_decision_guards.py`: `test_foreign_currency_blocks_approval_for_everyone_but_not_rejection`, `test_null_currency_blocks_approval_but_not_rejection`, `test_usd_above_limit_blocks_approval`; `test_sec_financial_adversarial.py`: `test_currency_corrected_to_pkr_then_approves` | PASS |
| F-09 | Approval limits | Approver needs an explicitly configured finite limit; total above it → `APPROVAL_LIMIT_EXCEEDED`; admin exempt from the limit only, never from total/currency. Posting re-checks the *decider's current* limit (F-05). | `test_decision_guards.py`: `test_approver_without_limit_cannot_approve_but_may_reject`, `test_over_limit_reject_stays_usable`, `test_at_limit_approves`; `test_erp_posting.py` via F-05 | PASS |
| F-10 | Segregation of duties | Decide: uploader and last field editor blocked (`services/exceptions.py:217-230`). Post: same two blocks (`services/erp_posting.py:145-160`). Applies to admin too (admin is a different person, not an exemption). | `test_p0_adversarial.py`: `test_uploader_approver_cannot_decide_own_upload_but_admin_can`, `test_last_field_editor_cannot_decide`; `test_p6_security.py`: `test_viewer_erp_post_is_403_and_writes_nothing` (role gate is the sole enforcer post-P6-01, verified by P6 mutation check) | PASS |
| F-11 | Idempotency | Post: `(tenant_id, idempotency_key)` unique in `erp_postings`; replay returns the stored draft, no second draft, no second audit event; divergent stored-`posted` + invoice-still-`approved` state is reconciled in-transaction (`_reconcile_posted_invoice`, P7) with a `reconciled: true` event. Decision: replay of the exact same decision by the same decider returns the stored approval (`replayed: true`); any other body on a decided exception → 409. Blank/whitespace-only keys → 400 on both endpoints (P7 + P10). **Observation (not a defect):** the decision endpoint validates the `Idempotency-Key` header's presence but never passes it to the service — decision idempotency comes from the prior-approval check, not the key. See §6, item D-3. | `test_erp_posting.py` (11): `test_post_replay_returns_stored_draft`, `test_post_replay_after_restart_keeps_one_draft`, `test_missing_idempotency_key_is_400`, `test_same_key_different_invoice_is_409`, `test_key_reuse_across_tenants_is_isolated`, `test_second_post_with_new_key_is_409_conflict`, `test_replay_writes_no_second_post_event`; `test_erp_p7.py` (7): `test_replay_of_divergent_posted_row_reconciles_invoice_status`, `test_replay_of_posted_row_on_posted_invoice_writes_no_second_event`, `test_adapter_level_replay_also_reconciles_invoice_status`, `test_whitespace_only_idempotency_key_is_400`, `test_failed_post_record_is_queryable_by_key`; `test_decision_guards.py`: `test_repeated_decision_conflicts_and_replays`; `test_p0_adversarial.py`: `test_replay_writes_no_second_approval_or_audit_event`, `test_decision_with_whitespace_only_idempotency_key_is_400` | PASS |
| F-12 | Transaction rollback | Correction holds the invoice row `FOR UPDATE`; a failed correction leaves invoice, lines, and audit untouched (validated before any write). Posting failure: transaction rolls back, invoice stays `approved`, failure recorded on a separate committed connection (`record_posting_failure` — recording inside the posting transaction deadlocks, verified 2026-11-22). Lock waits bounded (`lock_timeout` 10 s posting / 5 s recording → 503, not a hang). | `test_sec_financial_adversarial.py`: `test_failed_patch_rolls_back_entirely`; `test_erp_p7.py`: `test_concurrent_posts_different_invoices_both_post_no_deadlock`, `test_concurrent_post_and_decision_same_invoice_no_deadlock`; `test_concurrency.py` (8) + `test_p1_reliability.py` / `test_reliability.py` — see §2 batch 2 | PASS |
| F-13 | Audit integrity | Every state change writes an `audit_events` row in the same transaction; hash chain (`prev_hash`/`hash`, advisory-lock serialised appends); `audit_events` is append-only by DB trigger (`prevent_audit_mutation`, migration `20261114120000`, lines 243–252); `POST /audit/verify` recomputes the chain. Decision + posting events carry decision/posting-time figures (total, currency, limit) so the trail answers "what was approved, for how much, under whose limit". | `test_sec_option_a.py`: `test_audit_chain_intact_after_blocked_attempts`; `test_p0_adversarial.py`: `test_audit_events_cannot_be_updated_by_app_role_and_chain_stays_intact`; `test_audit_events_c06.py` (7) + `test_audit_payload.py` (3) — see §2 batch 2 | PASS |
| F-14 | Cross-tenant isolation | Every query tenant-scoped; 20 tables `FORCE ROW LEVEL SECURITY` (migration `20261115130000`, 20 `force row level security` lines, verified by count); `memberships` policy shows a user only their own rows; the app role has no SELECT on `auth.users` (SECURITY DEFINER `auth_user_by_id` only); cross-user membership lookup only via the narrow SECURITY DEFINER `membership_for_user(user, tenant)` (P6 migration `20261123120000`, EXECUTE revoked from PUBLIC, granted to `ap_invoice_app`; cannot enumerate). | `test_rls.py` (5) + `test_rls_app_role.py` (15); `test_p0_adversarial.py`: `test_cross_tenant_decision_and_detail_are_404`, `test_cross_tenant_approvals_and_audit_invisible_via_app_role`, `test_decision_with_other_tenant_header_is_403`; `test_sec_option_a.py`: `test_cross_tenant_patch_and_rematch_on_approved_invoice_are_404`; `test_erp_posting.py`: `test_post_other_tenants_invoice_is_404`, `test_posting_row_is_invisible_across_tenants`, `test_key_reuse_across_tenants_is_isolated`; `test_sec_financial_adversarial.py`: `test_same_idempotency_key_on_two_exceptions_both_decide` (per-exception keys are not cross-invoice) | PASS |
| F-15 | Matching-tolerance changes cannot silently re-decide money | Tolerances are admin-only (`PUT /settings`, `require_roles("admin")`), range-validated server-side (C-05 fix, present on this tree): pcts 0–1 finite, `amount_tolerance` 0–1,000,000 finite, `confidence_threshold` 0–1; a rejected update leaves all settings unchanged; every change writes a `settings_updated` audit event with the new values. Tolerance changes touch no invoice rows and do not re-run matches. | `test_settings_validation.py` (9): `test_negative_price_tolerance_is_400`, `test_negative_qty_tolerance_is_400`, `test_negative_amount_tolerance_is_400`, `test_price_tolerance_above_one_is_400`, `test_qty_tolerance_above_one_is_400`, `test_amount_tolerance_above_cap_is_400`, `test_non_finite_tolerance_is_rejected_not_500`, `test_boundary_tolerances_are_accepted`, `test_rejected_update_leaves_all_settings_unchanged`; `test_sec_financial_adversarial.py`: `test_settings_put_requires_admin_and_does_not_move_approved_values` | PASS |
| F-16 | No auto-approval path | Verified by code search on this tree: the only transition to `approved` is `decide_exception` approving all open exceptions with no rejection; `matched` invoices have no exceptions to approve; the matcher (`domain/matching.py`) decides match/exception only. No LLM write path (the explainer has no write tools). | Covered by the F-01–F-11 runs above (every approve/post path requires a human decision + approval record; `test_erp_posting.py` `APPROVAL_NOT_FOUND` path via `_verify_approval_still_valid`); P6 §4 re-verified the same conclusion on the parent tree | PASS |
| F-17 | OCR PO-number repair cannot move money improperly | `_repair_ocr_po_number` (`extraction/_parse.py:70`, applied at `:352`, gated `method == "ocr"` only) rewrites exactly `^P0-(\d{4}-\d{4})$` → `PO-\1`, then requires an exact-match PO lookup in-tenant or fails safe to `PO_NOT_FOUND`; original text preserved (`bbox_text=raw_po`, full extraction in `extraction_runs.raw_output`). P6 six-check verdict was PASS with two follow-ups: (F-1) matcher has no vendor-vs-PO check; (F-2) the repaired 0.85 FALLBACK confidence is informational only (`po_number` is not in `_check_confidence`'s required set; `confidence_min` is write-only). Both are founder decisions now (FR-32 / FR-33 on the deliverables register) — no correction made here. | `test_extraction_ocr.py:169` `test_repaired_p0_po_number_clears_when_all_legs_agree` (unit; present on this tree, verified by grep — not re-run in the focused batches, which are integration files; it passed in the Phase 14 full battery on this exact tree: API 479/2/0) | PASS (with F-1/F-2 residuals, §6) |

## §2 — Fresh test evidence (this tree, this review)

Environment: worktree `preflight-sec` with the mandated symlinks (root `.env`,
`apps/api/.venv`, `apps/web/node_modules` from the main checkout), `PYTHONPATH=src`,
`TMPDIR` under the worktree (`_preflight-tmp`), all pytest runs under
`flock ~/workspace/preflight-test-lock`. VM note: a VM replacement had wiped the
PostgreSQL binaries and the `postgres` user before this review started; recovery was
by a sibling agent's apt install already in flight (`postgres` recreated uid 103 /
gid 105, matching the surviving `.pgdata` ownership 103/105 — no `chown` was needed
and none was done; no PactScope cluster was running at check time and its `.pgdata`
was not touched). `bash scripts/db-start.sh` from the main checkout then exited 0,
migrations up to date (8 migrations incl. P6 `20261123120000`, registered in
`scripts/db-migrate.sh:21` and integration `conftest.py:120,139`).

- **Batch 1 — financial/adversarial/terminal/RLS/ERP (log
  `~/workspace/preflight-final-logs/sec/01-focused-financial.log`): 169 passed, 0 failed,
  exit 0, 1264.48 s.** Files: `test_sec_financial_adversarial` (20),
  `test_decision_guards` (20), `test_sec_option_a` (17), `test_p6_security`
  (integration, 3), `test_erp_posting` (11), `test_erp_p7` (7), `test_p0_adversarial`
  (26), `test_concurrency` (8), `test_session_security` (3), `test_security` (9),
  `test_rls` (5), `test_rls_app_role` (15), `test_settings_validation` (9),
  `test_corrections` (6), `test_p6_security` (unit, 3). 298 warnings, all pre-existing
  (incl. one `InsecureKeyLengthWarning`: the *test* JWT secret is 15 bytes — see §6
  item D-4; dev/test-only, hosted guard requires ≥ 32).
- **Batch 2 — audit / reliability / ERP-24% / login-timing (log
  `~/workspace/preflight-final-logs/sec/02-focused-audit-reliability.log`): 48 passed,
  0 failed, exit 0, 352.78 s.** Files: `test_audit_events_c06` (7),
  `test_audit_payload` (3), `test_reliability` (15), `test_p1_reliability` (7),
  `test_erp_24pct` (9), `test_login_timing_n06` (2), `test_erp_adapter_c07` (4),
  `test_pool_starvation_n04` (1). **Fresh-evidence total across both batches: 217
  passed, 0 failed.**
- **Not re-run:** the full API suite (479 passed / 2 skipped on this exact tree in the
  Phase 14 battery, log 06 in `~/workspace/21pct-final-logs/final/`) — per the brief,
  a full run is required only if a focused run reveals a problem or a change touches
  shared code. Neither happened: both focused batches are green and this review made
  **no production code change** (§5). The full-suite result is cited from Phase 14,
  not claimed as fresh evidence from this review.

## §3 — Admin authority: least-privilege proposal (summary)

Full proposal: `ADMIN_LEAST_PRIVILEGE_PROPOSAL.md` (same directory). Verified Admin
powers on this tree — approve any PKR total, reject any exception, upload / correct /
rematch, read / download / export, post, change matching tolerances (admin-only
`PUT /settings`); the one limit that binds Admin is foreign-currency approval, and
the terminal guards + SoD bind Admin exactly like every other role. No Admin
membership exists on hosted; memberships can only be created by SQL (no API endpoint;
`memberships` has no INSERT policy — "The API cannot create them — by design",
migration `20261115130000:39-41`), so deferring Admin provisioning is a process gate,
not a code change.

| Option | What it is | Recommendation |
|---|---|---|
| (A) Retain current scope | Nothing changes; docs state the scope honestly. | Viable steady state for the 2-person pilot **if** the Admin is the founder himself. |
| (B) Narrow scope; separate operational administration from financial approval | New restricted role (e.g. `admin_ops`: settings/read/export/upload/correct/rematch, no decide/post) + financial approval stays with approver (and optionally a capped/limited admin); needs a `CHECK`-constraint migration, route/service changes, seed + template + test updates, and a full-suite re-run. | **Do not build now.** Design is ready in the proposal; build only when a non-founder Admin is needed. |
| (C) Defer new Admin memberships until the founder chooses a policy (FR-38) | No code change; simply do not run the Admin block of `scripts/pilot-users.template.sql` (or any `INSERT … role='admin'`) until FR-38 is decided. Approver (PKR 500,000) + clerk flows keep working; above-limit / foreign-currency invoices have no escalation path until an Admin exists — that is the accepted cost. | **Recommended interim step: adopt (C) now.** |

**Recommendation:** adopt (C) immediately as the interim rule, and expect the founder
to settle FR-38 as (A) for the pilot (Admin = founder only) — or as (B) with named
powers to remove if a non-founder Admin is ever needed. **Interim safety rule (stated
explicitly, as briefed): avoid provisioning Admin memberships until the founder
explicitly decides FR-38.** Do not silently remove permissions from production; do
not create an Admin user. FR-38 wording is quoted verbatim in the proposal (§1).

## §4 — Authentication review (per-issue status on this tree)

Carried forward from P6 (`21PCT_P6_SECURITY.md` §1) and re-verified in code on
`ae0e757` where noted. Status: **fixed / designed / residual / no-fix-needed**.

| # | Issue | Status on this tree | Evidence / note |
|---|---|---|---|
| A-01 | `ap_token` not HttpOnly (JS-readable) | **Designed, not implemented** — architectural migration; founder decision required (FR-16). | `apps/web/lib/api.ts:4-5,43-47` (`document.cookie`, no `HttpOnly`; header: "DEMO-ONLY"); `lib/supabase.ts:51-65` same for the Supabase session cookie. Mitigations verified: no tokens in `localStorage`; membership re-checked per request (`api/deps.py:_load_user`); token carries no role claim (`test_role_claim_in_token_is_ignored`); membership removal 403s a live token immediately; CSP pins `object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'none'`, no `unsafe-eval` in production. E2E pins the current behaviour (`security-headers.spec.ts:78` "not HttpOnly"). Design in §4.1. |
| A-02 | Stub JWT expiry | **Fixed (P6, present on this tree)** — 1 h, not 8 h. | `config.py:118` `jwt_expiry_hours: int = 1` (verified by grep + the P6 unit test `test_stub_token_lifetime_is_one_hour`, in batch 1). Supabase mode: GoTrue 1 h access + rotating refresh, unaffected. |
| A-03 | No JWT revocation list | **Residual, accepted** — window now 1 h. | No revocation store exists in `apps/api/src` (verified by P6; re-confirmed by grep for `revok*` — only sign-out refresh revocation + membership re-check). Building one is server-side session state on the hot auth path: out of scope without a founder decision. Refresh-token revocation on sign-out exists (`lib/auth.tsx:logout`, global scope). |
| A-04 | Client-side-only route protection | **No fix needed — premise wrong.** | No `middleware.ts` exists; every data route requires auth (`get_context` / `require_roles`); API 401s without a valid token. Client redirect is UX, not the boundary. |
| A-05 | Failed sign-out | **No change** — already covered. | `lib/auth.tsx:104-147`: clears token + UI state synchronously before the network call, retries `signOut({scope: "local"})`, finally removes the session cookie directly. |
| A-06 | Timing oracle (O-2) | **Fixed (24% program, re-verified)** | `auth.py:66` `hmac.compare_digest`; dummy hash for unknown emails (`api/auth.py:_DUMMY_PASSWORD_HASH`); `test_login_timing_n06.py` (2 tests) in batch 2. |
| A-07 | Tokens in browser memory/storage | **Subsumed by A-01.** | No `localStorage` token use (grep over `apps/web/lib`, `apps/web/app`); same precondition (XSS in origin) and mitigation as A-01. |
| A-08 | Secure + SameSite cookie attributes | **No change — correct.** | `Secure` on HTTPS only (`api.ts:cookieSecureSuffix`), `SameSite=Lax` on both cookies; API uses Bearer auth, not cookie auth, so no cookie-CSRF surface. Pinned by `cookies-secure` / `cookies-http` unit tests. |
| A-09 | Supabase Auth constraints (JWKS / alg / issuer) | **No change — no gap found.** | `supabase_auth.py`: `alg` allow-listed (HS256 project secret; ES/RS via JWKS — never a JWKS key as HMAC secret, so no confusion); `aud == "authenticated"`, `iss == {SUPABASE_URL}/auth/v1`, `exp`/`sub`/`aud`/`iss` required; unknown `kid` forces one JWKS refetch; JWKS cached 1 h, stale copy reused only on fetch failure (bounded: tokens expire in 1 h anyway). |
| A-10 | Production CSP | **Fixed (O-3, re-verified)** | `apps/web/next.config.ts`: `localhost:8000` and `unsafe-eval` gated behind `NODE_ENV === "development"`; production `connect-src` is `'self' https://payablefix.onrender.com https://*.supabase.co`. Full CSP: `default-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'none'`, `form-action 'self'`, plus `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy` (camera/mic/geolocation off). Residual: `script-src`/`style-src` keep `'unsafe-inline'` (Next.js needs it without a nonce setup) — the CSP pins origins and framing but does not stop XSS by itself; noted in the file header. |
| A-11 | Unauthorized API access (general) | **One narrow hardening (P6 rate-limiter pruning); otherwise no change.** | Every router requires auth; tenant scoping via RLS + `tenant_id`; role gates on every mutation; CORS allow-list from `CORS_ORIGINS` (default localhost only, `config.py:139`), no credentials mode (Bearer auth); login rate-limited 5/60 s per IP **and** per email (`api/auth.py:97,101`). |
| A-12 | S-01 — superuser password literal in tracked scripts | **Documented only — founder decision owed.** | Literal present in `scripts/db-start.sh:8` and `scripts/db-migrate.sh:8` (verified present by P6; value deliberately NOT reproduced here or in any log). Local-only cluster; never printed/logged. |
| A-13 | `X-Forwarded-For` trust for the login rate limit | **Residual, accepted (P6).** | `api/deps.py:client_ip` trusts the first `X-Forwarded-For` value (client-controlled), but the per-email limit (5/60 s) blocks single-account brute force regardless of IP rotation; the per-IP limit is defense-in-depth, not the control. Changing it could break hosted (Render proxy) behaviour — not a safe local fix. |
| A-14 | RateLimiter unbounded growth | **Fixed (P6, present on this tree)** | `api/deps.py:RateLimiter.check` prunes stale keys on every call; limits/429s unchanged. Pinned by unit tests in batch 1. |

### §4.1 — HttpOnly session migration design (FR-16; design only, NOT implemented)

Carried from P6 §2, re-verified against this tree's file layout (no code was written
toward it — an architectural change needs a founder decision, and silently introducing
it would break hosted login):

1. Add a Next.js route handler / middleware that exchanges the Supabase session for
   HttpOnly `Secure; SameSite=Lax` cookies (Supabase SSR `@supabase/ssr`
   `createServerClient`), plus a server-side token-refresh path (middleware `getSession`
   + refresh on expiry).
2. Change `apiFetch` to same-origin calls relying on the cookie (or a BFF route that
   attaches the Bearer token server-side) — the API is on a different origin
   (`payablefix.onrender.com` vs Netlify), so plain cookie auth needs either CORS
   `credentials: true` + `Access-Control-Allow-Credentials` on the API or a Next.js
   rewrite/proxy to the API.
3. Remove the `ap_token` mirror (`lib/supabase.ts:mirrorSessionToApiToken`,
   `lib/api.ts:setToken/getToken`) and the cookie-backed storage adapter; update E2E
   `auth.setup.ts` (storageState currently sets `ap_token` directly) and every test
   that asserts the cookie is JS-readable (`security-headers.spec.ts:78`,
   `cookies-*.test.tsx`, `supabase.test.tsx`).
4. Re-run the full E2E security suite + a manual sign-in / sign-out / refresh / expiry
   pass in both stub and Supabase modes.

**Risks:** cross-origin cookie auth (CORS credentials) is the hard part — getting it
wrong breaks hosted login entirely or silently downgrades to unauthenticated; the stub
provider (local dev/E2E) has no SSR session concept and needs its own equivalent or a
dev-only exception; refresh failures in middleware can log users out on every
navigation. **Founder decision needed:** approve the migration as a separate workstream
with its own E2E verification gate (FR-16). No code in this branch moves toward it.

## §5 — Code changes made by this review

**None.** No production code, migration, test, or configuration was changed. That is
deliberate: every candidate improvement found is either (a) already fixed on this tree,
(b) an architectural change needing a founder decision (HttpOnly migration, JWT
revocation list, Admin narrowing), or (c) a matching-behaviour change needing an eval
re-run (F-1 vendor leg, F-2 repaired-PO signal). Per TDD, no code was written without
a failing test first — and no failing test was needed, because no defect was found
that a code change could fix. Consequently there is no red/green evidence to report,
and none is claimed. The deliverables are documentation only (this file +
`ADMIN_LEAST_PRIVILEGE_PROPOSAL.md`).

## §6 — Residual risks (in priority order)

1. **Admin scope is undecided (FR-38).** One Admin membership holds every power except
   foreign-currency approval. No Admin exists on hosted today, so the risk is latent —
   it materialises the moment the first Admin membership is created. Mitigation: the
   interim rule in §3 (adopt option (C) now; no Admin provisioning until FR-38 is
   decided). Residual until the founder rules.
2. **JS-readable tokens (A-01) + no access-token revocation (A-03).** A successful XSS
   (none found — zero `dangerouslySetInnerHTML` / `innerHTML` / `eval` in the web app;
   React auto-escapes) or a malicious browser extension could read a live token and
   use it for up to 1 h; membership removal / role change take effect on the next
   request, but a copied access token stays usable until expiry. Bounded, not fixed.
3. **CSP keeps `'unsafe-inline'` for scripts/styles** (Next.js without a nonce setup).
   The CSP pins origins/framing but is not a standalone XSS defense. A nonce-based
   CSP is a follow-up, not this change.
4. **Vendor-vs-PO check missing (F-1, FR-32).** The matcher never compares the matched
   PO's `vendor_id` to the invoice's `vendor_id`, which slightly widens the wrong-PO
   conjunction (incl. the OCR repair path). Money risk bounded: all four legs must
   still agree, and no auto-approval exists. Needs an eval re-run; founder decision.
5. **Repaired-PO signal unconsumed (F-2, FR-33).** A repaired-PO clear is
   indistinguishable from a verbatim-PO clear in the match outcome (0.85 FALLBACK is
   informational only). Display/evidence change; founder decision.
6. **No un-approve / re-approval workflow.** A genuinely wrong approved invoice has no
   legitimate correction path (by design, ADR-0008 Option A) — it needs a separately
   specified workflow that explicitly invalidates the prior approval (FR-09). Until
   then, the only honest dispositions are the D-03 policy, won't-fix, or leaving the
   invoice as a guard-test artifact (cf. INV-2026-207, USD 342,694.42, undecidable
   under the current currency policy).
7. **Stale-approval window at posting replay.** A replay of an already-posted draft
   returns the stored draft *without* re-verification (by design — no new financial
   action is taken; `_reconcile_posted_invoice` only completes the local record).
   Correct, but it means a posting whose approval has since become invalid still
   replays as `posted` — the draft already exists, so this is record-keeping, not a
   new posting.
8. **S-01 superuser password literal** (A-12) — founder decision owed; local-only.
9. **`X-Forwarded-For` trust** (A-13) — accepted residual; per-email limit is the control.

## §7 — Discrepancies found (vs prior reports / register)

- **D-1 — FR-38 is missing from this tree's founder register.** The code tree's
  `docs/project/FOUNDER_DECISION_REGISTER.md` has 29 `### FR-` headings and no FR-38;
  FR-38 exists only on the deliverables branch (`work/24pct-final-deliverables` @
  `0e3322a`, line 125 + §2 entry at line 1876). The final-docs integration must carry
  FR-38 into the release register; this review quotes it verbatim in the proposal
  from the deliverables branch. (P13's instruction to "check FR list; if absent, add
  it" was satisfied on the deliverables branch, not on the code tree.)
- **D-2 — P13 gap text on tolerance validation is stale.** `FINAL_REMAINING_GAPS.md`
  (as carried in the P13 worktree) still lists "an admin can set a negative or absurd
  tolerance" as an open risk. On this tree the C-05 validation IS present
  (`api/readonly.py`, pcts 0–1, amount 0–1,000,000, confidence 0–1, all finite-checked)
  and pinned by 9 tests in `test_settings_validation.py` (batch 1, all pass). The gap
  text should be closed/annotated when next touched; the risk itself is fixed.
- **D-3 — Decision `Idempotency-Key` is required but unused (observation, not a
  defect).** `api/exceptions.py:77-84` requires a non-blank `Idempotency-Key` header
  (400 otherwise) but never passes it to `decide_exception`; decision idempotency is
  provided by the prior-approval replay check instead (same decider + decision +
  reason → `replayed: true`; anything else on a decided exception → 409). Harmless:
  retries get the replayed result and no double decision is possible. Recorded here
  so a future cleanup does not "fix" it by removing the requirement without checking
  the clients that send it — and so nobody assumes the key is compared. No change made.
- **D-4 — Test JWT secret length.** Batch 1's warnings include
  `InsecureKeyLengthWarning: The HMAC key is 15 bytes long`. P6 recorded the dev JWT
  secret as 25 bytes; the *test* secret on this tree is 15 bytes. Both are dev/test
  only; the hosted config guard requires ≥ 32 bytes. Substance unchanged; the recorded
  figure should say "test secret 15 bytes" if it is ever cited precisely.
- **D-5 — OCR numbers provenance (carried, not re-litigated).** P12 established that
  the brief's "PO F1 0.8469 / PRICE_ABOVE_PO recall 0.5 → 1.0" figures are the C11E
  pre/post-guard baseline on Candidate A (`docs/ocr/OCR_EVAL_24PCT.md`), not Phase 3
  fresh-run figures. This review does not re-run OCR evals; §1 F-17 records only the
  repair's presence, gating, and pin test on this tree.

## §8 — Security-review scan (HIGH-confidence only)

Researched, not pattern-matched, on this tree:

- **SQL injection:** the five f-string SQL sites are all server-controlled —
  `services/exceptions.py:74` and `services/invoices.py:983,988` interpolate only
  fixed WHERE fragments (user values are `%s` params); `services/invoices.py:1151`
  interpolates a fixed column whitelist; `services/readonly.py:35,40` interpolates a
  table name passed only as a literal (`"vendors"`, `"purchase_orders"`, …) from
  internal callers. No user input reaches a query string. **No finding.**
- **XSS:** zero `dangerouslySetInnerHTML` / `innerHTML` / `eval(` in `apps/web/app`,
  `apps/web/lib`, and `apps/api/src` (the only `exec(` hits are regex `.exec()`).
  React auto-escapes rendered text. **No finding.**
- **Deserialisation / command execution:** no `pickle.loads`, `yaml.load`,
  `os.system`, `shell=True`, `eval(`, `exec(` in `apps/api/src`. **No finding.**
- **Secrets in code:** no hardcoded passwords/keys/API keys found by the P6 + Phase 14
  secret scans (clean on this tree); the only credential literal is S-01 (A-12),
  already documented, value not reproduced. **No new finding.**
- **Auth bypass / IDOR:** every route requires auth; role gates on every mutation;
  tenant scoping via RLS + `tenant_id`; token role claims ignored (server-side
  membership is the authority). Cross-tenant tests pass (F-14). **No finding.**
- **Mass assignment:** correction/patch fields are whitelisted column-by-column
  (`services/invoices.py:1115-1145`); settings fields are an explicit Pydantic model
  with range validation. **No finding.**

**Result: no high-confidence vulnerabilities identified** on this tree. The reportable
items are the governance/auth residuals in §6, not exploitable vulnerabilities.

## §9 — Open items for the coordinator / final integration

1. Batch 2 result (§2) is in: 48 passed / 0 failed — both focused batches are green
   (217 passed total). No full-suite re-run was needed (no problem found, no code
   changed).
2. FR-38 (deliverables branch) must be carried into the release register (§7 D-1).
3. D-2 gap-text closure (tolerance validation) when the gaps doc is next touched.
4. No code change rides with this review; if the coordinator wants the D-3
   decision-key cleanup or any §6 residual engineered, that is a separate workstream
   with its own TDD + full-suite gate — not a silent addition here.
5. Nothing in this review authorises a merge, deploy, hosted action, Admin
   provisioning, or spend. FR-38 remains open until the founder replies in one line.

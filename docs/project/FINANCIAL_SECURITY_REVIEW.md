# Financial security review — PayableFix (FR-40 security-first final completion, Phase 8)

- **Tree reviewed:** `work/preflight-gate-g` @ `60e6e4e`, tree `d5db9edd96dd2ac98ccca7bd9de6e90176ec7b40`
  (verified by `git rev-parse` in the worktree before any work; `main` is `23d622d`, untouched).
- **Worktree / branch:** `~/workspace/ap-invoice-exception-agent-worktrees/fr40-fin`,
  branch `work/fr40-fin` (from `60e6e4e`; this review adds documentation only — no code change).
- **Date:** 2026-11-23. **Reviewer:** FIN workstream (Phase 8 of the FR-40 security-first
  final-completion directive, 2026-11-23 20:28 PKT).
- **Method:** read the code on this exact tree (did not trust prior reports); re-ran the
  targeted financial / adversarial / terminal-state / RLS / ERP / audit / reliability test
  files on this tree under the shared test lock (`flock ~/workspace/fr40-test-lock`);
  applied the `security-review` skill (HIGH-confidence findings only) and
  `verification-before-completion` (no claim without fresh evidence). The §11 preflight
  review (`FINAL_SECURITY_FINANCIAL_REVIEW.md`, on `ae0e757`) was used as a starting
  checklist only — every row below was re-verified in code and by a fresh test run on
  `60e6e4e`.
- **Scope:** the 15 financial safeguards named in the Phase 8 brief, plus the no-silent-
  reopening, matching-tolerance, no-auto-approval, and OCR PO-repair controls carried
  from §11 (17 rows, F-01–F-17). No merge, no deploy, no hosted change, no financial
  action, no live invoice mutation, no customer contact, no real data, $0 spent.

## Verdict (one paragraph)

Every safeguard in §1 **PASS**es on fresh test evidence on this tree: **217 passed /
0 failed** across the two focused batches (§2). The financial model is fail-closed
where it matters: approved invoices are terminal for correction, rematch, and exception
decisions (409 `INVOICE_TERMINAL`, no Admin exception); approval and posting re-verify
total / currency / limit / membership / segregation of duties against *current* state;
there is no auto-approval path anywhere; no negative, NULL, or non-finite total can be
approved or posted; only PKR approves or posts; idempotency and duplicate-post
prevention hold. The one material governance gap is unchanged from §11: the Admin role
itself (see the companion `ADMIN_LEAST_PRIVILEGE_PROPOSAL.md`, FR-38 open). The
database-function correction surface (§3) does not weaken any safeguard below. No
HIGH-confidence vulnerability was found. No production code was changed by this review
(§4). **INV-2026-207 stays open and undecided** (§5).

## §1 — Per-safeguard verification

All safeguards verified in code on `60e6e4e` AND by the fresh focused runs in §2.
"Code" gives the file:line on this tree; "Evidence" names the test file + the number
of tests it contributes to the fresh run (fresh `--collect-only` counts, §2) + the log.
Counts are per file, not per safeguard — a file's tests span several rows, as noted.

| # | Safeguard (brief wording) | Code truth on this tree | Evidence (fresh run, this tree) | Verdict |
|---|---|---|---|---|
| F-01 | Approved invoices terminal for direct corrections | `services/invoices.py:996-1040` — `patch_invoice_fields` locks the row (`repo.get_invoice_with_lines(..., for_update=True)`, `:1021`), then status `posted`/`rejected`/`approved` → 409 `INVOICE_TERMINAL` (`:1036`). Service takes no role: no Admin bypass by design (comment cites ADR-0008 Option A). | `test_sec_option_a.py` (24), `test_p0_adversarial.py` (26), `test_p1_reliability.py` (7); log 02 | PASS |
| F-02 | No Admin bypass to terminal-state rules (rematch + decisions) | Rematch: `services/invoices.py:1234-1262` — same terminal set → 409 `INVOICE_TERMINAL` (`:1260`), incl. admin. Decisions: `services/exceptions.py:199-212` — open exception on an `approved`/`posted` invoice → 409 for every role. | `test_sec_option_a.py` (24), `test_p6_security.py` (3 int. + 3 unit), `test_p0_adversarial.py` (26); log 02 | PASS |
| F-03 | No phantom exception decisions | `services/exceptions.py:199-212` (see F-02). `rejected` invoices NOT covered: deciding their open exceptions is the normal flow (decisions recorded, invoice stays rejected — `:324-353`). | `test_sec_option_a.py` (24); log 02 | PASS |
| F-04 | No silent reopening (rejection is final) | `services/exceptions.py:324-353` — approving remaining exceptions after a rejection records the decisions but must not flip the invoice to `approved` (`rejected_count == 0` required); a posted invoice never flips back. | `test_p0_adversarial.py` (26), `test_erp_24pct.py` (9); logs 02 + 04 | PASS |
| F-05 | Posting-time reauthorization | `services/erp_posting.py:_verify_approval_still_valid` (`:104-227`) re-verifies against current state: approval record exists (`APPROVAL_NOT_FOUND`), no rejected exception (`EXCEPTION_REJECTED`), decider still a member (via SECURITY DEFINER `membership_for_user`, P6-01, `:177`), F1 guards on current total/currency/limit (`:193-227`). | `test_sec_financial_adversarial.py` (20), `test_erp_posting.py` (11); log 02 | PASS |
| F-06 | Controlled 409 responses | Terminal → 409 `INVOICE_TERMINAL`; decided exception re-decided with a different body → 409 `CONFLICT`; same key, different invoice → 409 `IDEMPOTENCY_REPLAY_MISMATCH`; second post with a new key → 409 `CONFLICT`. | `test_sec_option_a.py` (24), `test_decision_guards.py` (20), `test_erp_posting.py` (11); log 02 | PASS |
| F-07 | No negative / NULL / non-finite financial totals | Decision F1 guards (`services/exceptions.py:237-280`): missing / non-finite / ≤ 0 total, NULL/non-finite approver limit, over-limit — all block APPROVE for every role incl. admin (admin exempt from the *limit* only). Correction validation (`services/invoices.py:1051-1096`): header + line amounts finite, non-negative, fit `numeric(18,4)`; currency 1–3 chars; vendor must exist in-tenant; tax rate 0–1. Zero total stays storable; approval of it stays blocked at F1. | `test_decision_guards.py` (20), `test_sec_financial_adversarial.py` (20); log 02 | PASS |
| F-08 | Unsupported currency fails closed | `SUPPORTED_CURRENCY = "PKR"` (`services/exceptions.py:41`); approve + post both refuse NULL/non-PKR with `CURRENCY_NOT_SUPPORTED`; no exchange rate anywhere. Admin cannot approve a foreign-currency invoice (may reject/defer). | `test_decision_guards.py` (20), `test_sec_financial_adversarial.py` (20); log 02 | PASS |
| F-09 | Approval limits | Approver needs an explicitly configured finite limit; total above it → `APPROVAL_LIMIT_EXCEEDED`; admin exempt from the limit only, never from total/currency. Posting re-checks the *decider's current* limit (F-05). | `test_decision_guards.py` (20), `test_erp_posting.py` (11) via F-05; log 02 | PASS |
| F-10 | Segregation of duties | Decide: uploader and last field editor blocked (`services/exceptions.py:217-230`). Post: same two blocks (`services/erp_posting.py:145-160`). Applies to admin too (admin is a different person, not an exemption). | `test_p0_adversarial.py` (26), `test_p6_security.py` (3 int. + 3 unit); log 02 | PASS |
| F-11 | Idempotency | Post: `(tenant_id, idempotency_key)` unique in `erp_postings` (`supabase/migrations/20261114120000_v1_core_schema.sql:224`); replay returns the stored draft, no second draft, no second audit event; divergent stored-`posted` + invoice-still-`approved` state is reconciled in-transaction (`_reconcile_posted_invoice`, `erp_posting.py:354`, P7) with a `reconciled: true` event. Decision: replay of the exact same decision by the same decider returns the stored approval (`replayed: true`); any other body on a decided exception → 409. Blank/whitespace-only keys → 400 on both endpoints (P7 + P10). **Observation (not a defect):** the decision endpoint validates the `Idempotency-Key` header's presence but never passes it to the service — decision idempotency comes from the prior-approval check, not the key. See §6, item D-3. | `test_erp_posting.py` (11), `test_erp_p7.py` (7), `test_decision_guards.py` (20), `test_p0_adversarial.py` (26); log 02 | PASS |
| F-12 | Transaction safety | Correction locks the invoice row `FOR UPDATE` (`repo.get_invoice_with_lines(..., for_update=True)`, `invoices.py:1021`); a failed correction leaves invoice, lines, and audit untouched (validation runs before any write). Decision locks the exception row `FOR UPDATE` (`exceptions.py:164`). Posting failure: transaction rolls back, invoice stays `approved`, failure recorded on a separate committed connection (`record_posting_failure` — recording inside the posting transaction deadlocks, verified 2026-11-22). Lock waits bounded (`lock_timeout` 10 s posting / 5 s recording → 503, not a hang; `erp_posting.py:436`). | `test_sec_financial_adversarial.py` (20), `test_erp_p7.py` (7), `test_concurrency.py` (8), `test_reliability.py` (15), `test_p1_reliability.py` (7); logs 02 + 04 | PASS |
| F-13 | Audit integrity | Every state change writes an `audit_events` row in the same transaction; hash chain (`prev_hash`/`hash`, advisory-lock serialised appends); `audit_events` is append-only by DB trigger (`prevent_audit_mutation`, migration `20261114120000`, lines 243–252); `POST /audit/verify` recomputes the chain. Decision + posting events carry decision/posting-time figures (total, currency, limit) so the trail answers "what was approved, for how much, under whose limit". | `test_sec_option_a.py` (24), `test_p0_adversarial.py` (26), `test_audit_events_c06.py` (7), `test_audit_payload.py` (3); logs 02 + 04 | PASS |
| F-14 | Tenant isolation | Every query tenant-scoped; 20 tables `FORCE ROW LEVEL SECURITY` (migration `20261115130000`, 20 `force row level security` lines, verified by count); `memberships` policy shows a user only their own rows; the app role has no SELECT on `auth.users` (SECURITY DEFINER `auth_user_by_id` only); cross-user membership lookup only via the narrow SECURITY DEFINER `membership_for_user(user, tenant)` (P6 migration `20261123120000`, EXECUTE revoked from PUBLIC, granted to `ap_invoice_app`; cannot enumerate). | `test_rls.py` (5), `test_rls_app_role.py` (15), `test_p0_adversarial.py` (26), `test_sec_option_a.py` (24), `test_erp_posting.py` (11), `test_sec_financial_adversarial.py` (20); log 02 | PASS |
| F-15 | Matching-tolerance changes cannot silently re-decide money | Tolerances are admin-only (`PUT /settings`, `api/readonly.py:137`, `require_roles("admin")`), range-validated server-side (C-05, `api/readonly.py:160+`): pcts 0–1 finite, `amount_tolerance` 0–1,000,000 finite, `confidence_threshold` 0–1; a rejected update leaves all settings unchanged; every change writes a `settings_updated` audit event with the new values. Tolerance changes touch no invoice rows and do not re-run matches. | `test_settings_validation.py` (9), `test_sec_financial_adversarial.py` (20); log 02 | PASS |
| F-16 | No auto-approval path | Verified by code search on this tree: the only transition to `approved` is `decide_exception` approving all open exceptions with no rejection (`services/exceptions.py:280,341`); `matched` invoices have no exceptions to approve; the matcher (`domain/matching.py`) decides match/exception only. No LLM write path (the explainer has no write tools). | Covered by the F-01–F-11 runs above (every approve/post path requires a human decision + approval record; `test_erp_posting.py` `APPROVAL_NOT_FOUND` path via `_verify_approval_still_valid`); log 02 | PASS |
| F-17 | OCR PO-number repair cannot move money improperly | `_repair_ocr_po_number` (`extraction/_parse.py:70`, applied at `:352`, gated `method == "ocr"` only) rewrites exactly `^P0-(\d{4}-\d{4})$` → `PO-\1`, then requires an exact-match PO lookup in-tenant or fails safe to `PO_NOT_FOUND`; original text preserved (`bbox_text=raw_po`, full extraction in `extraction_runs.raw_output`). P6 six-check verdict was PASS with two follow-ups: (F-1) matcher has no vendor-vs-PO check; (F-2) the repaired 0.85 FALLBACK confidence is informational only (`po_number` is not in `_check_confidence`'s required set; `confidence_min` is write-only). Both are founder decisions (FR-32 / FR-33 on the deliverables register) — no correction made here. | `test_extraction_ocr.py:169` `test_repaired_p0_po_number_clears_when_all_legs_agree` (unit; present on this tree, verified by grep — not re-run in the focused batches, which are integration files; it passed in the Gate G full battery on this exact tree: API 501/2/0, log `~/workspace/preflight-final-logs/gate-g2/`) | PASS (with F-1/F-2 residuals, §6) |

## §2 — Fresh test evidence (this tree, this review)

Environment: worktree `fr40-fin` with the mandated symlinks (root `.env`,
`apps/api/.venv`, `apps/web/node_modules` from the main checkout), `PYTHONPATH=src`,
`TMPDIR` under the worktree (`apps/api/../_fr40-tmp`), all pytest runs under
`flock ~/workspace/fr40-test-lock`. The VM replaced itself twice during this review
(§7): each time the PostgreSQL binaries + `postgres` user were wiped and recovered
per `AGENTS.md` (apt reinstall; `postgres` recreated uid 103/gid 105, matching the
surviving `.pgdata` ownership 103:105); `bash scripts/db-start.sh` then exited 0,
migrations up to date (9 migrations incl. P6 `20261123120000` and Gate B
`20261123120001`).

- **Batch 1 — financial/adversarial/terminal/RLS/ERP (log
  `~/workspace/fr40-final-logs/fin/02-focused-financial.log`): 169 passed, 0 failed,
  exit 0, 4337.58 s (1:12:17).** Files and fresh `--collect-only` counts:
  `test_sec_financial_adversarial` (20), `test_decision_guards` (20),
  `test_sec_option_a` (24 — see discrepancy D-FIN-1), `test_p6_security`
  (integration, 3), `test_erp_posting` (11), `test_erp_p7` (7),
  `test_p0_adversarial` (26), `test_concurrency` (8), `test_session_security` (3),
  `test_security` (9), `test_rls` (5), `test_rls_app_role` (15),
  `test_settings_validation` (9), `test_corrections` (6), `test_p6_security`
  (unit, 3). Sum of per-file counts = 169, matching the passed total exactly.
  298 warnings, all pre-existing (incl. one `InsecureKeyLengthWarning`: the *test*
  JWT secret is 15 bytes — see §6 item D-4; dev/test-only, hosted guard requires
  ≥ 32). The run was slow because the shared VM carried heavy sibling load
  (concurrent full-suite pytest runs, Flutter test compiler; load average up to
  ~16); the tests themselves all passed with no retries.
- **Batch 2 — audit / reliability / ERP-24% / login-timing (log
  `~/workspace/fr40-final-logs/fin/04-focused-audit-reliability.log`): 48 passed,
  0 failed, exit 0, 335.75 s.** Files: `test_audit_events_c06` (7),
  `test_audit_payload` (3), `test_reliability` (15), `test_p1_reliability` (7),
  `test_erp_24pct` (9), `test_login_timing_n06` (2), `test_erp_adapter_c07` (4),
  `test_pool_starvation_n04` (1). **Fresh-evidence total across both batches: 217
  passed, 0 failed.**
- **Killed partial run (not evidence):** log
  `~/workspace/fr40-final-logs/fin/03-focused-audit-reliability.log` holds 14 dots
  and no summary — the first batch-2 attempt was killed mid-run by a runtime
  restart (the same restart that wiped PostgreSQL; see §7). It is preserved as a
  record of the interruption and is NOT cited as evidence anywhere; batch 2 was
  re-run from scratch as log 04. The previous FIN worker's log
  `01-focused-financial.log` (19 dots, no summary) was likewise interrupted by a
  restart drain; it is also not cited as evidence — batch 1 above is the fresh,
  complete re-run.
- **Not re-run:** the full API suite (501 passed / 2 skipped / 0 failed on this
  exact tree in the Gate G confirmation battery, `work/preflight-gate-g` @ `60e6e4e`)
  — per the brief, a full run is required only if a focused run reveals a problem
  or a change touches shared code. Neither happened: both focused batches are
  green and this review made **no production code change** (§4). The full-suite
  result is cited from Gate G, not claimed as fresh evidence from this review.
- **Tree-equivalence check:** `git diff ae0e757 60e6e4e -- apps/api/src` is EMPTY —
  the entire API source is byte-identical between the §11 tree (`ae0e757`) and this
  canonical tree. The delta is only the Gate B migration + tests, the Gate C
  monitoring files, and the G-01 monitoring-allowlist fix. Every §11 code finding
  therefore carries over, and every line number above was still re-verified by
  fresh grep on `60e6e4e` (several shifted by a few lines from `ae0e757`).

## §3 — Database-function correction: interaction with the safeguards

Reviewed: migration `20261123120000_decider_membership_lookup.sql`
(`membership_for_user`, P6-01) and migration `20261123120001_membership_lookup_revoke_anon.sql`
(Gate B, G-B1 fix), both applied on this tree; and the FR-40 correction being prepared
on the sibling `work/fr40-hotfix` branch — migration
`20261123120002_auth_user_by_id_revoke_anon.sql` (read as an untracked draft in the
hotfix worktree at review time; not yet committed there, and NOT part of this tree).

### 3.1 `membership_for_user` (20261123120000) — the posting re-check's lookup

- **What it does:** `SECURITY DEFINER`, `stable`, `search_path = public`; returns exactly
  one `(user, tenant)` pair's `(role, approval_limit)`; `EXECUTE` revoked from PUBLIC,
  granted to `ap_invoice_app` only (conditional grant, guarded by role existence).
- **Interaction with the safeguards:** this function is what makes F-05/F-09 work when
  poster ≠ decider. Before it, `_verify_approval_still_valid` read memberships through
  a plain SELECT under the poster's RLS context, which only ever shows the poster's own
  rows — so an admin posting an approver-approved invoice failed with a false 403
  "decider no longer has a membership". The function *restores* the intended check
  (decider still a member, with their current limit) instead of weakening it: it takes
  the pair as arguments, so it cannot enumerate memberships — the caller already knows
  both ids from the approvals row it read under its own RLS context. It returns no
  financial data beyond the decider's role + limit, which the posting check is entitled
  to. **No safeguard is weakened; F-05/F-09 are strengthened by it.** Pinned by
  `test_p6_security.py` (3 integration + 3 unit) in batch 1, all passing.

### 3.2 Per-role EXECUTE revocation (20261123120001) — the G-B1 fix

- **What it does:** revokes `EXECUTE` on `membership_for_user` from `anon` and
  `authenticated` (where those roles exist — hosted Supabase), idempotently; `service_role`
  deliberately NOT revoked (bypasses RLS by design; the function gives it nothing it
  cannot already read); `ap_invoice_app` keeps `EXECUTE`.
- **Interaction with the safeguards:** none adverse. The revocation only removes access
  from roles that never legitimately call the function in the app flow (the only caller
  is the API under `ap_invoice_app`). It closes the unauthenticated oracle that G-B1
  identified (any caller with the published anon key could otherwise invoke the function
  through PostgREST RPC with arbitrary `(user, tenant)` ids and read that pair's role +
  limit). **The revocation narrows the attack surface without touching any financial
  check.** Verified by the Gate B revoke RED→GREEN log on the parent tree; the function
  remains callable by the app role (batch 1's posting tests exercise it, all passing).

### 3.3 FR-40 correction draft (`20261123120002`, hotfix branch, uncommitted)

- **What it does (as drafted):** the exact Gate B pattern applied to `auth_user_by_id`
  (G-B2): revoke `EXECUTE` from `anon` and `authenticated` where they exist; keep
  `ap_invoice_app` + `service_role` + owner; no `SECURITY DEFINER`, `search_path`,
  ownership, or body change (the function is correctly configured — `search_path=auth,
  public` pinned, fully-qualified body, `STABLE`); idempotent.
- **Interaction with the safeguards:** none. `auth_user_by_id` is an auth-time email
  lookup, called only at `api/deps.py:71` on the stub-provider path (when the verified
  token carries no email). With `auth_provider=supabase` — the hosted setting — the
  email comes from the token and the function is never called, so the correction cannot
  affect any hosted login, decision, or posting flow. No financial safeguard (F-01–F-17)
  depends on it: every financial check runs after the request context (user, tenant,
  role, limit) is established. The single failure mode the correction must avoid is
  mis-revocation: if `ap_invoice_app` lost `EXECUTE`, stub-provider login would break
  (all authenticated requests would fail at `_load_user`). The hotfix's own tests
  (`test_fr40_auth_user_by_id.py`, read in draft) pin the app role's continued access,
  the RED→GREEN proacl transition, and idempotent re-application — that is the right
  guard, and it belongs to the hotfix workstream's verification, not this review's.
- **Status note:** at review time the migration is an untracked draft on the hotfix
  branch (plus registration edits to `scripts/db-migrate.sh`, `scripts/migrate-ci.py`,
  `scripts/validate-hosted-supabase.sh`, and integration `conftest.py`). This review
  covers it as *reviewed-from-draft only*; whether it lands, and its final content, is
  the hotfix workstream's and the founder's decision (FR-40 apply-to-hosted is NOT yet
  authorized). Nothing in this review authorises applying it anywhere.

### 3.4 The pre-existing sibling exposure (G-B2) — not a financial-safeguard hole

`auth_user_by_id`'s hosted proacl includes `anon`/`authenticated` today (verified by
Gate B via the Supabase Management API, read-only metadata). It is a known-UUID →
email oracle, not a financial bypass: it returns only `(id, email)` for an exact UUID,
cannot list users, and cannot read or change any invoice, approval, membership, or
audit row. It does not weaken F-01–F-17. It is HIGH-confidence as a grant defect (the
grant itself is the finding; the end-to-end anonymous RPC call was deliberately NOT
executed — no authorization for a live-function invocation through unauthenticated
endpoints — so exploitability is not claimed as demonstrated). The FR-40 correction
(§3.3) is the fix; it is being prepared locally under the founder's FR-40 approval.

## §4 — Code changes made by this review

**None.** No production code, migration, test, or configuration was changed. That is
deliberate: every candidate improvement found is either (a) already fixed on this tree,
(b) an architectural change needing a founder decision (HttpOnly migration, JWT
revocation list, Admin narrowing), or (c) a matching-behaviour change needing an eval
re-run (F-1 vendor leg, F-2 repaired-PO signal). Per TDD, no code was written without
a failing test first — and no failing test was needed, because no defect was found
that a code change could fix. Consequently there is no red/green evidence to report,
and none is claimed. The deliverables are documentation only (this file +
`ADMIN_LEAST_PRIVILEGE_PROPOSAL.md`).

## §5 — INV-2026-207: open and undecided

`INV-2026-207` (USD 342,694.42) stays **open and undecided**, per the brief. It is
undecidable under the current currency policy: it cannot be approved (foreign currency
— F-08 binds every role incl. admin) and it has no legitimate correction path while
approved (F-01), nor any un-approve / re-approval workflow (not yet specified — see
§6 item 6). No live invoice was mutated by this review; no disposition is recommended
here. The honest dispositions remain the D-03 policy, won't-fix, or leaving the invoice
as a guard-test artifact — a founder decision (FR-09), not a review finding.

## §6 — Residual risks (in priority order) and discrepancies found

### Residual risks

1. **Admin scope is undecided (FR-38).** One Admin membership holds every power except
   foreign-currency approval. No Admin exists on hosted today, so the risk is latent —
   it materialises the moment the first Admin membership is created. Mitigation: the
   interim rule in the companion proposal (adopt option (C) now; no Admin provisioning
   until FR-38 is decided). Residual until the founder rules.
2. **JS-readable tokens (A-01) + no access-token revocation (A-03).** A successful XSS
   (none found — zero `dangerouslySetInnerHTML` / `innerHTML` / `eval` in the web app;
   React auto-escapes) or a malicious browser extension could read a live token and
   use it for up to 1 h; membership removal / role change take effect on the next
   request, but a copied access token stays usable until expiry. Bounded, not fixed.
   (Carried from §11 §4; re-verified in code on this tree: `apps/web/lib/api.ts:4-5,43-47`,
   stub JWT 1 h at `config.py:118`.)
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
   then, see §5 (INV-2026-207).
7. **Stale-approval window at posting replay.** A replay of an already-posted draft
   returns the stored draft *without* re-verification (by design — no new financial
   action is taken; `_reconcile_posted_invoice` only completes the local record).
   Correct, but it means a posting whose approval has since become invalid still
   replays as `posted` — the draft already exists, so this is record-keeping, not a
   new posting.
8. **S-01 superuser password literal** — founder decision owed; local-only. (Value
   deliberately NOT reproduced here or in any log.)
9. **`X-Forwarded-For` trust** — accepted residual; per-email login limit is the control.

### Discrepancies found (vs prior reports / register)

- **D-FIN-1 — §11's `test_sec_option_a` count is 17; this tree collects 24.**
  Fresh `--collect-only` on `60e6e4e` shows 24 tests in `test_sec_option_a.py`, and
  the batch-1 per-file counts sum to exactly 169 — the passed total. §11's per-file
  list sums to 162 against its own 169 total, short by exactly 7 (24 − 17). The
  §11 total (169) was right; its per-file annotation for this one file was wrong
  (or the file grew by 7 tests between the §11 run and this tree — but
  `git diff ae0e757 60e6e4e -- <that file>` is empty, so the 24 were present on the
  §11 tree too). This review's counts are the fresh ones.
- **D-FIN-2 — FR-38 is still missing from this tree's founder register.** The code
  tree's `docs/project/FOUNDER_DECISION_REGISTER.md` has 29 `### FR-` headings and no
  FR-38 (verified by grep on `60e6e4e`); FR-38 exists only on the deliverables branch
  (`work/24pct-final-deliverables` @ `0e3322a`) and the final-docs branch
  (`work/preflight-final-docs` @ `134c619`, 40 FR headings, FR-01–FR-40). FR-39 and
  FR-40 are likewise absent from this tree's register. The final-docs integration
  must carry them into the release register; the companion proposal quotes FR-38
  verbatim from the deliverables branch. (Same finding as §11 D-1, still open.)
- **D-FIN-3 — Decision `Idempotency-Key` is required but unused (observation, not a
  defect; carried from §11 D-3, re-verified on this tree).** `api/exceptions.py:77-84`
  requires a non-blank `Idempotency-Key` header (400 otherwise) but the service call
  (`:89-98`) never passes it to `decide_exception`; decision idempotency is provided
  by the prior-approval replay check instead (same decider + decision + reason →
  `replayed: true`; anything else on a decided exception → 409). Harmless: retries
  get the replayed result and no double decision is possible. Recorded here so a
  future cleanup does not "fix" it by removing the requirement without checking the
  clients that send it — and so nobody assumes the key is compared. No change made.
- **D-FIN-4 — Test JWT secret length.** Batch 1's warnings include
  `InsecureKeyLengthWarning: The HMAC key is 15 bytes long`. P6 recorded the dev JWT
  secret as 25 bytes; the *test* secret on this tree is 15 bytes. Both are dev/test
  only; the hosted config guard requires ≥ 32 bytes. Substance unchanged; the recorded
  figure should say "test secret 15 bytes" if it is ever cited precisely. (Carried
  from §11 D-4, re-observed in the fresh log 02 tail.)

## §7 — Environment incidents during this review (for the coordinator's record)

1. **VM replacement #1 (before batch 1):** the `postgres` OS user and PostgreSQL 16
   binaries were wiped; `.pgdata` survived (103:105). Recovery: a sibling agent's
   apt install was already in flight (lock held by PID 829, ~15 min for `apt-get
   update` through the proxy, then install); `postgres` was recreated uid 103/gid
   105, matching `.pgdata`; `db-start.sh` then exited 0. No data was touched.
2. **VM replacement #2 (during batch 2):** a runtime restart killed the first batch-2
   attempt mid-run (log 03: 14 dots, no summary) and wiped PostgreSQL again. Recovery:
   sibling os-intent replay reinstalled the packages and recreated `postgres` uid
   103/gid 105; `db-start.sh` exited 0; batch 2 was re-run from scratch as log 04
   (48 passed). The partial log 03 is preserved, not cited as evidence.
3. **Shared-VM load:** batch 1 took 1:12:17 (vs §11's 21 min) under heavy sibling load
   (concurrent full-suite pytest runs, Flutter test compiler; load average up to
   ~16). No test was retried; all 169 passed on the single run.

## §8 — Security-review scan (HIGH-confidence only)

Researched, not pattern-matched, on this tree (carried from §11 §8, re-verified by
grep on `60e6e4e` — `git diff ae0e757 60e6e4e -- apps/api/src` is empty, so the code
is identical to the §11 tree):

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
  secret scans (clean on this tree); the only credential literal is S-01 (§6 item 8),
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

1. Both focused batches are green on `60e6e4e` (217 passed total). No full-suite
   re-run was needed (no problem found, no code changed).
2. FR-38 (deliverables / final-docs branch) must be carried into the release register
   (§6 D-FIN-2); FR-39/FR-40 likewise.
3. No code change rides with this review; if the coordinator wants the D-FIN-3
   decision-key cleanup or any §6 residual engineered, that is a separate workstream
   with its own TDD + full-suite gate — not a silent addition here.
4. Nothing in this review authorises a merge, deploy, hosted action, Admin
   provisioning, or spend. FR-38 remains open until the founder replies in one line.
5. `INV-2026-207` stays open and undecided (§5).

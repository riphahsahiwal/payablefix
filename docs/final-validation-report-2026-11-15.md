# Final validation report — AP Invoice Exception Agent

**Date:** 2026-11-15, 01:35 PKT
**Scope:** priorities 1–7 from the 2026-11-14 22:29 order — E2E, OCR,
real-world evaluation, security, production readiness, documentation,
final validation.
**Commits (local only, no remote):** `4d8774e` (OCR) → `bb88d02`
(eval) → `2610c0f` (security tests) → `f9519b4` (MCP audit fix) →
`187eef5` (production-readiness docs). Working tree clean.

## The short version

Everything that can be checked on this machine is green. The full test
suite passes (146 API + 30 web), all 18 browser journeys pass, both
evaluation sets pass all their gates, and the production build of the
web app succeeds. The real-world evaluation's hardest number — false
auto-approval, the rate at which a faulty invoice is wrongly cleared
— is **0.0** on both sets.

That does **not** mean the system is production-ready. Nothing is
deployed, no production database exists, the Docker image has never
been built (Docker cannot run on this machine), and there are known
gaps listed below that only a founder decision can close. This report
says exactly what is verified, what is not, and what you need to
decide.

## What passed, with numbers

| Check | Result |
|---|---|
| API tests (`make test-api`) | **146 passed, 1 skipped** (the skip is the real-PaddleOCR test — that engine cannot run on this VM) |
| Web tests (`make test-web`) | **30 passed** |
| Lint (`make lint`: ruff + mypy + eslint) | clean |
| Playwright E2E (`make e2e`) | **18/18** — login, upload-clear, duplicate, exception-approve, reject, audit, errors, accessibility (0 critical) |
| Frozen-set eval (`make eval`, 200 clean synthetic cases) | all gates pass — field F1 1.0, line accuracy 1.0, duplicate recall 1.0, overbilling recall 1.0, false auto-approval 0.0 |
| Real-world eval (`make eval-rw`, 98 hard cases) | all gates pass — field F1 1.0, line accuracy 0.9271, false auto-approval 0.0 |
| Production web build (`pnpm build`) | exits 0 |

The real-world set is the meaningful one. It has 98 cases across 13
kinds of difficulty: compact layouts, 200-DPI scans, 100-DPI poor
scans, upside-down pages, missing fields, deliberate OCR errors,
credit notes, expired contracts, currency mismatches, rounding
differences, zero quantities, partial goods receipts, and
near-duplicates. Six rotated pages fail extraction by design — the
system refuses to guess at an upside-down page and sends it to a
human, which is the correct behaviour. Every faulty case in the set
ends as an exception for review, never as a wrong "clear".

## Bugs this phase found and fixed

Four real bugs, all fixed and covered by tests:

1. **Credit notes parsed as positive invoices.** The parser dropped
   minus signs, so a credit note looked like a normal invoice. The
   matcher already worked on absolute values, so this was a genuine
   false-approval risk. Fixed in the parser; pinned by a test.
2. **OCR split a table row across two lines and lost it.** A row cut
   mid-cell (`MS-PLT ...|71|8500.00|` with the amount on the next
   line) was dropped entirely, which produced wrong
   TOTAL_MISMATCH + TAX_MISMATCH findings. Fixed by re-joining
   trailing-pipe fragments; pinned by tests.
3. **OCR merged the table header's `SKU` cell into the first data
   row**, corrupting it into something the parser skipped as a
   header — another lost line. Fixed by never merging a bare `SKU`
   line; pinned by a test. Together, fixes 2–3 lifted line accuracy
   from 0.8906 to 0.9271.
4. **MCP audit rows broke the tamper-evidence chain.** The MCP server
   hashed its audit rows over the inner payload only, while the API
   hashes the full envelope (the contract in DATABASE.md §4). Any
   MCP read therefore made the verify endpoint report the chain as
   broken. Fixed in the MCP store; the test now verifies with the
   contract formula. This only surfaced in the full-suite run, once
   the new security tests added API-written rows to the same table —
   a reminder that the audit tests must run in the full suite, not
   alone.

Two earlier bugs from the E2E phase (no CORS middleware; stale
exceptions list after corrections) were already fixed in `533303f`.

## What the numbers do not prove

- **Scans are not as reliable as clean PDFs.** Line accuracy on the
  hard set is 0.9271, not 1.0, and overbilling recall on scans is
  0.5833: when OCR misreads a PO number, price faults hide behind
  the PO lookup failure. Every such case fails safe to human review
  — nothing is wrongly cleared — but a human has to do the work.
  About 37% of clean scans need review, mostly for PO misreads.
- **The `PO-` → `P0-` misread has no UI remedy yet.** The correction
  form cannot edit the PO number or line prices, so the most common
  OCR failure path leaves the reviewer with no way to fix it in the
  app. This is the single biggest usability gap.
- **Multiple invoices against one PO are untested.** The eval harness
  checks one invoice at a time, so quantity consumed across invoices
  is not verified.
- **The Docker image has never been built.** Docker cannot start on
  this machine, so the Dockerfile is written and reviewed but
  unproven. The first `docker build` is a deploy-time step.
- **No backup/restore drill has been run** (planned for M4).
- **Manual accessibility pass is still open** (automated axe check
  passes with 0 critical issues).
- **Local-only deviations:** the running system uses a local JWT stub
  and disk file storage. A hosted deployment must use Supabase Auth
  and Supabase Storage instead.

## Production readiness — decided, not deployed

ADR-005 is decided: the public demo runs text-layer extraction only
on the Render free tier (`OCR_ENGINE=text_layer`); scanned documents
go to manual entry. The OCR worker is deferred to a founder decision
on a host with at least 1 GB of memory — measured RapidOCR peak
memory is 652 MB bare, 693 MB inside the app, which exceeds Render's
512 MB free tier. The Dockerfile and Render blueprint (`render.yaml`)
are written; the blueprint applies nothing by itself. Full detail:
`docs/deployment-architecture.md`.

## Decisions needed from you

1. **Hosted Supabase project** — needs your account; the local auth
   stub is dropped on hosted Supabase, which provides `auth.users`.
2. **Production JWT secret** — generate it; it is entered in the
   Render dashboard, never pasted in chat or committed.
3. **Dashboard secrets + blueprint apply** — database URL, Supabase
   URL, CORS origins, then apply `render.yaml`.
4. **OCR worker host** — choose a ≥1 GB free host, or accept
   text-layer-only for the demo indefinitely.
5. **Deploy approval** — nothing is deployed until you approve it.
6. **Phase 0 interviews, M4 backup drill, M5 pilot** — still
   founder-dependent, unchanged from before.

## Environment notes

The VM was replaced mid-validation (~01:06 PKT): PostgreSQL binaries
and the `postgres` user vanished, while the data directory survived.
Recovery was reinstalling PostgreSQL 16.15 and restoring directory
traversal (`chmod 711 /home/hatch`); the steps are recorded in
`AGENTS.md`. The E2E run also needed `make db-reset` first, because
a pytest run leaves the test database in the state where
`db-start.sh` exits 3 (known quirk, also in AGENTS.md).

## How to reproduce

```bash
make lint && make test-api   # 146 passed, 1 skipped
make test-web                # 30 passed
make eval                    # v1 frozen set, all gates pass
make eval-rw                 # real-world set, all gates pass
make e2e                     # 18/18 (run `make db-reset` first if a pytest run preceded it)
cd apps/web && pnpm build    # production build, exits 0
```

Reports: `eval/reports/2026-11-15.md` (v1),
`eval/reports/rw/2026-11-15.md` (real-world). Datasets are generated
and gitignored; regenerate with `make eval` / `make eval-rw`.

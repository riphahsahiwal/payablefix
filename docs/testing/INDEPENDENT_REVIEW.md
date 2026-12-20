# Review the five phases before a synthetic pilot

Use the [pilot handoff checklist](../operations/PILOT_HANDOFF.md) to combine the
five private evidence files. The [participant guide](../validation/TRIAL_HELP.md)
explains practice, feedback and how to report a problem.

Use synthetic data. These steps run locally unless marked as disposable CI. Check the
exact review commit in both CI and Docker smoke. Keep production, hosted permissions,
invitations and financial actions on hold. A successful rehearsal cannot lift those holds.

## 1 Invoice processing

The text reader and scan parser share the same header checks. Test a supplier summary
with a due date above the invoice date, alternate PKR total labels, malformed digits
and conflicting totals. The additional image fixture has a different summary layout.
A missing amount stays blank. A newly supported total label has confidence at most
0.50 and needs review. Preserve the raw page and compare it with the extracted values.

Match rules version 2026.12.20 compares tax rates as decimals. Different labels,
rates or amounts still require review. Nonbreaking spaces and common typographic
dashes count as separators for approximate duplicates only within the existing
vendor, amount, currency and date checks. The case-sensitive exact path is unchanged.

RapidOCR permits one inference per process. A waiting call has five seconds to acquire
the worker before returning a retry or manual-entry error. This limits queue time only.
Recheck peak memory and cold starts for the entire API before considering hosted OCR.
Keep manual review for scans. Run the frozen evaluation and the scan matrix separately.

Check the paired detector inputs in `test_rapid_memory.py` with RapidOCR installed.
The detector keeps resized pixels as bytes and converts one overlapping band at a
time using the installed normalizer. Every channel in every band must match the
original float32 values exactly. Keep the 448 MiB worker limit on every scan,
including the multipage case in seed 8191. Include repeated calls and large scans.

## 2 Sign in and verification

Use `make test-offline` for API unit checks without the database-backed MCP module.
Use disposable CI for the full API suite and browser matrix. On a 320-pixel viewport,
submit a malformed email and an empty password. Focus should move to the relevant
field, with the error attached. These steps must make no login request. A second
submission during authentication must not send another request.

Inspect the API and frontend coverage reports. Invalid percentages and statement
counts fail report validation. The proposed coverage thresholds remain advisory.

## 3 Monitoring and the free budget

Run `make monitor-evidence` to read public GitHub metadata. The command checks the
order, timing and success of the three probe steps. Each request in a scheduled probe
needs its full 60-second allowance before the window closes. HTTP 429 ends the health
probe. Do not send an extra request to fill a missed window. A clean week requires
28 verified windows. The earliest clean time assumes every following window passes.

Copy `scripts/review-budget.example.json` outside Git. Record the remaining bandwidth
in bytes, a reserve for public traffic, a conservative upper bound per full probe
including retries, the number of windows, and the remaining and required build minutes.
Only set billing_blocked to true with independent evidence of no paid fallback.
Run `make check-budget BUDGET="/private/budget.json"`. Unknown values, excess demand
and billing exposure keep optional requests off. The estimate cannot enforce a provider
limit. Review the separate Netlify credits and database allowances before a change.

## 4 Recovery and rollback

1. Supply only the previously authorized ledger filenames, one per line in repository
   order. Run `make check-ledger LEDGER="/private/ledger.txt"`. The command reads the
   CI manifest as text, excludes the local Auth stub and compares all application
   filenames. Unknown names appear only as a count. Never apply the missing list.
   Filenames alone cannot establish actual objects or grants.
2. Run `make backup-readiness EVIDENCE="/private/backup.json"` on non-secret evidence.
   The output selects the newest eligible copy per UTC day or week bucket. Missing
   weeks use Monday dates. It does not schedule, export or delete. Keep the restore
   workspace separate and verify recovery within the 24-hour loss and 48-hour
   restoration objectives. Leave owner key recovery false after temporary-key tests.
3. Check the [recovery build](../operations/RECOVERY_BUILD.md) on the recorded and
   candidate layouts in disposable PostgreSQL 17 CI. Record the commit and trusted
   artifact digest privately. Before any rollout, verify a retained image can start
   with restricted permissions. If access differs, stop. Never restore broad grants
   or use an older application without the financial hold to regain availability.
4. Reconcile actual hosted objects, permissions, identity links, file inventory and
   audit history only with separate authorization. Require a protected independent
   restore before considering a permissions repair. Obtain separate release decisions.

## 5 Pilot and commercial review

Use `make pilot-kit OUT="/private/new-packet"` inside protected storage.
Keep the facilitator documents and closeout file private. Only the participant
folder contains neutral exercises. Use the [review worksheet](../validation/PILOT_REVIEW.md)
for timing, closeout, a two-minute walkthrough, a case study and commercial discussion.
A blank form is not a customer result. Maintain the [validation tracker](../validation/VALIDATION_SCORECARD.md)
with actual interviews and observed sessions only. Do not invite anyone from this review.

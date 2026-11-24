# PayableFix — Validation Reconciliation

**Status: RECONCILIATION ONLY. No files were moved, copied, or
renamed by this document. The validation kit stays where it is, on
branch `docs/validation-kit`, unmerged, by founder decision. This
document records which home wins for each piece of customer
validation material, so that the next person to work on it does not
create a second copy.**

## The question

The founder's master execution prompt proposed a new directory,
`docs/customer-validation/`, with four files. The Phase A assessment
(§12) reviewed that proposal against the validation kit that already
existed on branch `docs/validation-kit` and found that most of the
proposed files already existed. This document is the final
reconciliation of the two, updated with what this commercial-readiness
phase actually created and where it put it.

## Decision: the kit is the single home

**`docs/validation/` (branch `docs/validation-kit`) wins. The
proposed `docs/customer-validation/` directory is NOT created.**

Reasons:

1. The kit already exists, is complete (7 files), and was accepted
   by the founder for research use on 2026-11-18. Creating a
   parallel directory would give the same material two homes, and
   the two would drift — the exact problem the Phase A assessment
   found elsewhere in the repo (three overlapping chronologies,
   five operations documents restating the same live facts).
2. Every document that cites validation material — the
   commercial-readiness dashboard, the Phase A assessment, the
   commercial documents in `docs/commercial/` — already cites
   `docs/validation/` paths. Renaming the directory would break
   those references for no benefit.
3. The master prompt's own instruction was to merge pilot success
   criteria into the existing paid-pilot criteria rather than
   create a fourth home. The same principle applies to the whole
   directory: merge into the existing home, do not create a new one.

## File-by-file reconciliation

| Proposed `docs/customer-validation/` file | Existing kit file | Verdict |
|---|---|---|
| `INTERVIEW_GUIDE.md` | `docs/validation/CUSTOMER_INTERVIEW_GUIDE.md` | **Duplicate — do not create.** The kit's guide covers the 20-minute structure, all three role question sets, the severity table, and the interviewer rules. |
| `USABILITY_TEST_PLAN.md` | `docs/validation/USABILITY_TEST_PLAN.md` | **Duplicate — do not create.** Same filename and purpose; the kit's plan covers clerk tasks C1–C7, approver tasks A1–A6, the observation sheet, and the pass bars. |
| `FEEDBACK_TEMPLATE.md` | *(none — genuinely new)* | **Create — done in this phase, at `docs/commercial/FEEDBACK_TEMPLATE.md`.** See the location note below. |
| `PILOT_SUCCESS_CRITERIA.md` | `docs/validation/PAID_PILOT_CRITERIA.md` + `docs/validation/VALIDATION_SCORECARD.md` | **Overlap — merge, do not create.** The paid-pilot criteria already define the eight evidence questions, the proposed pilot terms, and the success measures; the scorecard already defines the decision framework. A separate file would be a third home for the same thresholds. |

## The FEEDBACK_TEMPLATE location note

The Phase A assessment recommended creating the feedback template
in the kit, as part of `docs/validation/`. This phase created it
instead at `docs/commercial/FEEDBACK_TEMPLATE.md`, alongside the
other eleven commercial documents, because this phase's exclusive
file ownership was `docs/commercial/` and the kit branch
(`docs/validation-kit`) is a separate, unmerged branch that this
phase was instructed not to modify.

That is a temporary location, not a second home. When the founder
decides the fate of the validation kit (dashboard item 5.13 — merge
the kit into `main`, or link it from `main`), the template should
be moved into `docs/validation/FEEDBACK_TEMPLATE.md` as part of
that merge, and the copy in `docs/commercial/` deleted in the same
change. Until then, the template's own header and this document
both state where it belongs, so nobody creates a second copy.

The template is designed to feed the scorecard directly: every
field maps to a scorecard column (the mapping table is in the
template itself). Moving it does not change its content.

## What stays where

| Material | Home | Branch / status |
|---|---|---|
| Interview guide, usability plan, ideal customer profile, outreach drafts, demo script, blank scorecard, paid-pilot criteria | `docs/validation/` (7 files) | Branch `docs/validation-kit`, commit `2f87084`, unmerged by founder decision |
| Value proposition, buyer hypotheses, demo narrative, competitive positioning, qualification checklist, ROI template, paid-pilot scope, procurement/security questionnaire, pricing discovery, onboarding checklist | `docs/commercial/` (10 files) | Branch `docs/commercial-readiness`, this phase |
| Feedback capture form | `docs/commercial/FEEDBACK_TEMPLATE.md` for now; `docs/validation/FEEDBACK_TEMPLATE.md` when the kit merges | This phase; see the location note above |
| Commercial-readiness dashboard (60 items) | `~/workspace/your_files/payablefix-commercial-readiness-dashboard-2026-11-18.md` | Delivered to the founder 2026-11-18; not in the repo |
| Phase A assessment (§12 overlap review) | `docs/completion/project-assessment.md` | Branch `docs/project-assessment`, draft PR #3 |
| Pilot success measures | Inside `docs/validation/PAID_PILOT_CRITERIA.md` ("Success measures") and `docs/validation/VALIDATION_SCORECARD.md` (decision framework) | Branch `docs/validation-kit` — no separate file |

## What was NOT done, and why

- **The kit was not moved or merged.** Merging `docs/validation-kit`
  into `main` is a founder decision (dashboard item 5.13). This
  phase does not merge branches.
- **`docs/customer-validation/` was not created.** See the decision
  above.
- **No kit file was edited.** This phase's ownership was
  `docs/commercial/` only. Corrections to the kit (if any are found
  during interviews) belong to a future change on the kit branch.
- **No prospect data was added to the scorecard.** The scorecard is
  blank and stays blank until real interviews happen.

## Open items for the founder

1. **Merge or link the kit (dashboard item 5.13).** Merge
   `docs/validation-kit` into `main` (and move the feedback
   template into `docs/validation/` at the same time), or leave it
   on its branch and link it from `main` so it is findable. Until
   then, live documents cite branch-only files as if they were on
   `main` — a known drift noted in the Phase A assessment (§12.8).
2. **Merge or link the commercial documents.** `docs/commercial/`
   is on branch `docs/commercial-readiness`, also unmerged. The
   same merge-or-link decision applies.
3. **Confirm the single-home rule going forward.** Any future
   validation document goes into `docs/validation/` (research
   material) or `docs/commercial/` (commercial material), never
   into a third directory. If a document fits both, it goes in the
   one its primary user reads — the interviewer reads
   `docs/validation/`, the founder reads `docs/commercial/`.

## Related documents

- `docs/completion/project-assessment.md` §12 — the original
  overlap review this reconciliation implements (branch
  `docs/project-assessment`, draft PR #3).
- `docs/validation/` — the kit itself (branch
  `docs/validation-kit`).
- `docs/commercial/FEEDBACK_TEMPLATE.md` — the one genuinely new
  document, created in this phase.

# Monitoring schedule-adherence log (B-05)

The 6-hourly monitoring probe (`.github/workflows/monitoring.yml`,
schedule `17 */6 * * *` UTC — slots 00:17, 06:17, 12:17, 18:17 UTC)
is GitHub best-effort: scheduled runs fire late or not at all. Until
adherence is measured, "monitored" is overstated — the pilot can be
down for hours with no alert. This log is the measurement (B-05).
The remedy itself is D-11, founder-owned (PR re-save or Actions
toggle); this log exists so the founder can judge whether the remedy
worked.

## Method

- Source: `gh run list --repo riphahsahiwal/payablefix --workflow
  monitoring.yml --json databaseId,createdAt,conclusion,event`
  (read-only). Only `event: schedule` runs count; `workflow_dispatch`
  runs are manual and excluded.
- A run is assigned to its nearest preceding slot. Delay = `createdAt`
  minus the slot time. A slot with no run assigned to it is **missed**.
- `createdAt` is when GitHub created the run (queue time); it is the
  closest available proxy for the actual start — the runs themselves
  take under a minute (`updatedAt` follows `createdAt` by ~30 s).
- Every covered run so far concluded `success`; the failure mode is
  lateness and absence, not red runs.

## Baseline — retrospective, 2026-11-18 12:17 → 2026-11-22 06:17 UTC (16 slots)

Seeded 2026-11-22 from `gh` data (11 runs listed; the workflow was
enabled 2026-11-18, first manual run 03:19 UTC, first scheduled run
for the 12:17 slot). Slots before 12:17 on 2026-11-18 are excluded:
the workflow may not have been live yet, so they cannot be called
missed.

| Slot (UTC) | Started (UTC) | Delay | Outcome |
|---|---|---|---|
| 2026-11-18 12:17 | 15:42 | +206 min | success |
| 2026-11-18 18:17 | — | — | **MISSED** |
| 2026-11-19 00:17 | 00:25 | +8 min | success |
| 2026-11-19 06:17 | — | — | **MISSED** |
| 2026-11-19 12:17 | 15:47 | +211 min | success |
| 2026-11-19 18:17 | — | — | **MISSED** |
| 2026-11-20 00:17 | 00:39 | +22 min | success |
| 2026-11-20 06:17 | — | — | **MISSED** |
| 2026-11-20 12:17 | 15:29 | +193 min | success |
| 2026-11-20 18:17 | 23:59 | +343 min | success |
| 2026-11-21 00:17 | — | — | **MISSED** |
| 2026-11-21 06:17 | 07:12 | +55 min | success |
| 2026-11-21 12:17 | — | — | **MISSED** |
| 2026-11-21 18:17 | 19:19 | +62 min | success |
| 2026-11-22 00:17 | — | — | **MISSED** |
| 2026-11-22 06:17 | 06:53 | +36 min | success |

**Baseline verdict: 9 of 16 slots covered (56%), 7 missed (44%).
Delays on covered slots: 8–343 min, median 62 min.** The worst gap
between probes was 15h22m (00:25 → 15:47 on 2026-11-19, with the
06:17 slot missed). The 2026-11-20 18:17 slot fired 343 min late and
the following 00:17 slot was missed, leaving 7h13m between probes
overnight. "Monitored every 6 hours" does not describe this
schedule as it actually runs.

## 1-week observation window — 2026-11-22 12:17 → 2026-11-29 12:17 UTC (28 slots)

Started 2026-11-22. Fill in as runs arrive (same method as above).
The window completes 2026-11-29; its verdict — coverage rate,
miss count, delay median/max — is the evidence for judging the
D-11 remedy. If the founder applies a remedy mid-window, note the
date/time here and split the window into before/after.

| Slot (UTC) | Started (UTC) | Delay | Outcome |
|---|---|---|---|
| 2026-11-22 12:17 | — | — | **MISSED** |
| 2026-11-22 18:17 | 19:43 | +86 min | success (run 45062408101) |
| 2026-11-23 00:17 | — | — | **MISSED** |
| 2026-11-23 06:17 | 07:42 | +85 min | success (run 45133053915) |
| 2026-11-23 12:17 | — | — | **MISSED** (GAPS2, 2026-11-23 ~19:06 UTC check: no `schedule` run by then — 409 min elapsed, exceeding the maximum observed lateness of 343 min) |
| 2026-11-23 18:17 | 23:55 | +338 min | success (run 45292929188) |
| 2026-11-24 00:17 | — | — | **MISSED** |
| 2026-11-24 06:17 | 09:57 | +220 min | success (run 45370041104) |
| 2026-11-24 12:17 | — | — | **MISSED** |
| 2026-11-24 18:17 | 22:28 | +251 min | **FAILURE** (run 45501320105 — workflow defect, not an outage; see failure note below) |
| 2026-11-25 00:17 | — | — | **MISSED** (no `schedule` run by the 2026-11-25 ~04:34 UTC check — 257 min elapsed, exceeding the maximum observed *coverage* lateness pattern; the last run remains 45501320105 at 22:28) |

**Interim (Phase 4b, 2026-11-25 ~04:34 UTC, from live `gh run list`):
4 of 11 decided slots covered (36.4%), 7 missed; of the covered slots,
3 succeeded and 1 failed. Delays on covered slots: 85–338 min,
median 220 min, max 338 min.** Worst gap between probes so far in
this window: 16h13m (2026-11-23 07:42 → 23:55). The window completes
2026-11-29 12:17 UTC; verdict still owed. No remedy has been applied
yet (see below); no manual dispatch was fired to "catch up" — the
only out-of-schedule probes were read-only `curl` checks, not
workflow runs. The 2026-11-25 06:17 slot is pending at this check.

**Failure note — run 45501320105 (2026-11-24 18:17 slot, headSha
`f6487d4`, created 22:28:53Z).** The site step passed ("site OK");
the health step failed with `SyntaxError: invalid decimal literal`
at the `20261123120002_auth_user_by_id_revoke_anon.sql` line. Cause
is a workflow defect, not an outage: the step runs
`python3 -c "..."` with double-quoted string literals inside, and
the shell strips those inner quotes before Python ever sees them —
`v1+v2-applied` still parses (names + operators) but a
digit-leading filename does not. The backend was healthy throughout:
a direct read-only probe at ~03:40 UTC the same night returned
`/health` `ok` / `db: up` /
`schema_version: 20261123120002_auth_user_by_id_revoke_anon.sql`
and the bogus-login probe returned 403 FORBIDDEN as configured.
This run is therefore counted as **covered-but-failed** (it ran; the
probe itself was broken), not as a missed slot and not as an outage.
The defect also explains why the local monitoring tests (9/9) never
caught it: they invoke the extracted snippet via subprocess argv,
bypassing the shell entirely. The N-15 change
(`work/final-p4b-ops`) fixes both the allowlist narrowing and the
quoting (heredoc) and adds a shell-fidelity regression test that
executes the shipped step through `bash` itself. Until that change
merges, every scheduled run on `main` will fail the same way at the
health step — the schedule is currently red-by-construction, not
red because the system is down. The founder's GitHub failure mail
for this run is expected and correct behaviour.

## Remedy (D-11 / FR-22) — procedure, not yet applied

Baseline evidence above is preserved as written; nothing in the
baseline or window tables was rewritten for the remedy. The remedy
is a founder step — no code change can fix GitHub best-effort
scheduling (E-07):

- **(b) First (immediate):** GitHub repo → Actions → "Monitoring
  (6-hourly probe)" → "…" → **Disable workflow**, then re-enable
  from the same menu ("Enable workflow"). Alternatively re-save the
  workflow file (a commit touching `.github/workflows/monitoring.yml`
  — the N-15 merge itself re-saves it). Record the date/time the
  toggle (or re-save) was applied here and split the window into
  before/after at that point.
- **(a) If the pattern continues after (b):** re-save the workflow
  via a fresh commit (same effect, different mechanism); record it
  the same way.
- **Post-remedy observation window:** the next **6–12 slots**
  after the remedy is applied, logged in the same table with the
  same method. The remedy is judged on that window's coverage rate
  and delay median/max, not on a single run.
- **Do not "catch up"** by firing the workflow repeatedly (burns
  minutes; a burst of bogus-login probes risks the 5-per-60s login
  rate limit). One manual run replaces one missed slot at most, and
  only to prove the system is up *now* — it does not retroactively
  cover the missed slot.

Remedy status as of 2026-11-25 ~03:40 UTC: **not applied** (founder
step owed). The N-15 workflow fix is a separate code change on
`work/final-p4b-ops` (not merged); it fixes the red runs, not the
missed/late slots.

## How to update this log

```sh
gh run list --repo riphahsahiwal/payablefix --workflow monitoring.yml \
  --limit 50 --json databaseId,createdAt,conclusion,event
```

Assign each `schedule` run to its nearest preceding slot, add the
row, and recompute the coverage rate. Do not backfill slots from
memory — only `gh` data counts.

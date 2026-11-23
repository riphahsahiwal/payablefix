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
| 2026-11-23 18:17 | — | — | _no run yet at the 2026-11-23 ~19:06 UTC check (49 min elapsed — lateness has reached 343 min before, so do not call this missed until the window fills)_ |

**Interim (FR-40 GAPS2, 2026-11-23 ~19:06 UTC): 2 of 5 decided slots
covered (11-22 12:17 missed, 11-22 18:17 +86 min, 11-23 00:17 missed,
11-23 06:17 +85 min, 11-23 12:17 missed); the 11-23 18:17 slot is
still pending. Window completes 2026-11-29; verdict still owed.**
(Rows re-derived from live `gh run list` on this workstream, and
cross-checked against the FR-40 GAPS initial-pass rows on
`work/fr40-gaps` — the first five agree; the 12:17 verdict and the
18:17 pending row are new from this check. The empty window table on
the code line is the §15 discrepancy #13 pattern: the rows lived
only on the deliverables/docs line.)

## How to update this log

```sh
gh run list --repo riphahsahiwal/payablefix --workflow monitoring.yml \
  --limit 50 --json databaseId,createdAt,conclusion,event
```

Assign each `schedule` run to its nearest preceding slot, add the
row, and recompute the coverage rate. Do not backfill slots from
memory — only `gh` data counts.

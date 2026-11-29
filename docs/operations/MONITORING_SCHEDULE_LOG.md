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
- In the baseline every covered run concluded `success`; the failure
  mode was lateness and absence. In the 28-slot window 7 of 14 covered
  slots FAILED (all workflow defects, zero real outages — see the
  failure notes); lateness/absence remains the dominant failure
  (14 missed).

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
| 2026-11-25 06:17 | 08:39 | +142 min | **FAILURE** (run 45578197632 — `SyntaxError: invalid decimal literal`, pre-N-15 workflow; queued at slot time before the N-15 merge reached main 07:44 UTC; backend healthy) |
| 2026-11-25 12:17 | — | — | **MISSED** |
| 2026-11-25 18:17 | 21:43 | +206 min | **FAILURE** (run 45707001301 — stale schema assertion: live `20261125120001_membership_limit_admin.sql` vs asserted `20261123120002…`; backend healthy) |
| 2026-11-26 00:17 | — | — | **MISSED** |
| 2026-11-26 06:17 | 08:23 | +126 min | **FAILURE** (run 45782782836 — stale schema assertion, live `…20001…`) |
| 2026-11-26 12:17 | — | — | **MISSED** |
| 2026-11-26 18:17 | 21:36 | +199 min | **FAILURE** (run 45899269013 — stale schema assertion, live `20261125120002_set_approval_limit_revoke_anon.sql`) |
| 2026-11-27 00:17 | — | — | **MISSED** |
| 2026-11-27 06:17 | 08:38 | +141 min | **FAILURE** (run 45967284481 — stale schema assertion, live `…20002…`) |
| 2026-11-27 12:17 | — | — | **MISSED** (resolved after the interim check: 1,072 min elapsed by the final report, no run) |
| 2026-11-27 18:17 | 21:20 | +183 min | success (run 46069654615) |
| 2026-11-28 00:17 | — | — | **MISSED** |
| 2026-11-28 06:17 | 07:52 | +96 min | success (run 46123194455) |
| 2026-11-28 12:17 | — | — | **MISSED** |
| 2026-11-28 18:17 | 20:07 | +111 min | success (run 46184759529) |
| 2026-11-29 00:17 | — | — | **MISSED** (also the API-outage window 02:40–11:08 PKT: no run exists for this slot) |
| 2026-11-29 06:17 | 07:31 | +75 min | **FAILURE** (run 46238408480 — stale login-page assertion, mode 3; the site step failed, health + auth steps skipped, backend never tested by that run) |

**Interim (2026-11-27 ~17:44 UTC, from live `gh` API data — full verdict in
`~/workspace/release2-exec-logs/b05/B05_VERDICT_2026-11-28.md`):
10 of 20 decided slots covered (50.0%), 10 missed; of the covered slots,
4 succeeded and 6 failed. Delays on covered slots: 85–338 min, median
170.5 min, max 338 min.** Worst gap between probes so far in this window:
16h13m (2026-11-23 07:42 → 23:55). Zero successful probes since 2026-11-24
09:57 UTC. **Interim verdict: FAIL** — coverage down from the 56% baseline,
and the stale schema assertion fails every run deterministically until
`monitoring.yml` is fixed. The window completes 2026-11-29 12:17 UTC; final
28-slot verdict still owed after that. Remedy split recorded: the N-15
re-save reached main 2026-11-25 07:44 UTC (merge `502746b3f`); post-remedy
decided slots are 4 covered / 4 missed with 0 successes — the re-save did
not restore the schedule. No manual dispatch was fired to "catch up" — the
only out-of-schedule probes were read-only `curl` checks, not workflow runs.

**Final verdict (2026-11-29, Task 5) — FAIL.** On the complete 28-slot
window: **14 of 28 slots covered (50.0%), 14 missed; 7 successes + 7
failures.** Delays on covered slots: 75–339 min, median 142 min, max 339
min, min 75 min, mean 161 min. Worst gap between probes 16h13m
(2026-11-23 07:42 → 23:55 UTC). Zero successful probes between
2026-11-24 09:57 UTC and 2026-11-27 21:20 UTC. Failure modes (all
workflow defects, zero real outages): (1) quoting `SyntaxError` — 2 runs,
fixed by heredoc, no recurrence; (2) stale schema assertion — 4 runs,
fixed by the floor, verified by 3 post-fix scheduled successes
(`46069654615`, `46123194455`, `46184759529`); (3) stale login-page
assertion — 1 run (`46238408480`), fix on main (`763a1a8`/`c972d53`),
live page verified to contain the new copy, zero scheduled runs yet on
the fixed workflow. Post-remedy split (remedy = re-save at N-15 merge
`502746b3f`, 2026-11-25 07:44 UTC): before 6 covered / 6 missed (50.0%,
delay median 181 min); after 8 covered / 8 missed (50.0%, delay median
134.5 min) — the remedy changed nothing on coverage. Full evidence:
`~/workspace/release2-exec-logs/b05/B05_EVIDENCE_REPORT_2026-11-29.md`
(raw run list + failed-run logs in the same directory). **N-15 stays
OPEN** until the current workflow produces scheduled successes across a
fresh 6–12 slot observation window (below); the founder decides.

## Fresh post-fix observation window — 2026-11-29 12:17 UTC → (12 slots)

Started 2026-11-29 (Task 15). Same method as above. Slot 1 is the first
scheduled probe on the fixed workflow (`c972d53`); its result belongs
here, not to the historical verdict. A slot is MISSED once elapsed time
exceeds the maximum observed lateness (339 min).

| # | Slot (UTC) | Started (UTC) | Delay | Outcome |
|---|---|---|---|---|
| 1 | 2026-11-29 12:17 | — (none as of 2026-11-29 ~14:52 UTC check; 155 min elapsed) | — | **PENDING** |
| 2 | 2026-11-29 18:17 | — | — | PENDING |
| 3 | 2026-11-30 00:17 | — | — | PENDING |
| 4 | 2026-11-30 06:17 | — | — | PENDING |
| 5 | 2026-11-30 12:17 | — | — | PENDING |
| 6 | 2026-11-30 18:17 | — | — | PENDING |
| 7 | 2026-12-01 00:17 | — | — | PENDING |
| 8 | 2026-12-01 06:17 | — | — | PENDING |
| 9 | 2026-12-01 12:17 | — | — | PENDING |
| 10 | 2026-12-01 18:17 | — | — | PENDING |
| 11 | 2026-12-02 00:17 | — | — | PENDING |
| 12 | 2026-12-02 06:17 | — | — | PENDING |

**Observed so far: 0 of 6 minimum (0 of 12 full).** Earliest the window
could complete: slot 6 starts Nov 30 18:17 UTC; the 6th observation
could land as late as ~Dec 1 00:00 UTC. Slot 12 starts Dec 2 06:17 UTC;
the 12th observation could land as late as ~Dec 2 12:00 UTC. A verdict
on 6 slots is therefore earliest Dec 1; a full 12-slot verdict earliest
Dec 2. Fill in as runs arrive, by the same method. Only `schedule`
runs count; `workflow_dispatch` runs never count.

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

Update 2026-11-27 ~17:44 UTC (B-05 verdict): the re-save remedy (b)
**was effectively applied 2026-11-25 07:44 UTC** when merge `502746b3f`
brought the N-15 workflow change onto main — it was never recorded here
until now, and the window is split at that point (see the interim verdict
above). The Actions disable/re-enable toggle was never applied. The
re-save did not restore the schedule: post-remedy decided slots are
4 covered / 4 missed with 0 successes.

## How to update this log

```sh
gh run list --repo riphahsahiwal/payablefix --workflow monitoring.yml \
  --limit 50 --json databaseId,createdAt,conclusion,event
```

Assign each `schedule` run to its nearest preceding slot, add the
row, and recompute the coverage rate. Do not backfill slots from
memory — only `gh` data counts.

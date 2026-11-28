# FR-01 Hosted Restore Drill — Procedure (Option A)

# ⚠ DO NOT EXECUTE — without the founder's explicit authorization for the named window

**This document is a procedure, not an authorization.** No step in it
has been executed, and no step may be executed until the founder has
given **all six approvals in §1**, each naming the exact backup, the
exact scratch target, and the exact window. An agent that starts this
procedure without them is acting outside its authority. The drill is
**NOT executed by Stream F** — Stream F prepared this procedure; the
founder authorizes it and the operator (founder-named) runs it with
the founder present for the window.

**Status:** prepared 2026-11-28 (Stream F, master completion mission,
branch `work/master-f-backup`). Research basis:
`~/workspace/release2-exec-logs/fr01/FR01_RESTORE_OPTIONS_2026-11-28.md`
(Option A viable at $0 money; Options B/C not viable — do not
substitute them). Runbook:
`docs/operations/BACKUP_RESTORE_RUNBOOK.md` (read it first — this
procedure assumes it). Acceptance bar:
`docs/recovery/RECOVERY_ACCEPTANCE_TESTS.md` AT-R1 (all ten criteria,
no exceptions), AT-R2–R5, AT-S1, AT-T1/T2.

**What closes FR-01:** a hosted restore drill passing **all ten
AT-R1 criteria** on a founder-approved scratch target. Until then,
effective real-data readiness stays 0 whatever the scorecard says,
and the correct status is "backup exists, restore untested (hosted)".

## 1. Founder approvals required — ALL SIX, before ANY step executes

Each approval must be recorded (date, exact wording, channel) in the
drill record before the window opens. A missing approval stops the
drill; it does not get "covered" by another approval.

| # | Approval | Exact content needed |
|---|---|---|
| A1 | **FR-01 authorization reply** | `FR-01: authorize backup + drill, RPO 24h / RTO 48h confirmed, retention 7+4 confirmed` — or the founder's own figures — **plus naming the drill target**. Still unanswered in the register as of 2026-11-28. |
| A2 | **CaseThread pause for a named window** | Explicit approval to pause the CaseThread Supabase project for a named window (date + start/end times, PKT), accepting CaseThread downtime for 2–4 hours. The window must be named in advance; an open-ended pause is not approved. |
| A3 | **Fresh backup + daily schedule install** | Fresh backup (DB + Storage + Auth, same window) as part of the drill, **and** install of the daily 02:00 backup schedule (`scripts/backup-cron.txt` → `scripts/backup-scheduled.sh`) so RPO 24 h / retention 7+4 are actually met going forward. The 2026-11-25 backup is stale and must not be drilled (see §2). |
| A4 | **Temporary Render/Netlify re-point** | Approval to temporarily re-point Render + Netlify at the scratch project for the hosted smoke test (AT-R1 criterion 9), and to re-point back immediately afterwards. |
| A5 | **Drill-time passwords / MFA handling** | Approval of the Auth procedure in `BACKUP_RESTORE_RUNBOOK.md` §7: drill-time passwords for the two pilot users (founder-held), and the approver MFA handling — either (a) drill-time TOTP enrollment for the drill approver identity, or (b) Auth-level sign-in verification with the MFA limitation recorded honestly. |
| A6 | **§6 deviation decision** | Either (i) create the backup-role DSN first (founder-named holder + password manager) and take a true `pg_dump -Fc` backup, so AT-R1 criterion 2 (`pg_restore` succeeds) is executable literally — **recommended** — or (ii) record a formal JSON-load deviation (see runbook §6) with the founder's explicit acceptance, recorded as "AT-R1 passed with deviation D-JSON-1", never as a clean pass. |

**If the founder refuses A2** (no CaseThread pause), the choice is
FR-04 (Supabase Pro $25/mo — spend, blocked by the permanent $0
policy) or defer (FR-01 stays blocked, real-data readiness stays 0).
Do not pursue a paid route, a project deletion, or a second org as a
workaround: the 2-project cap applies across all orgs where the
founder is Owner/Admin; deleting a project to free a slot violates
the standing rule; Pro does not include PITR (Pro + 7-day PITR ≈
$125–130/mo) and is not $0.

## 2. Prerequisites — fresh backup first

**The 2026-11-25 backup is STALE and must not be drilled.** Verified
2026-11-27/28:

| Item | Backup 2026-11-25 03:45 UTC | Live / repo now |
|---|---|---|
| `schema_migrations` | 9 rows | **13 hosted** (14 files in `supabase/migrations/`) |
| `audit_events` | 81 | **82** |
| `revoked_tokens` | 0 rows | **1 row** (Gate 4 logout evidence) |

AT-R1 criterion 3 / AT-R4 (three-way version agreement: restored DB
vs repo vs manifest) fails on the Nov 25 artifact by construction —
a mismatch is a reason to stop, not to proceed. The drill therefore
starts with a **fresh backup** taken in the same window as the drill,
per runbook §3.1, with the backup-role DSN question (A6) settled
first. The daily 02:00 schedule install (A3) is part of the same
prerequisite: only one backup directory exists today, the provisional
RPO of 24 h is already breached in practice (~86 h old at research
time), and retention criterion AT-B2 cannot pass without the schedule
running.

**Pre-drill checklist (all must be true before the window opens):**

- [ ] A1–A6 recorded, with the exact backup dir name (to be created
  in step 0), the scratch project ref (to be created in step 2),
  and the window (date + times, PKT).
- [ ] Backup-role DSN exists (A6 option i) or deviation D-JSON-1 is
  recorded and accepted (A6 option ii).
- [ ] Operator has: Supabase dashboard access (founder's account —
  the agent never signs in as the founder), the backup-role DSN (from
  the password manager, per-step), the Storage service-role key
  (per-step), Render + Netlify dashboard access for the re-point,
  and the repo at the drill commit (`db3fd9a` or the founder-named
  commit — record it).
- [ ] The founder is present / reachable for the whole window (the
  Auth procedure, sign-ins, and the unpause are founder actions).
- [ ] The drill record file is created (see §6) with the approvals,
  the backup name, the target ref (once known), and per-phase timing
  columns — filled in as the drill runs, not reconstructed after.

## 3. The Option A sequence

**Why Option A works at $0 (money):** Supabase grants two free
projects; the founder's org `risrzfmbdfrrwqtxpjsw` holds 2 active
projects (CaseThread + `ap-invoice-pilot`) against that allowance.
Supabase's billing docs: **"Paused projects do not count towards
your free project limit."** Pausing CaseThread frees exactly one
slot in the same org, at $0. A new free project is created in that
org, the drill runs, the scratch project is destroyed, and CaseThread
is unpaused (paused projects are restored from the dashboard; data
is retained while paused). Cost is availability (CaseThread down for
the drill window) and founder time — not money.

**Expected downtime: 2–4 hours elapsed** for the whole window
(provisioning ~15–30 min + restore + Auth procedure + verification +
smoke test + destroy/unpause), most of it human-paced (Auth
procedure, sign-ins, smoke test). The backup itself is tiny (714
rows, 3.9 KB storage at Nov 25 scale), far inside the free 500 MB DB
/ 1 GB storage quotas — data size is not the constraint; human steps
are.

| Step | Action | Verify before proceeding | Owner |
|---|---|---|---|
| 0 | **Fresh backup first.** DB + Storage + Auth from the same window, per runbook §3.1, into `backup-<STAMP>/` with `MANIFEST.txt` + `storage.sha256`. Verify immediately: manifest SHA-256s, storage list, row counts equal live, no credential values in any artifact. Record the exact dir name in the drill record. | Manifest + SHA checks pass; `[tables]` + `[migrations]` match live (13 hosted migrations). | Operator (+ founder for credentials) |
| 1 | **[FOUNDER] Pause CaseThread** in the Supabase dashboard. Verify the slot is free (org shows 1 active project). Record the pause time. | Org project count = 1 active. | Founder |
| 2 | **Create the scratch project** in the same org (`risrzfmbdfrrwqtxpjsw`), same region `ap-southeast-1`, Free plan. Record its ref. | Project exists, Free plan, correct org/region. | Founder / operator |
| 3 | **Provision the scratch target from the repo:** apply the hosted migrations in order (13 at current main), RLS policies, app role (`ap_invoice_app`), functions — the target starts as a clean hosted project shaped like the pilot, then the restore overwrites it with backup content per the drill order. | `schema_migrations` = 13 hosted files; app role exists. | Operator |
| 4 | **Restore in RECOVERY_SPEC §5 order: DB → storage → Auth → RLS/chain verify → smoke test as pilot users → re-point.** DB: `pg_restore` from the `-Fc` dump (A6 option i) — or the JSON-load path under deviation D-JSON-1 (A6 option ii), recorded as such. Re-apply the app-role grants **after** `pg_restore` (runbook §5.3 — provisioning does not survive it). Storage: re-create the `invoice-originals` bucket first (definition + policies are not in the backup — only objects + metadata), then re-upload + SHA-256 verify. Auth: Management API user creation with the **same UUIDs** + drill-time passwords / reset flow (runbook §7). | Per-step verification passes before the next step starts (AT-R3). Auth restored before any sign-in check. | Operator (+ founder for Auth) |
| 5 | **Verify all ten AT-R1 criteria** with per-criterion output (§4). Record wall-clock time per phase (AT-T1 RPO / AT-T2 RTO measurement — the provisional RTO 48 h is replaced by the measured time). | All ten pass, or the drill stops and is recorded as failed with the failing criterion named. | Operator (+ founder for sign-ins) |
| 6 | **AT-R2 (corrupt-backup refusal):** present a backup whose dump SHA does not match its manifest (tampered copy, scratch only). Attempt the restore. It must be refused at the SHA check (before `pg_restore`), fall back to the previous day's backup within retention, and record the corrupt one. The fallback restore then passes AT-R1 1–10. | Refusal before `pg_restore`; fallback passes. | Operator |
| 7 | **AT-R5 (half-restore failure handling):** as an induced check in the window, a half-restored target is dropped and rebuilt, never patched in place. (If step 4 already failed once and was rebuilt, that counts — record it; do not induce a second failure for form's sake.) | Drop + rebuild succeeds; no in-place patching. | Operator |
| 8 | **Temporarily re-point Render + Netlify at the scratch project** (A4) and run the hosted smoke test in full (AT-R1 criterion 9). Re-point back immediately afterwards. | Hosted smoke test passes in full on the scratch target; live services re-pointed back and verified serving the live project. | Founder / operator |
| 9 | **Destroy the scratch project.** Verify it is gone. | Scratch project destroyed; no copy of pilot data remains outside the backup + live project. | Founder / operator |
| 10 | **[FOUNDER] Unpause CaseThread and verify it serves again.** This is a checklist step before the drill is called complete — not an afterthought. | CaseThread serves again (dashboard + a live request). Record the unpause time. | Founder |
| 11 | **Record the result:** date, backup used (exact dir), target ref, restore time per phase, per-criterion pass/fail with output, the full log. Schedule the next drill. | Drill record complete (§6). | Operator |

**Timing log (fill in live):** record a start/end timestamp for
every step above. The RTO measurement is loss confirmation → hosted
smoke test passing (steps 0–8 in drill terms; the loss-confirmation
clock is the drill's step-0 start). The RPO measurement is the loss
window: newest verified backup → loss, with the lost work named.

## 4. The ten AT-R1 criteria (all must pass, no exceptions)

From `docs/recovery/RECOVERY_ACCEPTANCE_TESTS.md` AT-R1, run on the
founder-approved **scratch** target, never the live pilot project,
with the exact backup and target named in the approval before the
restore starts.

| # | Criterion | Pass evidence to record |
|---|---|---|
| 1 | Manifest dump SHA-256 matches the dump on disk | `sha256sum -c` output, 0 mismatches |
| 2 | `pg_restore` succeeds into the scratch target | `pg_restore` exit 0, no `pg_restore: error` lines (or deviation D-JSON-1 recorded + JSON load succeeds — see A6) |
| 3 | `schema_migrations` in the restored DB matches the repo exactly | Restored list = repo `supabase/migrations/` (13 hosted) = manifest `[migrations]` |
| 4 | Per-table row counts match the manifest's `[tables]` section | All 21 tables, counts equal |
| 5 | FORCE RLS on for every public app table (except `schema_migrations`); RLS policy count matches the source | `relforcerowsecurity` 20/20 forced + policy count = source |
| 6 | Every stored file's SHA-256 matches its recorded `file_sha256`; the storage copy matches `storage.sha256` | `sha256sum -c` 0 missing/mismatched; per-invoice file check 0 mismatches |
| 7 | Audit hash chain verifies end to end for every tenant (`verify_chain` / `POST /api/v1/audit/verify`) | `intact=True`, checked = manifest audit count, `first_broken_id=None` |
| 8 | Pilot users sign in and see only their own tenant's data | Both pilot users signed in (drill-time passwords); invoice/exception lists tenant-scoped (§5.7 of the runbook) |
| 9 | Hosted smoke test passes in full | Full smoke-test output on the re-pointed scratch target |
| 10 | Pilot uploads, decisions, and postings made after seeding are present (named records, not "the data looks right") | Named records listed with expected vs actual values. If they are not present, the restore recreated the seed — **fail**, say so plainly, do not re-point the app. |

**Fail examples (any of these fails the drill):** any criterion
fails; any criterion is skipped "to save time"; the app is
re-pointed before all ten pass. AT-R2–R5 and AT-S1 (secrets/config
recovery: the app re-points from repo + secure store, never from a
backup file) are checked in the same window (§3 steps 6–8).

## 5. Risks

| # | Risk | Impact | Mitigation in this procedure |
|---|---|---|---|
| R-01 | **CaseThread is offline for the whole drill window** (2–4 h) | CaseThread serves nothing while paused | Named window (A2); founder accepts the downtime in advance; window is 2–4 h, not open-ended; drill runs in one sitting with the founder present |
| R-02 | **Unpause is a manual step — if forgotten, CaseThread stays down** | Extended outage after a successful drill | Step 10 is a named checklist step before the drill is called complete; the founder is present for the window; the drill record is not closed until the unpause + serve-again verification is recorded |
| R-03 | **Pause/restore reliability** — Supabase restores paused projects from the dashboard; routine, but never exercised on the CaseThread project | Unpause stalls; downtime extends | Fallback: Supabase support / dashboard retry. No data loss is expected (pause retains data). If the unpause stalls, record it, keep CaseThread paused (do not improvise a recovery), and escalate to the founder with the dashboard state |
| R-04 | **Operator error** — the restore runs against the wrong target (live project instead of scratch) | Live pilot data destroyed by the drill itself | Target named in the approval before the restore starts; guards in the runbook (§5.0) and the rehearsal script refuse hosted/live targets; every restore command is read back (target ref + DB name) before execution |
| R-05 | **Free-tier Nano compute limits** — the scratch project runs on free Nano compute (shared CPU, 500 MB RAM) | Slow restore / verification; possible stalls | Data is tiny (714 rows, 3.9 KB storage at Nov 25 scale); provisioning + human steps dominate, not compute. If a step stalls, wait, do not parallelize loads against the same target; record the stall and its duration |
| R-06 | **Free-tier auto-pause** — free projects pause after 7 days idle | Scratch project pauses mid-drill | The scratch project is destroyed the same day, so this does not bite. CaseThread itself is active, so it is not at auto-pause risk |
| R-07 | **No risk to live pilot data from the drill itself** (by design) | — | The restore runs only against the scratch project; the only live operations are the read-only backup (step 0) and the temporary Render/Netlify re-point (step 8), both reversible |
| R-08 | **Auth/MFA gap** — MFA factors, sessions, refresh tokens are not in the backup | Approver sign-in check cannot be verified the same way as the clerk's | Decided in advance (A5): drill-time TOTP enrollment (a) or recorded limitation (b). Never silently treat (b) as (a) |
| R-09 | **Bucket definition gap** — the Storage bucket definition + policies are not in the backup | Objects restored into a wrongly-configured bucket | Step 4 re-creates the bucket from the repo/dashboard definition first and verifies the policy before uploading objects |
| R-10 | **Stale-backup trap** — drilling the Nov 25 backup | Criterion 3 fails; a "pass" on it would be false | Step 0 takes a fresh backup; §2 forbids drilling Nov 25. If the fresh backup's `[migrations]` does not match the repo at drill time, stop |

## 6. Rollback procedure

Rollback is **not** "restore the live project" — the live project is
never touched. Rollback means: stop the drill, leave live alone, and
return every other system to its pre-drill state.

| Situation | Rollback |
|---|---|
| Drill fails at any step (backup, restore, verification, smoke test) | Stop at the failing step. Do **not** re-point the app. Record the failing criterion + log. Destroy the scratch project (if created). Unpause CaseThread (step 10) and verify it serves. The drill is recorded as **failed**, with the reason — a failed drill is evidence, not a reason to retry blindly. A retry is a new drill, with a new approval naming the new window. |
| Restore fails part-way (half-restored target) | Drop the scratch target, re-create it, restore again from the same backup (AT-R5). **Two failures → escalate to the founder with the log; do not attempt a third.** |
| Corrupt backup discovered (SHA mismatch) | Refuse it before `pg_restore` (AT-R2). Fall back to the previous day's backup within retention. Record the corrupt one. If no fallback exists within retention, stop the drill and escalate — do not proceed with an unverified backup. |
| Re-point fails / smoke test fails on the scratch target | Re-point Render + Netlify back to the live project immediately and verify the live services serve. Do not debug the scratch target as if it were live. Record the failure; the drill fails criterion 9. |
| Unpause stalls (CaseThread does not come back) | Do not delete or recreate anything. Retry from the dashboard; if it still stalls, escalate to Supabase support with the dashboard state, keep the founder informed, and record every attempt with timestamps. CaseThread stays paused until it verifiably serves again — that is the outage, recorded honestly. |
| Founder withdraws approval mid-window | Stop immediately at the current step boundary. Destroy the scratch project, unpause CaseThread, verify it serves, record the withdrawal and the state at stop time. |

**After any rollback:** the drill record states what was rolled back,
what the live state is (verified, not assumed), and what remains
owed before a retry. Nothing is deleted from the live project, the
backup store, or the logs as part of a rollback.

## 7. Evidence to record (the drill record)

Create the drill record **before** the window opens and fill it in
live. Location: `~/workspace/release2-exec-logs/master-mission/`
(or the founder-named evidence dir) — never in chat, never in the
repo (the record may contain project refs and timing, but **no
credential values, no drill-time passwords, no reset links**).

- Approvals A1–A6 (date, exact wording, channel).
- Date, backup used (exact dir + manifest SHA-256), target ref,
  repo commit, window (start/end, PKT).
- Per-phase wall-clock times (steps 0–11).
- Per-criterion pass/fail (AT-R1 1–10) with output; AT-R2, AT-R3,
  AT-R4, AT-R5, AT-S1, AT-T1 (RPO), AT-T2 (RTO) outcomes.
- The deviation decision (A6): DSN creation (holder, password-manager
  location — name only) or deviation D-JSON-1 (reason + founder
  acceptance).
- The Auth/MFA handling (A5): option (a) enrollment (factor
  destroyed with the scratch target) or option (b) recorded
  limitation.
- The full log, the scratch target's destruction (timestamp +
  verification), and the CaseThread unpause + serve-again
  verification (timestamp).
- RPO/RTO: measured values replacing the provisional 24 h / 48 h,
  with the lost work named (if any) — the numbers are reported
  against the founder-set targets; if they miss, the targets or the
  schedule change, not the numbers.

## 8. What this procedure does NOT do

It does not close FR-01 (only a passed drill does), does not weaken
any criterion, does not authorize a pause, a backup, a project
creation, a re-point, or any spend. It does not recommend deleting
anything. It does not substitute Option B (second database inside
the live project — structurally cannot satisfy criteria 6, 8, 9)
or Option C (local restore + hosted read-only checks — already done
9/9, and cannot satisfy criteria 8 and 9) for the drill. Execution
needs the six founder approvals in §1, each named in advance, and a
fresh backup first.

## Appendix — decision tree (one page)

```
FR-01 drill wanted?
├── Founder gives A1–A6 (named window, named target, fresh backup, DSN-or-deviation, Auth/MFA)?
│   ├── NO → FR-01 stays blocked. Choice: FR-04 (Pro $25/mo — spend, blocked by $0 policy)
│   │         or defer (real-data readiness stays 0). Do NOT improvise a cheaper drill.
│   └── YES → Step 0: fresh backup (verify it) → Step 1: founder pauses CaseThread
│             → Step 2: create scratch project (same org/region, Free)
│             → Step 3: provision from repo (13 migrations, RLS, app role)
│             → Step 4: restore DB → storage → Auth → verify (each step gates the next)
│             → Step 5: all ten AT-R1 criteria? 
│             │     ├── NO → record failure, destroy scratch, unpause CaseThread, stop.
│             │     └── YES → Step 6: AT-R2 corrupt-backup refusal → Step 7: AT-R5 rebuild
│             │               → Step 8: re-point + hosted smoke test → re-point back
│             │               → Step 9: destroy scratch → Step 10: founder unpauses CaseThread,
│             │                 verifies it serves → Step 11: record everything.
│             │               FR-01 CLOSES. RPO/RTO become measured values.
└── Any step fails twice, or unpause stalls → rollback (§6), escalate with the log.
```

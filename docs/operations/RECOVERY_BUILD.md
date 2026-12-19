# PayableFix recovery build and permission checks

**Review only · 19 December 2026.** Keep the pilot closed. A passing workflow gives no authority to change a hosted database, publish an image, deploy a service, invite anyone or reopen access.

## What the fallback does

Build the explicit `recovery` target of `apps/api/Dockerfile` from the reviewed commit with `make recovery-build`. The final default stage remains `production`. Both use the locked API dependencies. The recovery entry point runs with the same non-root user and forces ASGI startup checks. Never override the entry point to launch the ordinary application.

The recovery server mounts only health, current session and logout. It requires hosted mode, Supabase authentication, mock ERP, disabled AI and the financial hold. It checks the actual database identity and ledger permissions. It refuses an administrator connection. It can revoke a session and record logout. It cannot serve invoice lists, accept documents, invite users, approve, reject, post or replay a posting. Use it for containment only.

This image cannot revoke database privileges or protect an independent Data API endpoint. A service with excessive ledger permissions must fail startup. Do not weaken the check to regain availability. Keep access closed while the owner reviews database containment.

## Permissions review

The standalone psql file `scripts/db-release-permissions.sql` covers a PostgreSQL 17 database with the 14-file pre-trial or 21-file trial schema and hosted-style Auth. Its first step validates the full ledger and selected schema, role, trigger, ownership and RLS conditions. A maximum filename cannot establish compatibility. Compare the actual definitions and private file controls independently.

The script includes the existing permissions policy in one transaction. It performs no migration tracking, role creation or password changes. It restricts the audit identity sequence and verifies table, column, sequence and function privileges, including MAINTAIN. It leaves other objects, Auth, Storage and default privileges alone. Recheck permissions whenever objects are added or restored.

The default path **temporarily changes grants inside a transaction and rolls back**. It can take locks. It is unsuitable for a read-only review. CI supplies both the database name and the approved file count to exercise commit on its disposable service. A missing or wrong schema confirmation must abort. The count selects the full filename list checked under lock. Two projects can share a database name and schema. Independently verify the provider project, endpoint and operator before connecting. Never use the local database bootstrap or the historical hosted validator as a permissions repair tool. Neither the script nor this document authorizes a hosted run.

## Prepare a protected copy

Use the [encrypted recovery rehearsal](ENCRYPTED_RECOVERY.md) to verify
the owner can recover a synthetic sample independently. An encrypted
file alone leaves source exports and temporary restore space unprotected.
Check the destination and working storage separately.

Start with a private copy of `scripts/backup-readiness.example.json`. Use
only booleans, UTC timestamps and byte counts. Mark unknown checks false
and unknown sizes null. Never enter credentials, storage paths or identity
details. Run `make backup-readiness EVIDENCE="<private-file>"`. This reads
evidence only. Exit 0 means the supplied checks pass, 1 means unresolved
conditions and 2 means invalid evidence. It never authorizes an operation.

For planning, `capacity_bytes` is the total usable budget dedicated to the
set, including space occupied by its retained generations. The conservative
estimate reserves 12 complete generations (seven daily, four weekly and one
incoming) plus `restore_workspace_bytes`. Measure the largest full set to
estimate `generation_bytes`. Confirm real capacity and transfer quotas.

For each generation record `utc`, `verified` and `protected`. Use a single
record per recovery point. Count separate UTC dates and earlier ISO weeks.
An old, unverified or unprotected copy cannot satisfy the 24-hour target.
The optional restore record requires `source_utc`, `loss_utc`, `completed_utc`
and the booleans `isolated`, `identities`, `private_files`, `database`,
`audit`, `permissions` and `mfa`. Verify the source point and compare
measured loss and restore intervals to 24 and 48 hours. Supply only evidence
from an approved isolated rehearsal. The CI archive inventory test checks
every synthetic table data entry and the audit sequence before restoring.

Keep hosted operations paused until the owner approves the operator, destination, access method, cost and capture window. Follow the [backup runbook](BACKUP_RESTORE_RUNBOOK.md) for the inventory. The local scheduling scripts do not export hosted Auth or private bucket contents.

1. Use an owner-controlled encrypted volume outside Git and cloud sync. Keep the key separately. Coordinate one consistent capture across the database, identities and private files. Independently reconcile row counts, the full ledger, memberships, audit heads and every bucket key against the source. Stop if anything changed during capture or the source inventory is uncertain.
2. Put the PostgreSQL custom archive in `database.dump`, the protected identity recovery export in `identities.export` and the bucket files in `originals/<tenant UUID>/<invoice UUID>/<SHA-256>.<extension>`. Use the original keys. Keep all other evidence outside this directory. The tool expects at least one original and rejects unknown layouts. Investigate exceptions without renaming or dropping files to force a pass.
3. Close all writers. On a trusted machine with Python 3.12, run `python scripts/verify_backup_set.py "<protected-source>" --fingerprint`. Keep the resulting digest in an independent protected record. For an independently stored copy, run `python scripts/verify_backup_set.py "<protected-copy>" --expected "<recorded-digest>"`. Always use the first trusted value. Preserve the source if either check fails.
4. This tool validates file names, original hashes, the archive signature, nonempty files and copy integrity. It treats the identity export as opaque. It cannot verify encryption, recoverability, completeness or the validity of the identities. Confirm each separately. Never place a backup, identity export, key or original in CI, logs or chat.
5. Require a separate, approved, isolated restore. Check identities and membership links, every row and original, revocations, audit continuity, tenant boundaries, ledger, policies and grants before any hosted repair. Record the measured recovery time and loss window. Retain the last verified copy during any failure.

## Verification on disposable CI

1. Run the manually dispatched CI and Docker workflows at the same revision. CI exercises the full API tests on PostgreSQL 16 and 17. Docker also tests the default production build.
2. Docker creates isolated PostgreSQL 17 fixtures for 14 and 21 files with synthetic identities, no local password stub and direct platform grants. It tests failed checks, rollback, repeat application and tenant isolation. A privileged connection must fail startup.
3. Check the real HTTP responses under synthetic administrator and approver sessions. Verify MFA and revocation, denied financial requests and retries, blocked uploads, unchanged financial state and exactly one logout audit event per session.
4. On the 14-file service, keep the same recovery container running across a rolled-back trial upgrade and a committed disposable upgrade. Recheck the existing session, revoked token and audit records. Recheck the 21-file contract independently.
5. Each PostgreSQL 17 job captures a custom public-schema archive, two synthetic identity mappings and two synthetic originals. It verifies the copy and restores to a new database on the disposable service. It checks platform default grants, rehearses rollback and repairs access. It compares every application row, migration entry, policy, audit sequence, original and identity, checks both audit chains and verifies tenant isolation. It discards the copy and rechecks the source. These fixtures do not exercise hosted Auth, Storage or key recovery.
6. Run `make test-backup-set` for offline corruption and target checks. Record the reviewed commit and image IDs. The runners dispose of the images. They never push to a registry. A changed commit requires both workflows again. A rebuilt image needs its own verification before use.

On a blank PostgreSQL 17 target the public schema already exists. The CI drill filters the restore to objects inside that schema and requires a match. Recreating the schema would conflict with the target. Dropping it would lose the defaults the drill needs to test.

## Owner decision before any rollout

* Record the exact schema, web and API revisions, configuration and retained artifact availability. A historical production build without the financial hold is ineligible for reopening.
* Require approved recovery evidence for database, identities and private files. Verify an isolated restore, a compatible rollback artifact, the $0 budget and an independent alert path. No destructive rehearsal on a shared target.
* If a future database transaction fails, abort it and recheck privileges and the complete ledger. If the commit outcome is uncertain, reconcile before doing anything else. Never reset the database, replay a whole list or reinstate excessive grants.
* After a committed change, preserve the corrected permissions and audit history. Use a compatible, separately approved recovery artifact or a forward fix. Application rollback leaves database changes in place.
* Keep traffic closed during containment. Require a new owner decision before switching versions or reopening. Verify sessions, tenant isolation, files, the audit chain, denied actions and independent monitoring before admitting invited synthetic users.

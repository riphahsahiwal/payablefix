# PayableFix recovery build and permission checks

**Review only · 19 December 2026.** Keep the pilot closed. A passing workflow gives no authority to change a hosted database, publish an image, deploy a service, invite anyone or reopen access.

## What the fallback does

Build the explicit `recovery` target of `apps/api/Dockerfile` from the reviewed commit with `make recovery-build`. The final default stage remains `production`. Both use the locked API dependencies. The recovery entry point runs with the same non-root user and forces ASGI startup checks. Never override the entry point to launch the ordinary application.

The recovery server mounts only health, current session and logout. It requires hosted mode, Supabase authentication, mock ERP, disabled AI and the financial hold. It checks the actual database identity and ledger permissions. It refuses an administrator connection. It can revoke a session and record logout. It cannot serve invoice lists, accept documents, invite users, approve, reject, post or replay a posting. Use it for containment only.

This image cannot revoke database privileges or protect an independent Data API endpoint. A service with excessive ledger permissions must fail startup. Do not weaken the check to regain availability. Keep access closed while the owner reviews database containment.

## Permissions review

The standalone psql file `scripts/db-release-permissions.sql` covers a PostgreSQL 17 database with the 14-file pre-trial or 21-file trial schema and hosted-style Auth. Its first step validates the full ledger and selected schema, role, trigger, ownership and RLS conditions. A maximum filename cannot establish compatibility. Compare the actual definitions and private file controls independently.

The script includes the existing permissions policy in one transaction. It performs no migration tracking, role creation or password changes. It restricts the audit identity sequence and verifies table, column, sequence and function privileges, including MAINTAIN. It leaves other objects, Auth, Storage and default privileges alone. Recheck permissions whenever objects are added or restored.

The default path **temporarily changes grants inside a transaction and rolls back**. It can take locks. It is unsuitable for a read-only review. CI alone supplies a matching database confirmation to exercise commit on its disposable service. An error or wrong confirmation must abort. Never use the local database bootstrap or the historical hosted validator as a permissions repair tool. Neither the script nor this document authorizes a hosted run.

## Verification on disposable CI

1. Run the manually dispatched CI and Docker workflows at the same revision. CI exercises the full API tests on PostgreSQL 16 and 17. Docker also tests the default production build.
2. Docker creates isolated PostgreSQL 17 fixtures for 14 and 21 files with synthetic identities, no local password stub and direct platform grants. It tests failed checks, rollback, repeat application and tenant isolation. A privileged connection must fail startup.
3. Check the real HTTP responses under synthetic administrator and approver sessions. Verify MFA and revocation, denied financial requests and retries, blocked uploads, unchanged financial state and exactly one logout audit event per session.
4. On the 14-file service, keep the same recovery container running across a rolled-back trial upgrade and a committed disposable upgrade. Recheck the existing session, revoked token and audit records. Recheck the 21-file contract independently.
5. Record the reviewed commit and image IDs. The runners dispose of the images. They never push to a registry. A changed commit requires both workflows again. A rebuilt image needs its own verification before use.

## Owner decision before any rollout

* Record the exact schema, web and API revisions, configuration and retained artifact availability. A historical production build without the financial hold is ineligible for reopening.
* Require approved recovery evidence for database, identities and private files. Verify an isolated restore, a compatible rollback artifact, the $0 budget and an independent alert path. No destructive rehearsal on a shared target.
* If a future database transaction fails, abort it and recheck privileges and the complete ledger. If the commit outcome is uncertain, reconcile before doing anything else. Never reset the database, replay a whole list or reinstate excessive grants.
* After a committed change, preserve the corrected permissions and audit history. Use a compatible, separately approved recovery artifact or a forward fix. Application rollback leaves database changes in place.
* Keep traffic closed during containment. Require a new owner decision before switching versions or reopening. Verify sessions, tenant isolation, files, the audit chain, denied actions and independent monitoring before admitting invited synthetic users.

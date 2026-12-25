# Review a synthetic pilot release

## Measure the three-person trial

On a manual CI run, both disposable database jobs repeat the concurrent
review test. Each of the three synthetic reviewers reads five PDFs, attempts
cross-workspace access and submits feedback. The log records the median
and slowest elapsed times in milliseconds for 15 authorized reads and three
submissions. Timings exclude account setup and include the in-process HTTP
client, application and database. Test assertions still check isolation,
feedback and logout. A separate public login and health sample measures
network latency. Neither measurement covers live authenticated load.

## Release authorization

The Linux scan job uses two glibc arenas, a fixed 128 KiB mapping and trim
threshold and one OpenBLAS thread for both evaluation steps. These
[allocator settings](https://sourceware.org/glibc/manual/latest/html_node/Memory-Allocation-Tunables.html)
must be present before the Python worker starts. They limit retention of
temporary buffers. Peak RSS still includes the whole worker. Keep the
448 MiB ceiling, existing seeds, accuracy checks and recapture tests.
The demo continues to use manual handling for scans.

Keep this review separate from authorization. Do not send invitations, capture
a hosted backup, change a database or publish either service from this checklist.
Use the [participant and support guide](../validation/TRIAL_HELP.md) for practice.

## Review one candidate

1. Record the exact commit and compare it with the current default branch. Check
   that automatic publishing is locked. Inspect both release workflows on that
   same commit. Rerun both if the branch changes. A deployed version can differ
   from the candidate even when all tests pass.
2. Verify lint, types, API tests on PostgreSQL 16 and 17, secret and dependency
   checks, all browser journeys and both Docker recovery layouts. The concurrency
   test exercises three separate synthetic tenants in the same API process. It
   checks all five PDFs, denial across tenants, feedback isolation and logout.
   It measures neither internet latency nor the capacity of a hosted service.
3. Keep manual handling for scans on the constrained service. Compare both
   recognition engines, every stored seed, the 448 MiB worker ceiling and
   separate recaptures. Do not reduce confidence thresholds to clear exceptions.
4. Review the [monitoring](MONITORING.md) and [recovery](RECOVERY_BUILD.md)
   evidence below. An unverified step is a reason to hold. A timeout while
   checking a job leaves unchecked windows unverified. The newest windows
   are checked first. Do not issue extra requests to the site to fill a gap.

## Temporary dependency pin for the review build

The monitoring exception ended with PR 19. Pillow has no released fix for
[CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) at
review time. The candidate builds the [maintainers’ fix](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08)
from a source archive. The lockfile pins its SHA-256 digest. This is a
development snapshot. The version string alone cannot identify the patch.
Review the source pin and audit before any rollout. Use released wheels once
a fixed release is verified, updating the lock and the audit checks together.

Linux builds need a C compiler, JPEG, zlib and FreeType development headers.
Use the Docker build or a prepared build environment. Windows development
also needs compatible native build tools. The runtime image excludes the
compiler. CI checks installed packages against OSV, rejects missing or skipped
entries and audits the web lockfile including development tools.

## Assemble the private evidence folder

Use one local folder outside Git and cloud sync. The five files contain
status, counts, and filenames only. Do not include keys, tokens, connection
strings, contacts, records or paths to real backups.

| File | How to prepare it |
| --- | --- |
| `ledger.txt` | Use an authorized filename-only ledger in application order, one per line. Omit the development Auth stub. |
| `backup.json` | Copy [the backup template](../../scripts/backup-readiness.example.json). Supply verified protected copies and isolated restore outcomes only. Keep temporary-key practice out. |
| `budget.json` | Copy [the cost template](../../scripts/review-budget.example.json). Confirm a hard limit on charges independently. Include traffic reserve, bytes per complete probe and remaining build minutes. |
| `capacity.json` | Copy [the capacity template](../../scripts/launch-capacity.example.json). Report owner-only access to both the folder and files. Check independent storage, encryption before transfer, separate key custody, restore target and database allowance. |
| `monitor.json` | Save the JSON output of `make monitor-evidence`. This reads GitHub metadata. Keep alerts in the file even if the command exits with a hold. |

Use whole bytes and minutes. Round available credits down and required credits
up. Leave unknown quantities as `null`. Use remaining allowances for the same
planning period as demand. Reserve at least twelve generations of archive space
for seven daily, four weekly and one incoming copy. Check protected restoration
space independently. The backup template also checks the combined space.
Count each byte only once when two paths use the same storage.

Run `make launch-review INPUTS="/private/evidence"` from the repository. Exit
code 2 means the inputs are missing or invalid. Code 1 lists unresolved checks.
Code 0 means the supplied inventory passed. The result always leaves release
authority with the owner. The tool does not authenticate evidence, query hosts,
modify permissions, restore data or authorize an action. Refresh the monitor
report after each six-hour window closes and recheck the other evidence before
any decision.

## Before a future approved release

- Confirm independent key recovery, the protected backup of data, identities
  and private files, a timed isolated restore and a retained rollback image.
  Verify hosted objects and privileges with separate authorization. A ledger
  comparison alone cannot prove them. Never reverse a permission fix by
  restoring broad access.
- Review every blocker with the owner. Obtain separate decisions for changes
  to the database, merge, API release and frontend publication. Respect the
  provider locks. Check CI again on the merged commit before publication.
- After an approved rollout, verify the actual API and frontend versions,
  session expiry and logout, workspace isolation, file privacy, the financial
  hold and rejection of trial uploads. Confirm mock ERP and disabled external
  model access. Use an approved test account and synthetic samples only.
- On failure, pause onboarding, retain sanitized evidence, follow the
  [rollback checklist](ROLLBACK_CHECKLIST.md) and require a new decision.
  Invitations, real customer data and financial actions require separate review.

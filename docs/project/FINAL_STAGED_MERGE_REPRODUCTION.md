# Final Staged-Merge Reproduction — Gate A (PayableFix pre-release)

**Program:** PayableFix FINAL PRE-RELEASE VERIFICATION (Founder Master
Directive 2026-11-23 ~14:33 PKT). **Gate:** A — staged-merge
reproduction.
**Branch:** `work/preflight-gate-a` @ `ea2d8bd`
(`ea2d8bd` — full SHA in the coordinator handoff; tree
`a61139be42238b3a5ba8f2be5ea40795fb36a775`).
**Worktree:** `~/workspace/ap-invoice-exception-agent-worktrees/preflight-gate-a`.
**Date:** 2026-11-23. **Status: PASS — scratch merge reproduction passed.**
**Logs:** `~/workspace/preflight-final-logs/gate-a/` (logs 01–17 + merge
messages `msg-a.txt`, `msg-adr.txt`, `msg-docker.txt`, `msg-ocr.txt`,
`msg-p6.txt`).

## Verdict

**PASS.** A from-`main` scratch reproduction of the full staged merge
sequence produced a final tree **byte-identical** to the Final 21%
integrated tree `work/21pct-final-integrated` @ `ae0e757`
(tree `a61139be…`). All 10 stages were tree-identical to their
recorded references, and every stage's full-tree diff against the
corresponding original commit was empty. The release sequence as
written reproduces the release tree exactly — no hidden step, no
unrecorded resolution, no drift.

## What was reproduced

The staged sequence (from `main` @ `23d622d`, per
`docs/project/RELEASE_PROCEDURE_21PCT.md` §1, ending at the Final 21%
integrated tree):

| Stage | Action | Scratch ref | Expected tree | Actual tree | Match |
|---|---|---|---|---|---|
| A | Merge docs candidate B (`9b80d9f`) | `7252002` | `88fb973a76a130b81b0ca90d54297c318c0fd962` | `88fb973a76a130b81b0ca90d54297c318c0fd962` | PASS |
| B | Merge code candidate A (`d17a9c7`) | `5018b49` | `2cee17810aa762b6e2cefa7d28114694b8e773f7` | `2cee17810aa762b6e2cefa7d28114694b8e773f7` | PASS |
| B2 | ADR fix (ADR-007/008 table row) | `1df3ccd` | `c18a1ff63015a38852dc8c886245d7fe8518ee52` | `c18a1ff63015a38852dc8c886245d7fe8518ee52` | PASS |
| C | Merge OCR (`b365b73`) | `94e20a8` | `eb2336f9931277d18ef99eba05277f778c6b90dd` | `eb2336f9931277d18ef99eba05277f778c6b90dd` | PASS |
| C2 | docker-smoke fix | `b98a3e4` | `df565822eb94beb9d3a71e38a15b04737e5f2f10` | `df565822eb94beb9d3a71e38a15b04737e5f2f10` | PASS |
| D | Merge P6 (`bb61f56`) | `745291b` | `5b9b25cc4701c46837f03ed778baeb3c97dd4968` | `5b9b25cc4701c46837f03ed778baeb3c97dd4968` | PASS |
| E | Merge P7 (`4b1d819`) | `e086251` | `8160e8733976b2665bc41c92ec3c387aae0ac59c` | `8160e8733976b2665bc41c92ec3c387aae0ac59c` | PASS |
| F | Merge P10 (`ffa7da4`) | `f4add60` | `606c7447a32e9b3551d4f0fc244902d779b29400` | `606c7447a32e9b3551d4f0fc244902d779b29400` | PASS |
| G | Cherry-pick P9 step-7 port (`db595c5`) | `94e537e` | `8720f0d153226597ad8b0d995e246ac5329c9c84` | `8720f0d153226597ad8b0d995e246ac5329c9c84` | PASS |
| H | Cherry-pick step-7 wiring (`ae0e757`) | `ea2d8bd` | `a61139be42238b3a5ba8f2be5ea40795fb36a775` | `a61139be42238b3a5ba8f2be5ea40795fb36a775` | PASS |

**10/10 stages PASS.** First-parent chain: exactly 10 new commits on
`main`, in the order above (log `16-final-verification.log`).

## Full-tree diffs vs the recorded refs (all must be empty)

| Scratch ref | Compared against | Diff-stat lines |
|---|---|---|
| `7252002` | `f948fd7` | 0 |
| `5018b49` | `aa2cb84` | 0 |
| `1df3ccd` | `53c7d3b` | 0 |
| `94e20a8` | `f484010` | 0 |
| `b98a3e4` | `df333b8` | 0 |
| `745291b` | `0e6f54b` | 0 |
| `e086251` | `5b32e05` | 0 |
| `f4add60` | `aa333d8` | 0 |
| `94e537e` | `db595c5` | 0 |
| `ea2d8bd` | `ae0e757` | 0 |

Final HEAD vs `ae0e757`: file count 826 vs 826. Import sanity
(no DB): `ap_invoice` resolves to the scratch worktree. `git status`
clean at the end of verification.

## Conflicts encountered (recorded, not hidden)

Conflicts occurred at the stages where the original integration had
them, and were resolved identically (logs 03–04, 07–08, 10–11):

- Stage A/B merges: conflicts as in the original sequence; resolved
  per the recorded resolutions (logs `03-merge-a-conflicts.log`,
  `04-merge-a-resolve.log`, `05-merge-a-commit.log`).
- ADR fix (log `06-adr-fix.log`), OCR merge conflicts (logs
  `07-merge-ocr-conflicts.log`, `08-merge-ocr-commit.log`), P6
  conflicts (logs `10-merge-p6-conflicts.log`,
  `11-merge-p6-commit.log`).
- Docker fix (log `09-docker-fix.log`), P7 merge (log `12-merge-p7.log`),
  P10 merge (log `13-merge-p10.log`), P9 cherry-picks (logs
  `14-cherry-pick-p9.log`, `15-cherry-pick-wiring.log`).

Every conflict resolution reproduces the recorded tree exactly —
that is what the stage table proves. No conflict was resolved
differently from the original integration, and no extra file was
introduced at any stage.

## Scope and limits

- This gate reproduces the **merge sequence**, not the test battery:
  no test suite was run here (that is Gate G / Gate G2). The claim
  is tree equality only — and it is the strongest form of it: every
  intermediate tree, not just the final one.
- The reproduction covers the sequence ending at `ae0e757`. The
  canonical tree has since moved to `60e6e4e` (`ae0e757` + Gate B
  merge + Gate C merge + Gate G fixes + Gate G record); those
  merges were verified conflict-free by the integration worker
  (`FINAL_CANONICAL_TREE_INTEGRATION.md` §3–§4) and the delta
  `4eab8b7..60e6e4e` is exactly four items (Gate G2 record). The
  Gate A result is therefore the proven prefix of the canonical
  tree's history, not a claim about `60e6e4e` itself.
- `main` verified at `23d622d` before and after (logs
  `01-worktree-create.log`, `17-push.log`). Branch pushed ONLY
  (`git push origin work/preflight-gate-a`). No PR, no merge, no
  deploy, no hosted change, $0 spent.

## Provenance

Worker branch `work/preflight-gate-a` @ `ea2d8bd` (tree `a61139be…`,
identical to `ae0e757`'s tree). This file is a Wave 4 summary of
that worker's evidence; the logs in
`~/workspace/preflight-final-logs/gate-a/` are the primary record.
Where this summary and a log disagree, the log governs.

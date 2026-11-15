# Private GitHub repository — setup (PREPARATION ONLY, do not execute yet)

Prepared 2026-11-16 ~01:00 PKT for the founder-guided deployment.
**Nothing in this document creates a repo, adds a remote, or pushes
anything.** Every command below runs only after the founder
explicitly approves the GitHub step. The repo is currently local
only: `git remote -v` is empty, 36 commits, HEAD `04f72bd`.

## Why this step exists

Render Blueprints and Vercel project imports both deploy from a
connected Git repository. There is none to connect, so the
blueprint (`render.yaml`) cannot be applied and the Vercel project
cannot be imported until the code has a path to the platforms.
This was found in the launch-plan recheck (2026-11-15); earlier
deploy prep assumed a repo was already connected.

## Decision needed from the founder

**Repo name.** Both candidate names are free under the
`riphahsahiwal` account (checked read-only via the GitHub API,
2026-11-16 ~01:00 PKT — HTTP 404 for both, meaning not taken):

| Name | Notes |
|---|---|
| `payablefix` **(recommended)** | Product name; what the pilot and deployment are called. Short, memorable, matches the brand. |
| `ap-invoice-exception-agent` | Repo codename; matches the local directory and the existing docs. Longer, more descriptive. |

Either name works — Render and Vercel only need a repo to connect
to. Pick one and say it in your approval. **Visibility: private**
(the code has never been public; it contains no secrets, but the
pilot is not an open-source release).

## Exact commands (run only after approval)

The `gh` CLI is installed (v2.102.0). Two ways to create the repo
— pick one:

**Option A — `gh` (creates the repo and wires the remote):**

```bash
cd ~/workspace/ap-invoice-exception-agent
gh repo create <repo-name> --private --source=. --remote=origin
git push -u origin main
```

**Option B — dashboard + git (if you prefer the web UI):**

1. github.com/new — create a **private** repository named
   `<repo-name>`, no README, no .gitignore, no licence (the local
   history already has all of these).
2. Then:
   ```bash
   cd ~/workspace/ap-invoice-exception-agent
   git remote add origin https://github.com/riphahsahiwal/<repo-name>.git
   git push -u origin main
   ```

## What gets pushed

- All local commits (verify HEAD with `git log --oneline -1`
  before pushing). Nothing else — the working tree is clean, so
  the push is exactly the verified tree.
- No secrets: the tree passed the full pre-push audit
  (`docs/pre-push-audit-report-2026-11-16.md`, 2026-11-16) —
  full-history + current-tree scans found zero Supabase tokens,
  zero long JWTs, zero private keys; `.env` is gitignored and
  untracked; the only password in the repo is the local-dev
  `demo1234`, never created on hosted.
- No deployment happens from the push alone: `render.yaml` has
  `autoDeploy: false`, and nothing is connected to Render or
  Vercel yet. Pushing only makes the code reachable.

## Verification (after the push)

```bash
git ls-remote origin main
git log --oneline -1   # must show 04f72bd
```

Done looks like: `git ls-remote` returns the commit hash of
`04f72bd`, and the repo page on github.com shows the README and
`render.yaml` at the root, marked **Private**. If the repo shows
**Public**, stop and fix the visibility before doing anything
else.

## Alternative (if you do NOT want a GitHub repo)

Prebuilt image + CLI deploy (launch plan §4.1 option (b)): build
the API image with buildah (verified in Phase 2), push it to a
container registry, create the Render service from the image URL,
and deploy the web with the Vercel CLI from the local directory.
More moving parts, no auto-deploys, and the registry needs an
account and credentials. Only take this path if you explicitly
reject the GitHub repo.

## After this step

Once the repo exists and the push is verified, the next founder
approvals are: Render (apply the blueprint + set the dashboard
secrets, launch plan §4.2) and Vercel (create the project + set
the three public variables, launch plan §4.3). Each is a separate
approval — the repo step approves nothing else.

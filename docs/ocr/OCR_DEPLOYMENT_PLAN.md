# OCR deployment plan — PayableFix (24% program, C11E)

**Status:** PLAN ONLY. Hosted OCR stays **DISABLED** (ADR-005, founder
decision owed). Nothing in this document deploys, enables, or pays for
anything. $0 spent; no paid tier is approved; no account is created.

**Scope:** what it would take to run OCR on a host, per engine, based
only on measurements already in hand. Costs marked *estimate* are
estimates from the cited sources, not quotes — re-check the vendor's
pricing page at decision time.

## 1. Current state (measured, 2026-11-22)

- Public demo: **text-layer extraction only** (`OCR_ENGINE=text_layer`,
  root `.env`). Scanned PDFs / images fail extraction with a clear
  error and go to the manual-entry path. This is the decided ADR-005
  posture and it is unchanged by the C11E guard.
- Local OCR works: RapidOCR is the default engine
  (`OCR_ENGINE=rapidOCR`, `rapidocr-onnxruntime` 1.4.4, PP-OCR models
  via ONNX Runtime); Tesseract 5.3.4 is a validated alternative
  (`OCR_ENGINE=tesseract`, PSM 6 via `tesseract_psm`); PaddleOCR's
  runtime is broken on this VM (OneDNN/PIR `NotImplementedError`) and
  is unmeasured — the `paddleocr` engine value stays supported only
  for environments where PaddlePaddle works.
- The C11E guard (`_parse._repair_ocr_po_number`, OCR path only) is
  local code. It changes no hosting requirement: it runs inside the
  existing parse step, adds no dependency, no model, and no memory.
- OCR runs **synchronously in the upload request** (seconds per page).
  There is no async OCR worker yet; a worker is a separate design
  decision (see §5).

## 2. Resource requirements per engine

All figures are measured on this VM unless noted. Peak RSS is the
per-process peak unless stated otherwise.

| Engine | Peak RSS (measured) | Latency (measured) | Fits 512 MB host? |
|--------|---------------------|--------------------|-------------------|
| text layer (pdfplumber/PyMuPDF) | 120 MB peak, V1 run (200 cases, 11.2 s wall) — `docs/evaluation/FINAL.md` | ms per page | Yes — current demo |
| RapidOCR (ONNX) | **652 MB bare** (engine + render only), **693 MB in-app** (`extract_invoice_pdf`), 2026-11-15 — ADR-005. 27pct harness per-case max: **~680–682 MB typical, 766 MB multipage peak** (P2 2026-11-21, ENG-RESUME 2026-11-22; C11E re-run: multipage 766.6 MB). Combined API + OCR container: **~850 MB** (ADR-005 estimate: 693 MB + FastAPI/uvicorn/DB pool). In-process harness peak ~1.3 GB incl. model load (FINAL.md wall/RSS table — whole harness process, not the engine alone). | ~10–22 s/case (27pct category means 9.57–22.32 s, C11E re-run); RW set 98 cases in ~4 min | **No** — bare floor alone exceeds 512 MB |
| Tesseract 5.3.4 (child process) | **148 MB isolated peak** (2026-11-15, `docs/ocr-comparison.md`; engine comparison row). 27pct harness per-case max RSS: **132.9–150.0 MB** (P2 2026-11-21), **~141 MB** (ENG-RESUME 2026-11-22), **135.3–163.5 MB** (C11E re-run 2026-11-22; multipage cell 163.5 MB). App + Tesseract ≈ ~350 MB (`~150 + ~200 MB`, ocr-comparison.md). | ~2–3 s/case typical (27pct category means 0.76–4.12 s, C11E re-run); slow cells under load (44 s, 218 s seen when the VM was contended; P2 `layout_standard-2` TIMEOUT 300 s under load 9.5–11.5 — see `docs/ocr/OCR_EVAL_27PCT.md`) | **Plausibly yes** — needs a hosted smoke test first; not verified |
| PaddleOCR | Unmeasured on this VM (runtime broken) | Unmeasured | Unknown — do not plan on it |

### The E-05 memory-figure contradiction (flagged by the GAP stream)

Two figures for Tesseract circulated and they disagree:

- **686 MB** — `docs/evaluation/FINAL.md`, "RW Tesseract, Fixes 1+2+3"
  row (158.9 s / 686 MB).
- **~139–150 MB** — P2's 27pct re-measurement (per-case Max RSS
  138.7–150.0 MB) and the 2026-11-15 isolated measurement (148 MB).

**Resolution:** both figures are real, but they measure different
things. The 686 MB figure is the **whole runner-process peak RSS**
(the Python harness + Tesseract child + everything else in that
process tree) for the full 98-case RW run. The ~139–150 MB figure is
**Tesseract's own isolated peak** (child process, per case). FINAL.md
says this itself in its engine-comparison row: "965 MB (process;
Tesseract isolated peak 148 MB)". The old matrix's 686 MB column was
read as "Tesseract needs 686 MB" — that reading is wrong.

**Consequence:** the hosted-OCR decision should be revisited with
the corrected numbers. Tesseract at ~150 MB isolated (+ ~200 MB app)
plausibly fits the Render free tier's 512 MB; RapidOCR at a 652 MB
bare floor does not. "Plausibly" is not "verified": the decision
still needs a hosted smoke test (install `tesseract-ocr`, set
`OCR_ENGINE=tesseract`, upload a scanned invoice on the hosted
service, measure RSS and latency there) before any claim is made,
and the demo stays text-layer-only until then. The smoke test itself
needs a founder decision (it touches the hosted service).

## 3. Hosting options

| Host | Tier | What it fits | Cost | Notes / blockers |
|------|------|--------------|------|------------------|
| Render (current API host) | Free: 512 MB RAM, sleeps when idle | Text layer (today). Tesseract + API ≈ 350 MB, *plausibly* — smoke test owed. RapidOCR: **no**. | $0 | Current demo host. Paid tiers exist but no price is verified here and none is approved — check Render's pricing page at decision time. |
| Hugging Face Spaces | Free CPU: 2 vCPU / 16 GB, sleeps when idle | RapidOCR worker: yes. Tesseract: yes. | $0 (*estimate* — free tier as documented 2026-11-15) | Simplest $0 worker host per ADR-005; cold start on wake. Needs a founder account decision; not created. |
| Oracle Cloud Always Free | 1 GB VM (Ampere) | RapidOCR worker: yes (tight — 652 MB floor + app leaves little headroom; combined ~850 MB fits, barely). Tesseract: yes. | $0 (*estimate* — Always Free as documented 2026-11-15) | Needs a card for signup; always-on, no sleep. Founder account decision owed. |
| Google Cloud Run | Free tier: 180,000 vCPU-s + 360,000 GiB-s + 2M requests/month (verified against Google's pricing page 2026-11-15) | Either engine at low volume (~3 s/page ≈ 60k pages/month on the CPU allowance, per ocr-comparison.md) | $0 at low volume (*estimate*); egress charged; over-allowance billed | Needs a billing account (card on file). Scale-to-zero. Founder decision owed. |
| Fly.io | Free allowance: 3 × shared-CPU 256 MB VMs | Neither (API + OCR > 256 MB) | $0 | **Not viable** for a combined worker. |
| Vercel | Hobby/serverless | Neither (serverless does not fit OCR/model weights — ADR-005) | — | Out of scope for the API worker. |

No host above is chosen, created, or promised in public copy. Any
choice needs a founder decision (account, card where required,
hosted smoke test).

## 4. What an implementation would look like (plan, not work done)

Ordered, smallest-first. Each step is a separate decision; none is
approved here.

1. **Hosted smoke test (Tesseract, Render free).** Install
   `tesseract-ocr` in the API image, set `OCR_ENGINE=tesseract` on
   a staging copy (never the live demo first), upload 3–5 scanned
   invoices, record RSS, latency, and extraction quality vs the
   local numbers. Pass bar: RSS stays under 512 MB with headroom,
   no extraction regression vs local Tesseract. If it fails, stop —
   the demo stays text-layer-only.
2. **Staging-first enablement.** OCR enabled on an isolated staging
   service only, with the text-layer fallback intact (the fallback
   chain pdfplumber → PyMuPDF → OCR already exists in code).
   No customer documents on staging; synthetic invoices only.
3. **Async worker (if sync latency is unacceptable).** OCR currently
   runs synchronously in the upload request (~14 s/page RapidOCR,
   ~2–3 s/page Tesseract). A worker (queue + separate container) is
   a design + hosting decision: it needs the ≥1 GB host for
   RapidOCR (HF Spaces / Oracle / Cloud Run per §3) and changes the
   upload flow (pending state, polling). Not designed here.
4. **PaddleOCR: no action.** Unmeasured on this VM; do not plan a
   hosted PaddleOCR path until the runtime works somewhere
   measurable.
5. **ORT memory-arena tuning (optional experiment).** ADR-005 notes
   it might trim RapidOCR's 652 MB floor. Unverified on any target
   host; measure there, never assume. Not a decision dependency.

## 5. What stays local-only (unchanged)

- **Hosted OCR: DISABLED.** The live demo runs text-layer only.
  Scanned uploads fail extraction cleanly and go to manual entry.
- **No real customer data** in any eval, smoke test, or staging run:
  synthetic invoices only, until a founder-approved real-data gate
  (see §6).
- **No paid tier, no new account, no new vendor** without explicit
  founder approval. The $0 rule governs every step in §4.
- **No production change** from this workstream: no merge, no
  deploy, no env change. The C11E branch is code + docs only.

## 6. What customer evidence a release gate would need

Hosted OCR must not be called production-ready on the synthetic
numbers in `docs/ocr/OCR_EVAL_24PCT.md` alone. A release gate would
need, at minimum:

1. **Real-document evaluation.** A held-out set of founder-provided
   real supplier invoices (consented, no live customer data without
   approval), run through the hosted path, with per-field accuracy,
   per-reason metrics, and false auto-approval measured the same way
   as the synthetic harness. The synthetic sets share templates with
   the parser — their numbers are a lower bound on real-world error,
   not a guarantee.
2. **Hosted smoke test passed** (§4 step 1): RSS, latency, and
   extraction quality on the actual host, not the VM.
3. **Human-review sampling.** A defined sample of hosted OCR
   extractions reviewed by a human, with the review-burden rate
   (clean wrongly flagged: 0.3333 on RW RapidOCR post-guard) and the
   PO-leg accuracy stated, before any auto-approval is trusted on
   scanned documents.
4. **Failure-mode sign-off.** The known residuals (poor scans
   unreadable at 0.000 field recall on both engines; skew defeats
   line matching at 0.000; ~a third of clean scans flagged for
   review) accepted explicitly as the shipped behaviour, with the
   manual-entry path confirmed working on hosted.
5. **Data handling.** Retention, storage, and privacy review for
   uploaded scans on the chosen host (where files live, how long,
   who can read them) — not covered by this plan.
6. **Rollback.** One-command return to text-layer-only
   (`OCR_ENGINE=text_layer`) verified on the host before enablement.

Until those exist, "OCR works locally" is the only claim this
workstream supports.

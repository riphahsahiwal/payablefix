# ADR-005: OCR/API worker hosting

**Status:** Decided 2026-11-15 (public demo: text-layer only; OCR worker deferred)
**Date:** 2026-11-14 (opened), 2026-11-15 (decided)

## Context

Vercel serverless may not fit OCR/model weights, and the FastAPI worker
needs a container host. ARCHITECTURE.md §13 and MEMORY.md record the
same concern. The public demo may use text-layer extraction only.

Since this ADR was opened, the OCR question changed materially:

- The working engine is **RapidOCR** (`rapidocr-onnxruntime` 1.4.4,
  PP-OCR models via ONNX Runtime, local, no token) — not PaddleOCR
  proper, whose PaddlePaddle 3.3.1 runtime fails on this VM. RapidOCR
  models are small on disk (~10–20 MB), but that is not the hosting
  constraint; **runtime memory is**.
- OCR runs **synchronously in the upload request** (adds seconds per
  page). There is no async OCR worker yet.

## Evidence (measured 2026-11-15 on this VM, one scanned PDF, 200 DPI)

| Process | Peak RSS | Wall (CPU-contended) |
|---|---|---|
| Bare RapidOCR (engine + render only) | **652 MB** | 21.5 s |
| App extraction path (`extract_invoice_pdf`) | **693 MB** | 22.3 s |

A real API worker adds FastAPI + uvicorn + DB pool on top of the
693 MB, so a combined API+OCR container needs ~850 MB. Wall time is
an upper bound (the eval harness was OCR-ing concurrently), but the
memory figure is per-process peak and stands on its own.

## Decision

**Public demo: text-layer extraction only (option 2).** The API runs
as a single container on the Render free tier (512 MB RAM, same setup
as Elarigent), with `OCR_ENGINE=text_layer`. Scanned PDFs and images
in the demo go to manual entry, exactly as the app already degrades
today. No paid tier, no new account, no new vendor.

**OCR worker (option 3) is deferred to a founder decision.** Any
OCR-bearing container needs ≥1 GB RAM — the measured 652 MB bare
floor exceeds Render free tier's 512 MB, and it exceeds every $0
container tier the project already uses. Candidate $0 hosts for the
deferred worker (to evaluate at M2, none created): Oracle Cloud
Always Free (1 GB VM, needs a card for signup) or Hugging Face
Spaces free CPU (2 vCPU / 16 GB, sleeps when idle). Both need a
founder account decision; neither is promised in public copy.

## Consequences

- The demo cannot read scans until the OCR worker exists. That is a
  documented product limitation, not a silent failure: uploads of
  scans fail extraction with a clear error and the manual-entry path.
- The code already supports the decision: `OCR_ENGINE=text_layer`
  is a supported value, and the app works fully with
  `LLM_PROVIDER=none` + text-layer extraction.
- Do not deploy, do not create paid resources, and do not promise a
  hosting choice in public copy until the founder approves the deploy.
- Follow-up experiment (not a decision dependency): ORT memory-arena
  tuning might trim the 652 MB floor, but it is unverified on any
  target host and must be measured there, not assumed.
- The decision must respect the $0 rule: no paid tier without
  explicit user approval.

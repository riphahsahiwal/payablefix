# Scanned invoice handling — OCR comparison (2026-11-15)

How scanned invoices are handled today, which local OCR engines were
compared on the same documents, which hosting options fit each engine,
and what is **not** claimed. The decision that matters: production OCR
readiness is **not** claimed — no diverse real-world documents have
been tested, only synthetic ones.

## What exists today

- `OCR_ENGINE` selects the engine: `rapidocr` (default), `tesseract`,
  `paddleocr`, `text_layer` (no OCR — scanned docs go to manual entry).
- Every engine returns the same shape — page text + word boxes with
  scores — so the deterministic parser, the matching rules and the
  confidence capping are identical whichever engine runs. Low OCR
  scores cap field confidence below the 0.70 threshold, which raises
  `LOW_CONFIDENCE_FIELD` and forces human review. Uncertain OCR can
  never produce a confident auto-match.
- The public demo runs `OCR_ENGINE=text_layer` (ADR-005): scanned
  documents go to manual entry. That decision stands until a hosted
  OCR smoke test passes.

## Measured comparison (2026-11-15)

Same 9 frozen synthetic scans (`eval/datasets/frozen_test_rw/`:
`scan-011`–`016` at 200 DPI, `scan-poor-021`–`023` at 100 DPI), both
engines through the app's own parse path (`eval/compare_ocr.py` —
re-runnable: `PYTHONPATH=apps/api/src <venv>/bin/python
eval/compare_ocr.py`). Score = lines whose SKU/qty/unit price/amount
all match the label; fields = vendor name, invoice number, subtotal
and tax total matched (4 per case).

| Engine | Lines | Fields | Wall (9 PDFs) | Per page | Peak RSS |
|---|---|---|---|---|---|
| RapidOCR (`rapidocr-onnxruntime` 1.4.4) | 15/16 (0.938) | 27/36 | 91.6 s | ~10.2 s | 652–693 MB |
| Tesseract 5.3.4 (system binary) | 16/16 (1.000) | 27/36 | 23.2 s | ~2.6 s | 148 MB |

Per-case detail is in `_bootstrap-logs/ocr-compare2.log`. Tesseract
matched or beat RapidOCR on every case; the one line RapidOCR missed
(`scan-013`) was a price-fault invoice, so the fault still surfaced
through the price check — nothing auto-approved that should not have.
Both engines missed the same 9 header fields (shared OCR spacing and
glyph issues, e.g. vendor names read without spaces); those fields
force review rather than a wrong match.

Other local options, not measured:

- **PaddleOCR (real package)**: installed (`paddleocr` 3.7.0 +
  `paddlepaddle` 3.3.1) but inference fails on this VM
  (`NotImplementedError: ConvertPirAttribute2RuntimeAttribute`,
  OneDNN/PIR). Kept as an engine value for environments where
  PaddlePaddle works; do not claim it works here.
- **EasyOCR / docTR / Surya**: GPU-oriented or heavy PyTorch stacks;
  not evaluated — they need more RAM than the free hosts below and
  would not change the decision for a text-first invoice pipeline.
- **Cloud vision APIs** (Google Vision, Azure AI Vision, AWS Textract):
  paid per page and need a cloud account + credentials. Not tested,
  not wired, and not in scope while the $0 rule holds. They remain the
  fallback if local OCR proves inadequate on real documents — a
  founder decision with a cost estimate attached, not an engineering
  default.

## Hosting options for an OCR worker

The constraint is memory: RapidOCR needs ~700 MB in the worker,
Tesseract ~150 MB, on top of the API worker itself (~150–200 MB).

| Host | Free allowance | Fits RapidOCR? | Fits Tesseract? | Notes |
|---|---|---|---|---|
| Render free tier | 512 MB RAM, sleeps when idle | No (652–693 MB alone) | Yes, in principle (~150 + ~200 MB) | Current demo host; needs a hosted smoke test before claiming it |
| Hugging Face Spaces (free CPU) | 2 vCPU / 16 GB, sleeps when idle | Yes | Yes | Simplest $0 worker host; cold start on wake |
| Oracle Cloud Always Free | 1 GB VM (Ampere) | Yes (tight) | Yes | Needs a card for signup; always-on, no sleep |
| Google Cloud Run free tier | 180,000 vCPU-s + 360,000 GiB-s + 2M requests / month / billing account (request-based; verified against Google's pricing page 2026-11-15) | Yes (at low volume: ~3 s/page ≈ 60k pages/month on the CPU allowance) | Yes, comfortably | Needs a billing account (card on file); scale-to-zero; egress is charged |
| Fly.io free allowance | 3 × shared-CPU 256 MB VMs | No | No (API + OCR > 256 MB) | Not viable for a combined worker |

The Tesseract result changes the hosting picture: an OCR-enabled demo
on the existing Render free tier is now *plausible* (install
`tesseract-ocr` in the API image, set `OCR_ENGINE=tesseract` — the
Dockerfile carries the exact change as a comment, not yet applied).
Plausible is not verified: the Dockerfile is not build-verified on
this VM (no Docker daemon), and no hosted OCR run has happened. The
next step is a hosted smoke test on the chosen host, then — and only
then — a decision to enable OCR in the demo.

## Diverse-document test plan (required before any readiness claim)

The comparison above used 9 synthetic scans from one generator: one
layout family, clean fonts, no handwriting, no stamps, no folds, no
fax artefacts, no multi-page invoices, no tables spanning pages, no
non-English text. Production OCR readiness requires all of these,
measured the same way (`eval/compare_ocr.py` extended with the new
cases, or a second frozen dataset):

1. **Layout diversity**: at least 5 real supplier layouts (different
   table styles, header positions, tax label formats, multi-currency).
2. **Degradation**: low DPI (100–150), skew, shadows, coffee stains,
   folded corners, faxed/scanned-twice copies.
3. **Content edge cases**: handwritten totals, stamped "PAID",
   multi-page invoices (line table spanning pages), credit notes,
   invoices with 10+ lines, amounts with different thousand separators.
4. **Acceptance gates** (same as the eval gates): line accuracy ≥ 0.95
   on clean scans and ≥ 0.85 on degraded scans; overbilling recall
   ≥ 0.90 on scans (a missed price fault is a money error); false
   auto-approval 0.0 — every uncertain scan must land in review, never
   in auto-match.
5. **Real documents only with founder approval**: no real supplier
   invoices may be used for testing without the founder's explicit
   approval (synthetic data only until then).

Until that plan has run on real documents, every statement about OCR
in docs, the demo and the README must say "verified on synthetic
scans only". The known scan weaknesses today: overbilling recall on
scans is 0.5833 (price faults hide behind `PO-` → `P0-` misreads;
they fail safe to review), and a 100-DPI poor scan reads at total
confidence 0.4694 — review, never auto-approved.

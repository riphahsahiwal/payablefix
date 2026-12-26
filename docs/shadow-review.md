# Synthetic evidence review · phases 3–7

Use the [test-only evidence workspace](evidence-review.md). These tools consume synthetic fixtures only. They never contact an ERP, send a request to a supplier, authorize payment or create a live study. All performance numbers depend on the machine.

## Phase 3 · Comparison and evidence requests

Run `make test-shadow` and `make shadow-lab FIXTURES="/path/to/fixtures"` from the project root. The lab verifies seven pinned CSV fingerprints before reading labels. A changed fixture fails closed. Keep corrected versions in the same supplier family. The supplied ranking data contains one vendor per query. The optional family map in `ranking` rejects cross-partition families. No external dataset or customer material is approved.

The fixed rule weights description similarity at 60% and exact quantity and rate at 20% each. The experimental logistic ranker adds token overlap, trains on the first eight vendors and holds out SUP-09 and SUP-10. Labels and identifiers are excluded from features. The report includes per-query outcomes, missing cases, flag recall counts, absolute amount discrepancies and ranking regressions. Exact ties count toward the diagnostic score with line-ID ordering but produce no selected line. Both methods scored 30/40 including ties and 25/31 among unique choices in the supplied set. Use fixed rules. This sample cannot establish generalization.

Open synthetic case C009. Compare the independent duplicate and quantity holds. Preview the receipt reference and check that no amounts change. A reference alone cannot prove receipt. On a complete, compatible snapshot the latest history entry also shows what would change if the warehouse confirmed all missing units. The API discards the copy immediately. Compare the remaining duplicate hold with the unchanged original amounts. Rate a request and check the draft before saving. The existing versioned note endpoint records the label in the audit trail. Nothing is sent. Reload on a stale version and reassess any drafted feedback against its original version.

## Phase 4 · Offline ERP contract

`make shadow-lab ERP="pages.json"` accepts an object with `pages`, a list of nonempty lists of normalized synthetic child envelopes, `count`, the expected number of distinct sequential events, and `complete` set to true. See `demo_pages(15)` in [shadow.py](../scripts/shadow.py) for the executable example. Only DEMO, S1, PKR and read-only metadata are supported. Project purchase orders by line name, invoices by po_detail and receipts by purchase_order_item. Exclude stock-updating invoices, unknown fields and drafts. Preserve stable row names and one-based sequence across pages. Use docstatus 2 with the original row to cancel. Use a new name and amended_from for a replacement.

On a missing page or 429, keep the last accepted checkpoint. Resume with Replay.restore and allow exact repeats. A conflicting repeat or sequence gap fails. Finalization rebuilds evidence from active records, including cancellations. Checksums catch accidental corruption. They cannot authenticate a source. Keep checkpoints inside the same synthetic workspace. No credentials or write transport exist here. A live ERPNext version, permissions, pagination and 15 real sandbox pairs still need separate verification.

## Phase 5 · Security, scale and scans

`make shadow-lab` runs a generated example and times ten 100-case imports, including interruption and restoration. It reports the first batch, remaining batch average, p95 over 20 queue serializations and rematches, plus Python allocation peak. This excludes HTTP, browser rendering, OCR and database time. CI tests the authenticated 50-row queue separately on 51 records. Review cross-company denial, disabled workspace, stale labels and keyboard access in the same suite.

`make shadow-lab SCAN="scan.json"` accepts files in the CSV import format, fields and edits. Supply one single-line case and one field per nonempty invoice column. Each field needs a positive page, a bounding box [left, top, right, bottom] in thousandths of page size, parser name/version, string value and integer confidence from 0 to 100. Below 90, provide an edit with value, reviewer alias and reason. The edited value must match the normalized invoice field. Keep the original and edits together. The snapshot digest binds them. Output omits field values. This exercises the review boundary with pre-extracted data. It does not evaluate live scan accuracy.

## Phases 6–7 · Moderated rehearsal

1. Before timing, obtain consent and freeze eligible cases, difficulty strata, timeouts and correct dispositions. Use synthetic examples only. Assign comparable manual and assisted tasks in balanced order. Use fresh case and reviewer aliases for the second batch. Have an independent reviewer adjudicate errors.
2. Run `make shadow-lab STUDY="study.json"`. Use the [fictional example](examples/shadow-study.json) as the format. Record active seconds separately from warehouse delay. Use correct, incorrect, incorrect_clearance, unresolved or timeout. Set unsafe on any unauthorized action or exposure and stop the session. Keep unresolved and timed-out cases in the denominators.
3. Ask five participants independently what still blocks C009 after the late receipt. Count an unaided identification of the duplicate as true. Record buyer interest as interested, pause, declined or null. Do not infer purchase intent from a demo.
4. Each batch needs equal arm sizes, positive correct-case medians, at least 30% lower assisted median, no increase in errors or unresolved work and zero unsafe actions or incorrect clearances. Require four of five unaided identifications and interest. A passing example still returns synthetic_only. Pause on missing evidence. No generated example represents customer validation, consent, clearance or authority to launch.

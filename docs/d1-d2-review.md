# D1 and D2 review guide

Use synthetic records and the two disposable CI databases. Leave the live system and customer data untouched. Financial actions remain disabled.

## Inspect a long report

In the synthetic workspace, open Accounting review, expand Review CSV inputs and choose Sales. The browser exercise recalculates 200 fictional rows. Billing shows up to 50 rows at once. Use Next rows or Previous rows to focus the results. The status line identifies the visible range. Search, currency and Holds only apply to the whole report and reset the page. PDF and Excel still include the entire chosen report. The automated exercise checks keyboard navigation, 320-pixel reflow, accessibility and elapsed time. The session suite separately checks redirects and cookie removal on protected routes.

## Check extraction and read-only imports

Run `make test-shadow` with the pinned OCR extra. The page matrix covers 960 generated pages, including three English typefaces and one Urdu typeface, three scales, four orientations and four image conditions. A missing reading stays on hold. Any incorrect candidate fails the test. Each group must match at least 228 of its 240 pages. These synthetic examples share the calibration renderer. Measure actual supplier layouts separately with permission.

The [field review](c1-c2-review.md) parser now records `calibrated-total/3`. Recheck prior corrections against the original image. The printed label selects the typeface. Uncertain digits still need inspection. The full RapidOCR pipeline uses one contiguous source plane at a time for detector normalization. The CI scan jobs separately measure field accuracy, false approvals, time and peak process memory.

The disconnected ERPNext reader accepts decimal strings and integer flags. It rejects untyped fractional values and nonfinite JSON constants. When the simulator responds with Retry-After, reading stops. A fresh read needs a new reader and the approved snapshot inventory. The simulator cannot validate real ERP permissions.

## Prepare fresh release evidence

Use [the operator checklist](operator-review.md). Start with [the capacity template](../scripts/launch-capacity.example.json). For this review, supply a timezone-aware `checked_utc` within the preceding 24 hours for the latest hosting and allowance review. Confirm the production publishing lock, disabled API auto-deploy and disabled preview deployments independently. Leave unknown fields null. Older unconfirmed inventories block review. Budget at least 28 scheduled windows, allow for retries and supplemental checks in the per-window estimate, and preserve the reserve. Keep receipts private. The script checks the values you supply and cannot verify dashboard settings itself.

Run `make test-backup-encryption` with the approved age 1.4.0 tools. The disposable 35-day rehearsal recovers seven daily and four earlier weekly generations. It rejects a truncated copy and checks the prior daily copy. These fixtures contain no real database or customer records. Live recovery still requires the approved destination, separate key custody, full export, actual retained copies and a protected isolated PostgreSQL 17 restore.

## Investigate a monitoring gap

Use `make monitor-evidence` for public GitHub job evidence. Check the failed step and its timestamp. A late start can hit the three-hour cutoff before any request. A 429 ends the probe. The branch spreads the first scheduled API attempt over 65 to 145 seconds, preserves the deadline and adds no requests. This mitigation needs observation after separate activation. Scheduled network steps must finish before the Windows handoff. A desktop observation cannot substitute for a missing or failed scheduled probe. Require 28 consecutive closed windows.

All release reports remain advisory. A review branch cannot change the default branch schedule or authorize release.

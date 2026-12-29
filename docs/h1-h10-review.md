# H1–H10 review guide

Use generated records and a disposable CI database. The local performance exercise needs no database. Keep payment execution, journal posting and automated approvals disabled.

## H1 and H2 · Local checks and scheduled probes

The Windows task runs while the operator is signed in and the computer is awake. Check the silent page for the last poll and compare it with the last resume time. A sleeping computer cannot collect samples. Do not backfill polls or infer an outage from a gap.

Run `make test-monitor` for offline workflow checks. The test shell ignores startup files. The Windows test process has a 90-second deadline to accommodate slow process starts. Other platforms retain 15 seconds. The script still asserts the number of simulated requests and the waits between them. The test never contacts the public app.

When a run is elected, the handoff selector checks for more than two minutes before the three-hour cutoff. This reserves the two 60-second budgets for the initial website requests. A first run with insufficient time fails without visiting either host. A later duplicate still skips. Request-level deadlines, rate-limit handling and the single-probe rule remain in place. This branch cannot change the active schedule until separately merged.

## H3 · Measure a complete local rehearsal

Run `make profile-review` in a fresh process. The first pass includes importing the pipeline, generating a sample PNG, reading and confirming its total, evaluating 100 cases, reviewing 200 sales lines and reopening PDF and spreadsheet reports. Ten more passes give a median and a 95th percentile. The working-set peak includes native image processing libraries. It is cumulative for the process. The final peak can include allocations made during the first pass.

Report the device, workload and timing method with the results. These measurements exclude browser and hosted network time. Check browser timings separately in the Chromium sales journey and concurrent trial evidence in disposable CI.

## H4 and H5 · Scan and ranking evidence

The synthetic reader now checks full **Grand Total** and **Amount Due** labels in addition to **Total**. It compares the proportions of the label before matching its pixels. Inspect subtotals, negative amounts and pages containing two labels. Keep ambiguous cases for a human. Corrections made against older parser versions need review.

For ranking, inspect all leading lines, the score margin and the count of incorrect unique choices. Ties receive zero credit. The extra comparison only suggests a line when exactly one candidate agrees on description, quantity and rate. Compare its errors and abstentions with both rankers. A matching triple cannot establish identity, so no suggestion changes an invoice.

## H6 to H8 · ERP and accounting checks

The mock ERP reader requires uncompressed JSON and stops reading once a response exceeds 256,000 bytes. Discard the partial snapshot on failure. Verify permissions and paired cases in an approved sandbox before drawing conclusions about a live ERP.

Open **Reconciliation** and check **Unresolved deposits** by original currency. The count includes every deposit in a held or missing batch, including entries beyond the displayed ten. Review currency mismatches even when cash totals offset each other.

On a long report, check the number of holds on other pages. **Go to first hold** and **Go to next hold** take you to the relevant page and focus the results. **Show all holds** also clears filters. Downloads still include the complete report. Spreadsheet cells containing formula-like strings must stay text and PDF content must have no active links.

## H9 and H10 · Recovery and facilitator handoff

Use the existing release checks with a new monitor report. A missing open window blocks review even when all closed windows passed. An encrypted archive fingerprint cannot double as any source inventory fingerprint in the retention register. Reconcile every returned copy with its own receipt and verify the exact restore generation. No local check grants release permission.

Use `python scripts/pilot_kit.py summary FOLDER` with one worksheet per simulated participant. Read the outcome counts and next action for each exercise. The practice indicator requires one to three complete sessions for a debrief. Inspect assisted, stopped and incorrect work separately. A debrief can include discussion of missed timing targets. The summary never invites a participant, grants approval, records customer consent or proves a real trial took place.

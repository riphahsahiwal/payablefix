# ADR-004: Mock ERP first, ERPNext v2

**Status:** Accepted (mock implemented; ERPNext not started)
**Date:** 2026-11-14 (decided)

## Context

The product must prove that an approved exception can be posted to an ERP exactly once, with an audit trail — before any real ERP exists to post to. Picking a real ERP first would have meant choosing a vendor (SAP, Oracle, Odoo, QuickBooks, Xero, Dynamics, ERPNext, …) with no customer to tell us which one matters, and building a provider-specific integration nobody asked for.

## Decision

**Build against a mock ERP adapter first; a real ERP (ERPNext named as the v2 candidate) comes later, behind the same interface.**

- Interface: `ErpAdapter.post_draft(invoice, idempotency_key)` only — there are no `get_po()` / `get_grn()` adapter methods (POs and GRNs are read from the local database by the matching code). The mock stores postings in `erp_postings` with deterministic `MOCK-<hash>` draft ids. Postings are idempotent on `(tenant_id, idempotency_key)`: a replay returns the original posting, and re-posting with a different key is blocked (409).
- No HTTP call to any real ERP is ever made. `ERP_ADAPTER=mock` is the only value in use.

**Correction (2026-11-22):** the original version of this file listed the interface as `post_draft` plus `get_po()` / `get_grn()`. That was wrong — `integrations/erp.py` defines only `post_draft` (verified in code at `main` @ `23d622d`); the correction is recorded here rather than rewriting the decision above. ARCHITECTURE.md §14.4 was corrected the same way in the 2026-11-18 docs overhaul.

## Consequences

- Posting behaviour — idempotency, replay, draft lifecycle, audit evidence — is implemented and tested without any external dependency.
- "ERP integration" must not be claimed in any public copy: there is no real adapter, no integration contract document, no sandbox, and no reconciliation with a real system (Phase A §4).
- The first real integration is blocked on a customer decision: which ERP the first paying customer actually uses. ERPNext is a candidate, not a commitment. Choosing it without a customer would repeat the mistake this ADR was written to avoid.
- Swapping the mock for a real adapter is designed to not change domain code — but that swap is untested until a real adapter exists.

# ADR-005: OCR/API worker hosting

**Status:** Open (PLAN.md blocker before M2 deployment)
**Date:** 2026-11-14

## Context

Vercel serverless may not fit PaddleOCR/model weights, and the FastAPI
worker needs a container host. ARCHITECTURE.md §13 and MEMORY.md record
the same concern. The public demo may use text-layer extraction only.

## Decision

Not made yet. Options to evaluate at M2:

1. Docker container on a free container host (OCR + API worker together).
2. Text-layer extraction only in the public demo; OCR worker deferred.
3. Separate OCR worker container, API on a free container host.

## Consequences

- Until decided, do not deploy, do not create paid resources, and do not
  promise a hosting choice in public copy.
- The decision must respect the $0 rule: no paid tier without explicit
  user approval.

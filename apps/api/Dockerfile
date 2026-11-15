# AP Invoice Exception Agent — API image (text-layer mode, ADR-005).
#
# Text-layer extraction only: no OCR packages are installed in this
# image. RapidOCR needs ~652 MB peak RSS (measured 2026-11-15), which
# exceeds the Render free tier's 512 MB, so the public demo runs with
# OCR_ENGINE=text_layer and scanned documents go to manual entry.
# The OCR extra is deliberately NOT installed here; a future OCR
# worker (ADR-005) gets its own image on a >=1 GB host.
#
# NOTE (2026-11-15 comparison): Tesseract measured 148 MB peak RSS on
# the same scans and matches or beats RapidOCR on accuracy, so an
# OCR-enabled image becomes plausible on the 512 MB free tier: add
# `apt-get install -y tesseract-ocr` here and set OCR_ENGINE=tesseract.
# That change is NOT made yet — it needs a hosted smoke test first
# (see docs/ocr-comparison.md), and the Dockerfile is still not
# build-verified on this VM (no Docker daemon).
#
# Build from the repo root:
#   docker build -f apps/api/Dockerfile -t ap-invoice-api .
# Run (local dev values only — production values come from the host):
#   docker run -p 8000:8000 -e DATABASE_URL=... -e JWT_SECRET=... ap-invoice-api
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# uv for a reproducible install from the lockfile-free pyproject.
COPY --from=ghcr.io/astral-sh/uv:0.13.0 /uv /usr/local/bin/uv

COPY apps/api/pyproject.toml apps/api/uv.lock ./
RUN uv sync --frozen --no-dev

COPY apps/api/src ./src
ENV PYTHONPATH=/app/src

# Non-root runtime user; storage dir is created at runtime.
RUN useradd -m -u 10001 appuser \
    && mkdir -p /app/storage \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"

CMD ["/app/.venv/bin/uvicorn", "ap_invoice.main:app", "--host", "0.0.0.0", "--port", "8000"]

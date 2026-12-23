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
# (see docs/ocr-comparison.md). Build-verified 2026-11-15 (Phase 2 P3)
# with buildah --isolation=chroot --storage-driver vfs: this VM's
# sandbox blocks the setns(2) call runc needs, so plain `docker build`
# / `docker run` cannot execute here (see docs/deployment-architecture.md
# §Docker build verification); the image is the same Dockerfile and
# builds normally on a host with container support (e.g. Render).
#
# Build from the repo root:
#   docker build -f apps/api/Dockerfile -t ap-invoice-api .
# Run (local dev values only — production values come from the host):
#   docker run -p 8000:8000 -e DATABASE_URL=... -e JWT_SECRET=... ap-invoice-api
FROM python:3.12-slim AS dependencies

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Build the pinned upstream Pillow source outside the runtime image.
COPY --from=ghcr.io/astral-sh/uv:0.13.0 /uv /usr/local/bin/uv

COPY apps/api/pyproject.toml apps/api/uv.lock ./
# Build-time proxy only (never ENV, never baked into the image): this
# VM's egress requires the proxy in the environment, while Render's
# build has direct egress — the args are empty there and harmless.
ARG HTTP_PROXY
ARG HTTPS_PROXY
ARG NO_PROXY
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libjpeg62-turbo-dev zlib1g-dev libfreetype6-dev \
    libwebp-dev liblcms2-dev libopenjp2-7-dev libtiff-dev \
    && rm -rf /var/lib/apt/lists/*
RUN uv sync --frozen --no-dev

FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    libjpeg62-turbo zlib1g libfreetype6 libwebp7 libwebpmux3 libwebpdemux2 \
    liblcms2-2 libopenjp2-7 libtiff6 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=dependencies /app/.venv ./.venv
COPY apps/api/pyproject.toml apps/api/uv.lock ./
RUN .venv/bin/python -c "from PIL import Image, _imagingmath, features; assert features.check('jpg') and features.check('zlib')"

COPY apps/api/src ./src
ENV PYTHONPATH=/app/src
# Storage must live under /app: config.py resolves its project root
# with _find_project_root() — the repository root in the repo layout,
# /app (the directory holding the src tree) in this image — and the
# default storage dir is <root>/storage/invoice-originals. The
# STORAGE_DIR below pins the same path explicitly, so the default and
# the configured value agree. (2026-11-20: the old fixed parents[4]
# raised IndexError here because this image's path has only four
# ancestors — the RC-2 deploy failed on it. The finder handles both
# layouts; see apps/api/src/ap_invoice/config.py.)
ENV STORAGE_DIR=/app/storage/invoice-originals

# Non-root runtime user; storage dir is created at runtime.
RUN useradd -m -u 10001 appuser \
    && mkdir -p /app/storage \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"

# Separate, explicit containment target. The normal application is still
# the last stage and remains the default for existing production builds.
FROM runtime AS recovery
ENTRYPOINT ["/app/.venv/bin/uvicorn", "ap_invoice.recovery:app", "--lifespan", "on", "--host", "0.0.0.0", "--port", "8000"]

FROM runtime AS production
CMD ["/app/.venv/bin/uvicorn", "ap_invoice.main:app", "--host", "0.0.0.0", "--port", "8000"]

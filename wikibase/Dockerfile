# ---------------------------------------------------------------------------
# WikiBase — multi-stage Docker build
# ---------------------------------------------------------------------------

# ---------- stage 1: build dependencies ------------------------------------
FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

COPY pyproject.toml ./
COPY src/ src/

# Build wheel with the [server] extras so uvicorn, fastapi, etc. are included.
RUN pip install --no-cache-dir --upgrade pip \
    && pip wheel --no-cache-dir --wheel-dir=/build/wheels ".[server]"

# ---------- stage 2: runtime -----------------------------------------------
FROM python:3.12-slim AS runtime

# System packages required at runtime:
#   libmagic   — python-magic file type detection
#   tesseract  — OCR for scanned documents (optional but declared here)
#   libpq5     — PostgreSQL client library for psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    libmagic1 \
    tesseract-ocr \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install pre-built wheels from the build stage.
COPY --from=builder /build/wheels /tmp/wheels
RUN pip install --no-cache-dir /tmp/wheels/*.whl \
    && rm -rf /tmp/wheels

# Copy application source.
COPY src/ src/
COPY migrations/ migrations/
COPY alembic.ini ./

# Non-root user.
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# Default: run the FastAPI server via uvicorn.
CMD ["python", "-m", "uvicorn", "wikibase.api.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]

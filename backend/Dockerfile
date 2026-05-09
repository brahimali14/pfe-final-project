# =============================================================================
# Stage 1 — dependencies base
# =============================================================================
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        libpq-dev \
        postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# =============================================================================
# Stage 2 — development (hot-reload, no gunicorn)
# =============================================================================
FROM base AS dev

# In dev the source is bind-mounted, but copy anyway for standalone use
COPY . .

EXPOSE 8000

CMD ["python", "run.py"]

# =============================================================================
# Stage 3 — production (no bind mount, no reload)
# =============================================================================
FROM base AS prod

COPY . .

# Ensure non-root user
RUN addgroup --system app && adduser --system --ingroup app app
USER app

EXPOSE 8000

# gunicorn as the production server
RUN pip install gunicorn

CMD ["gunicorn", "app.main:app", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--workers", "4", \
     "--bind", "0.0.0.0:8000", \
     "--forwarded-allow-ips", "*", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]

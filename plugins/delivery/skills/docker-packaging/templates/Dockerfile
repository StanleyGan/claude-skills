# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.13

# ---- builder: install dependencies into /app/.venv ----
FROM python:${PYTHON_VERSION}-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /usr/local/bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Dependencies first: this layer is reused while pyproject.toml and uv.lock are unchanged
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

# Then the project itself
COPY README.md ./
COPY src/ ./src/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-editable

# ---- runtime: only the venv ----
FROM python:${PYTHON_VERSION}-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH" \
    PORT=8080

RUN groupadd --system --gid 1000 app && useradd --system --uid 1000 --gid app --no-create-home app

WORKDIR /app
# Owned by root and read-only to the app user: the process can't rewrite its own code
COPY --from=builder /app/.venv /app/.venv
# Copy entry points that live outside src/, for example:
# COPY app.py ./

USER app
EXPOSE 8080

# For Docker and docker compose hosts; Cloud Run and Kubernetes use their own probes
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ[\"PORT\"]}/healthz', timeout=2)"

# Replace with the app's server; exec keeps signals reaching the process
CMD ["sh", "-c", "exec uvicorn my_package.main:app --host 0.0.0.0 --port ${PORT} --no-access-log"]

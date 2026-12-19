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
    uv sync --locked --no-dev

# ---- runtime: only the venv and source ----
FROM python:${PYTHON_VERSION}-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH" \
    PORT=8080

RUN groupadd --system --gid 1000 app && useradd --system --uid 1000 --gid app --no-create-home app

WORKDIR /app
COPY --from=builder --chown=app:app /app /app
# Copy entry points that live outside src/, for example:
# COPY --chown=app:app app.py ./

USER app
EXPOSE 8080

# Replace with the app's server; exec keeps signals reaching the process
CMD ["sh", "-c", "exec uvicorn my_package.api:app --host 0.0.0.0 --port ${PORT}"]

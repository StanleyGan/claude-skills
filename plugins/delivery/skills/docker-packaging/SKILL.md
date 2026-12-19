---
name: docker-packaging
description: Use when containerizing a Python app or reviewing its Dockerfile - multi-stage uv build, small slim image, non-root user, cached dependency layer, .dockerignore, healthcheck, runtime config through env vars, and a CI build check. Targets Cloud Run but works anywhere.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# Docker packaging

Package a Python app as a small, reproducible, non-root container image that gets its configuration from environment variables at runtime.

## Pick a mode

- **Scaffold**: copy [Dockerfile](templates/Dockerfile) and [dockerignore](templates/dockerignore) (save as `.dockerignore`), then adapt the entry point and port.
- **Audit**: review the existing Dockerfile against the checklist below and report each gap with the line it concerns. Build it (`docker build`) and report the image size (`docker images`).

## Before writing files

Check the current tags and use them: the `python:<version>-slim` base matching the project's `requires-python`, and the latest `ghcr.io/astral-sh/uv` minor. Pin both to a minor version, not `latest`, so builds are reproducible.

## How the template is built

- **Two stages**: the `builder` stage installs dependencies and the project (non-editable) into `/app/.venv`; the final stage copies only the venv. Build tools and the uv cache never reach the runtime image.
- **Dependencies before code**: `uv sync --no-install-project` runs after copying only `pyproject.toml` and `uv.lock`, so the slow layer is reused when only code changes.
- **`--locked --no-dev`**: exact lockfile versions, no test or lint tools in production.
- **Non-root user** with a fixed UID. Files stay owned by root, so the app can't modify its own code.
- **`PORT` from env**: Cloud Run injects `PORT` (default 8080); the CMD honours it.
- **No secrets in the image**: no `.env` copied, no `ARG` holding a key. Secrets arrive at runtime (Cloud Run reads them from Secret Manager).
- **`PYTHONUNBUFFERED=1`** so logs reach the platform immediately.

## Entry point

Replace the `CMD` with the app's server. Examples:

- FastAPI: `uvicorn my_package.main:app --host 0.0.0.0 --port ${PORT} --no-access-log`
- Gradio or a plain script: `python app.py` (the app must read `PORT`)
- Job or worker: the module's CLI, and drop `EXPOSE`

Use the shell form (`sh -c`) only to expand `${PORT}`; keep `exec` so signals reach the app and it shuts down cleanly.

## Health check

Expose a cheap `/healthz` endpoint that returns 200 without touching dependencies. Cloud Run and Kubernetes use their own probes; the template's `HEALTHCHECK` calls `/healthz` for `docker compose` and plain Docker hosts. Remove it for workers with no HTTP server.

## Build check in CI

Add this job to `.github/workflows/ci.yml` so a broken Dockerfile fails the pull request (build only, no push; pushing to Artifact Registry belongs to the deploy workflow):

```yaml
  docker:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: docker/setup-buildx-action@v4
      - uses: docker/build-push-action@v7
        with:
          context: .
          push: false
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

## Run locally

```bash
docker build -t my-app .
docker run --rm -p 8080:8080 --env-file .env my-app
```

## Checklist

- [ ] Multi-stage build; runtime stage has no build tools or uv cache
- [ ] Base image and uv pinned to a minor version
- [ ] Dependency layer copied and installed before source
- [ ] `uv sync --locked --no-dev --no-editable`
- [ ] Runs as a non-root user; app files owned by root
- [ ] Listens on `$PORT`
- [ ] `.dockerignore` excludes `.git`, `.venv`, `.env*`, tests and caches
- [ ] No secrets in the image or build args
- [ ] CI builds the image on every pull request

---
name: api-service-setup
description: Use when building or auditing a Python HTTP API with FastAPI - app factory, typed settings from env, versioned routers, consistent JSON errors, health endpoint, lifespan-managed clients, CORS, and offline tests with TestClient. Container-ready for Cloud Run.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# API service setup (FastAPI)

Give every Python API the same skeleton: settings from env, an app factory, versioned routers, one error format, a health check, and tests that run offline.

Builds on `python-foundations:python-project-setup` (layout, tooling) and pairs with `delivery:docker-packaging` (set its `CMD` to `uvicorn my_package.main:app --host 0.0.0.0 --port ${PORT} --no-access-log`).

## Pick a mode

- **Scaffold**: after `python-project-setup`, run `uv add fastapi uvicorn pydantic-settings` and `uv add --dev httpx2` (the test client's transport), then copy the templates.
- **Audit**: check the existing app against the checklist; report gaps with file and line, then ask which to fix.

## Templates

Replace `my_package` with the package name.

| Template | Save as | What it gives you |
| --- | --- | --- |
| [settings.py](templates/src/settings.py) | `src/<pkg>/settings.py` | `pydantic-settings` model; `env_ignore_empty=True` so empty CI variables fall back to defaults; `CORS_ORIGINS` as a comma-separated list; cached `get_settings()` |
| [main.py](templates/src/main.py) | `src/<pkg>/main.py` | `create_app()` factory, lifespan hook for shared clients, CORS only when origins are set, `/healthz`, routers under `/v1` |
| [errors.py](templates/src/errors.py) | `src/<pkg>/errors.py` | `AppError` hierarchy and handlers that return `{"error": {"code", "message"}}`; unexpected errors are logged and return a generic 500 |
| [api/items.py](templates/src/api/items.py) | `src/<pkg>/api/items.py` | Example router with typed response model; replace with real resources |
| [tests/conftest.py](templates/tests/conftest.py) | `tests/conftest.py` | `client` fixture building a fresh app per test, inside `with` so the lifespan runs |
| [tests/test_api.py](templates/tests/test_api.py) | `tests/test_api.py` | Health, success, error shape and validation tests |
| [tests/test_settings.py](templates/tests/test_settings.py) | `tests/test_settings.py` | Settings parsing from env, including comma-separated `CORS_ORIGINS` |

Run locally with `uv run uvicorn my_package.main:app --reload`, and `make ci` before finishing.

## Conventions

- **Routers per resource** in `api/`, mounted under a version prefix (`/v1`). Breaking changes go in `/v2`, never into `/v1`.
- **Typed request and response models** (Pydantic) on every endpoint, so the OpenAPI schema at `/docs` is accurate and clients can be generated from it.
- **Raise domain errors** (`NotFoundError`, a `ConflictError` you add) from business code; never build `JSONResponse`s for errors inside endpoints. Never return stack traces or internal messages to clients.
- **Shared clients** (database pool, `httpx.AsyncClient`, LLM clients) open in `lifespan` and are passed in with `Depends`, so tests can override them with `app.dependency_overrides`.
- **Settings** only through `get_settings()`; in tests, set env with `monkeypatch` and call `get_settings.cache_clear()`.
- **Sync or async**: plain `def` endpoints run in a thread pool and are fine for blocking libraries; use `async def` only when every call inside awaits.
- **Health**: `/healthz` returns 200 without touching dependencies (liveness). Add a separate readiness check only if the platform uses one.
- **Auth** is out of scope for the skeleton. On Google Cloud, prefer Identity-Aware Proxy or Cloud Run IAM for internal services before writing auth code.

## Checklist

- [ ] `create_app()` factory; module-level `app` for uvicorn
- [ ] Settings via `pydantic-settings`, empty env values ignored, `.env.example` complete
- [ ] Routers per resource under `/v1`, typed models everywhere
- [ ] One JSON error shape; unexpected errors logged, generic 500 returned
- [ ] `/healthz` with no dependency calls
- [ ] Shared clients opened in lifespan and injected with `Depends`
- [ ] CORS limited to configured origins
- [ ] Offline tests for health, success, errors and validation

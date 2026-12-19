---
name: structured-logging
description: Use when adding or fixing logging in a Python service, especially on Cloud Run - one JSON line per event with severity, searchable fields, stack traces Error Reporting picks up, and trace IDs that link logs to Cloud Trace. Also for reviewing what a service logs.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# Structured logging

Log one JSON object per line to stdout. On Cloud Run the logging agent turns known fields into proper log entries, so you get severity filters, searchable fields, grouped errors and logs linked to traces without a logging library or client.

Pairs with `production-readiness:service-observability` (trace IDs come from its spans) and `production-readiness:api-service-setup`.

## Setup

1. Copy [logging_setup.py](templates/logging_setup.py) to `src/<pkg>/logging_setup.py`. It uses only the standard library.
2. Call `setup_logging(settings.log_level)` first thing in `create_app()`, replacing any `logging.basicConfig`.
3. Copy [test_logging_setup.py](templates/test_logging_setup.py) to `tests/` and fix the import path.
4. Set `LOG_FORMAT=text` in your local `.env` for readable lines; leave it unset in Cloud Run.
5. Start uvicorn with `--no-access-log`: Cloud Run already writes a request log for every request.

## What each line contains

| Field | Becomes in Cloud Logging |
| --- | --- |
| `severity`, `message` | Entry severity and the summary line |
| `logging.googleapis.com/trace`, `spanId`, `trace_sampled` | Link to the trace in Cloud Trace (set when a span is active) |
| `logging.googleapis.com/sourceLocation` | File, line and function |
| `stack_trace` | Picked up by Error Reporting, which groups and alerts on exceptions |
| Anything passed in `extra=` | Searchable `jsonPayload` fields |

The trace field needs the project ID: set `GOOGLE_CLOUD_PROJECT` on the service, or pass `project_id=`.

## Rules

- **Message is constant, data goes in fields**: `log.info("order placed", extra={"order_id": oid})`, not f-strings. Then you can count and filter by field.
- **Log exceptions with `log.exception(...)`** inside the `except` block (or `exc_info=True`), once, where it is handled. Don't log and re-raise.
- **Levels**: `DEBUG` for local detail, `INFO` for business events and lifecycle, `WARNING` for recovered problems, `ERROR` for failures a person should look at. Alerts key off `ERROR`.
- **Never log secrets, tokens, full request bodies, or personal data** (emails, names, prompts with user content). Log IDs instead. Logs are kept for 30 days by default and are visible to everyone with log access.
- **No print()**: it bypasses levels and formatting.
- **High-volume paths**: don't log per item in a loop; log a summary with counts.

## Checklist

- [ ] `setup_logging()` called once at startup; no other handler setup in the code
- [ ] JSON in Cloud Run, text locally (`LOG_FORMAT`)
- [ ] uvicorn logs go through the same formatter; access log off
- [ ] Exceptions logged with `log.exception`, which fills `stack_trace`
- [ ] Context passed with `extra=`, messages constant
- [ ] No secrets or personal data in logs
- [ ] `GOOGLE_CLOUD_PROJECT` set, so logs link to traces

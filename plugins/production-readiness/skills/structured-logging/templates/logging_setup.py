"""JSON logs that Cloud Logging, Error Reporting and Cloud Trace understand.

Call setup_logging() once at startup, before anything logs. Then use plain stdlib logging:

    log = logging.getLogger(__name__)
    log.info("order placed", extra={"order_id": order.id, "amount_cents": order.total})

Every field passed in `extra` becomes a searchable jsonPayload field. LOG_FORMAT=text gives
readable lines for local development.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from datetime import UTC, datetime
from typing import Any

# Attributes every LogRecord has; anything else on a record came from `extra=`.
_STANDARD_ATTRS = set(vars(logging.LogRecord("", 0, "", 0, "", None, None))) | {
    "message",
    "asctime",
    "taskName",
    "color_message",  # uvicorn's terminal-coloured duplicate of the message
}

# Cloud Logging severities; Python's names match except for these.
_SEVERITY = {"WARN": "WARNING", "FATAL": "CRITICAL"}


def _trace_fields(project_id: str | None) -> dict[str, Any]:
    """Link the log line to the current OpenTelemetry span, if tracing is set up."""
    try:
        from opentelemetry import trace
    except ImportError:
        return {}
    ctx = trace.get_current_span().get_span_context()
    if not ctx.is_valid:
        return {}
    trace_id = format(ctx.trace_id, "032x")
    return {
        "logging.googleapis.com/trace": f"projects/{project_id}/traces/{trace_id}" if project_id else trace_id,
        "logging.googleapis.com/spanId": format(ctx.span_id, "016x"),
        "logging.googleapis.com/trace_sampled": ctx.trace_flags.sampled,
    }


class CloudJsonFormatter(logging.Formatter):
    """One JSON object per line, using the field names Cloud Logging maps to LogEntry fields."""

    def __init__(self, project_id: str | None = None) -> None:
        super().__init__()
        self.project_id = project_id

    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, Any] = {
            "severity": _SEVERITY.get(record.levelname, record.levelname),
            "message": record.getMessage(),
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "logger": record.name,
            "logging.googleapis.com/sourceLocation": {
                "file": record.pathname,
                "line": str(record.lineno),
                "function": record.funcName,
            },
        }
        entry.update(_trace_fields(self.project_id))
        for key, value in vars(record).items():
            if key not in _STANDARD_ATTRS and not key.startswith("_"):
                entry[key] = value
        if record.exc_info:
            # Error Reporting reads stack_trace first; Python's traceback format is recognised
            entry["stack_trace"] = self.formatException(record.exc_info)
        return json.dumps(entry, default=str)


def setup_logging(level: str = "INFO", *, project_id: str | None = None) -> None:
    """Send all logs, including uvicorn's, to stdout in one format."""
    # `or`: CI and Cloud Run can pass unset variables as empty strings
    fmt = os.environ.get("LOG_FORMAT") or "json"
    project_id = project_id or os.environ.get("GOOGLE_CLOUD_PROJECT") or None

    handler = logging.StreamHandler(sys.stdout)
    if fmt == "text":
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)-8s %(name)s: %(message)s"))
    else:
        handler.setFormatter(CloudJsonFormatter(project_id))

    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level.upper())

    # uvicorn installs its own handlers; route them through the root logger instead.
    # Its access log repeats what Cloud Run's request log already records, so keep it quiet.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logger = logging.getLogger(name)
        logger.handlers.clear()
        logger.propagate = True
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)

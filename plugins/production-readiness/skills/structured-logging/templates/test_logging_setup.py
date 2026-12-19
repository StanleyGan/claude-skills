import json
import logging

import pytest

from my_package.logging_setup import CloudJsonFormatter, setup_logging


def _format(record: logging.LogRecord, project_id: str | None = "my-project") -> dict:
    return json.loads(CloudJsonFormatter(project_id).format(record))


def _record(msg: str = "hello", level: int = logging.INFO, **extra: object) -> logging.LogRecord:
    record = logging.LogRecord("app", level, __file__, 10, msg, None, None, func="handler")
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_core_fields() -> None:
    entry = _format(_record(level=logging.WARNING))
    assert entry["severity"] == "WARNING"
    assert entry["message"] == "hello"
    assert entry["logging.googleapis.com/sourceLocation"]["function"] == "handler"


def test_extra_fields_become_payload_fields() -> None:
    entry = _format(_record(order_id=42))
    assert entry["order_id"] == 42


def test_exception_goes_to_stack_trace() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        import sys

        record = logging.LogRecord("app", logging.ERROR, __file__, 1, "failed", None, sys.exc_info())
    entry = _format(record)
    assert entry["stack_trace"].startswith("Traceback (most recent call last):")
    assert "ValueError: boom" in entry["stack_trace"]


def test_setup_logging_writes_json_to_stdout(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("LOG_FORMAT", raising=False)
    setup_logging("INFO")
    logging.getLogger("app").info("ready", extra={"port": 8080})
    entry = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert entry["message"] == "ready"
    assert entry["port"] == 8080

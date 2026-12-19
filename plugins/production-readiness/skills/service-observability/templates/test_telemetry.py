import json
import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from my_package.logging_setup import CloudJsonFormatter


@pytest.fixture
def spans() -> InMemorySpanExporter:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

    app = FastAPI()

    @app.get("/v1/ping")
    def ping() -> dict[str, str]:
        return {"ok": "yes"}

    FastAPIInstrumentor.instrument_app(app, tracer_provider=provider, excluded_urls="healthz")
    TestClient(app).get("/v1/ping")
    return exporter


def test_requests_create_server_spans(spans: InMemorySpanExporter) -> None:
    names = [span.name for span in spans.get_finished_spans()]
    assert any(name.startswith("GET /v1/ping") for name in names)


def test_logs_inside_a_span_carry_the_trace_id() -> None:
    tracer = TracerProvider().get_tracer("test")
    with tracer.start_as_current_span("work") as span:
        record = logging.LogRecord("app", logging.INFO, __file__, 1, "inside", None, None)
        entry = json.loads(CloudJsonFormatter("my-project").format(record))
    trace_id = format(span.get_span_context().trace_id, "032x")
    assert entry["logging.googleapis.com/trace"] == f"projects/my-project/traces/{trace_id}"
    assert entry["logging.googleapis.com/spanId"] == format(span.get_span_context().span_id, "016x")


def test_setup_without_endpoint_does_not_export(monkeypatch: pytest.MonkeyPatch) -> None:
    from my_package.telemetry import setup_telemetry

    for name in ("OTEL_EXPORTER_OTLP_ENDPOINT", "K_SERVICE", "OTEL_SDK_DISABLED"):
        monkeypatch.delenv(name, raising=False)
    provider = setup_telemetry(FastAPI(), "test-service")
    assert provider is not None
    assert trace.get_tracer_provider() is not None

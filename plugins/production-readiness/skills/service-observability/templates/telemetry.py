"""OpenTelemetry tracing for a FastAPI service, exported to Cloud Trace or any OTLP backend.

Call setup_telemetry(app) in create_app(), before anything else creates a tracer
(Langfuse included: it reuses the global tracer provider when one is set).

Export is on when running on Cloud Run (K_SERVICE is set) or when OTEL_EXPORTER_OTLP_ENDPOINT
is set; otherwise, in tests and local runs, spans are created but not exported.
Standard OTEL_* variables still apply, for example:
    OTEL_SERVICE_NAME=my-service
    OTEL_TRACES_SAMPLER=parentbased_traceidratio  OTEL_TRACES_SAMPLER_ARG=0.1
    OTEL_SDK_DISABLED=true   (turns everything off)
"""

from __future__ import annotations

import importlib.util
import logging
import os

from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

log = logging.getLogger(__name__)

GOOGLE_OTLP_TRACES = "https://telemetry.googleapis.com/v1/traces"


def _google_exporter() -> tuple[OTLPSpanExporter, str | None]:
    """OTLP exporter for Google Cloud's telemetry API, authenticated as the runtime service account."""
    import google.auth
    from google.auth.transport.requests import AuthorizedSession

    credentials, project_id = google.auth.default()
    return OTLPSpanExporter(endpoint=GOOGLE_OTLP_TRACES, session=AuthorizedSession(credentials)), project_id


def setup_telemetry(app: FastAPI, service_name: str) -> TracerProvider | None:
    # `or`: CI and Cloud Run can pass unset variables as empty strings
    if (os.environ.get("OTEL_SDK_DISABLED") or "").lower() == "true":
        return None
    endpoint = os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT") or ""
    on_cloud_run = bool(os.environ.get("K_SERVICE"))

    attributes = {
        "service.name": os.environ.get("OTEL_SERVICE_NAME") or os.environ.get("K_SERVICE") or service_name,
        "service.version": os.environ.get("K_REVISION") or os.environ.get("APP_VERSION") or "dev",
    }
    exporter: OTLPSpanExporter | None = None
    if on_cloud_run and (not endpoint or "telemetry.googleapis.com" in endpoint):
        exporter, project_id = _google_exporter()
        if project_id:
            attributes["gcp.project_id"] = project_id  # the telemetry API needs it on every resource
    elif endpoint:
        exporter = OTLPSpanExporter()  # reads OTEL_EXPORTER_OTLP_* (endpoint, headers)

    provider = TracerProvider(resource=Resource.create(attributes))  # sampler from OTEL_TRACES_SAMPLER
    if exporter is not None:
        provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    FastAPIInstrumentor.instrument_app(app, tracer_provider=provider, excluded_urls="healthz")
    # Outgoing httpx calls join the request's trace, when the optional instrumentation is installed
    if importlib.util.find_spec("opentelemetry.instrumentation.httpx"):
        from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

        HTTPXClientInstrumentor().instrument(tracer_provider=provider)
    log.info("telemetry ready", extra={"exporting": exporter is not None})
    return provider

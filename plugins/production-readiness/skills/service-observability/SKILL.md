---
name: service-observability
description: Use when making a Python service on Google Cloud observable - OpenTelemetry traces exported to Cloud Trace, logs linked to traces, the few dashboards and alerts that matter, uptime checks and SLOs for Cloud Run. Also for "why is it slow" or "we found out from users" problems.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# Service observability

Know a service is broken before users tell you, and find out why quickly. On Cloud Run this needs three things: traces for where time goes, structured logs linked to those traces, and a small set of alerts on what users feel.

Builds on `production-readiness:structured-logging` and `production-readiness:api-service-setup`. For LLM calls, `llm-ops:langfuse-tracing` covers prompts, tokens and cost; this skill covers the service around them.

## Traces

1. Install: `uv add opentelemetry-sdk opentelemetry-exporter-otlp-proto-http opentelemetry-instrumentation-fastapi "google-auth[requests]"`, plus `opentelemetry-instrumentation-httpx` if the service calls other services with httpx.
2. Copy [telemetry.py](templates/telemetry.py) to `src/<pkg>/telemetry.py` and call `setup_telemetry(app, settings.app_name)` in `create_app()`, right after `setup_logging()`.
3. Copy [test_telemetry.py](templates/test_telemetry.py) to `tests/`. It checks that requests create spans and that log lines carry the trace ID, without exporting anything.
4. Give the Cloud Run service account the `roles/cloudtrace.agent` role.

How it behaves:

- **On Cloud Run** it exports to Google's OTLP endpoint (`telemetry.googleapis.com`) as the service account. No collector or sidecar needed.
- **Elsewhere** it exports only if `OTEL_EXPORTER_OTLP_ENDPOINT` is set (a local Jaeger, Grafana, Honeycomb). Tests and local runs create spans but send nothing.
- **Sampling**: Cloud Run passes a `traceparent` header, and the default parent-based sampler follows its decision. To control volume yourself, set `OTEL_TRACES_SAMPLER=parentbased_traceidratio` and `OTEL_TRACES_SAMPLER_ARG=0.1`.
- **Flushing**: spans are sent in batches. With request-based billing, Cloud Run throttles CPU between requests, so batches can be delayed; spans are flushed on shutdown. Use instance-based billing if traces must arrive promptly.
- **Custom spans** for work worth timing: `with trace.get_tracer(__name__).start_as_current_span("rank_results"):`. Don't wrap every function.
- **Langfuse** reuses the global tracer provider when one is set, so call `setup_telemetry()` before the first Langfuse call. Langfuse then exports only LLM spans to Langfuse, while Cloud Trace receives everything, including LLM span inputs and outputs. If prompts contain personal data, keep that in mind for who can read Cloud Trace.

## Alerts and dashboards

Cloud Run already records request count, latency, status codes, instance count, CPU and memory. Start from those; add custom metrics only for business signals you'd page on.

Create, in this order (Cloud Monitoring, or Terraform once you have more than one service):

1. **Uptime check** on `/healthz` every minute from several regions, alerting after 2 failures. For a private service, use an authenticated uptime check.
2. **Error rate**: 5xx responses above 2% of requests for 5 minutes.
3. **Latency**: p95 request latency above your target (start at 1 s, or longer for LLM endpoints) for 10 minutes.
4. **Error Reporting** notifications for new error groups (from `stack_trace` in logs).
5. **Saturation**: instance count near `max-instances`, or memory above 85%.

Send alerts to a channel you watch (email at minimum). An alert nobody acts on should be deleted or fixed.

**SLOs**, once the service has real traffic: define one availability SLO (for example 99.5% of requests without 5xx over 28 days) and one latency SLO in Cloud Monitoring's service monitoring, and alert on burn rate instead of raw thresholds.

## Investigating

- Slow request: find it in Cloud Trace by latency, open the waterfall, then jump to its logs (they share the trace ID).
- Errors: Error Reporting groups them; each links to the log entry and the trace.
- Sudden change: compare by `service.version` (the Cloud Run revision), which every span carries.

## Checklist

- [ ] `setup_telemetry()` in `create_app()`; service account has `roles/cloudtrace.agent`
- [ ] Logs carry trace IDs (`structured-logging` in place, `GOOGLE_CLOUD_PROJECT` set)
- [ ] `/healthz` excluded from tracing
- [ ] Uptime check and alerts for error rate, latency and new errors, sent to a watched channel
- [ ] Sampling decided for expected traffic
- [ ] Tests run without exporting

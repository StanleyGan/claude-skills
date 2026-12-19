---
name: langfuse-tracing
description: Use when adding observability to an LLM app with Langfuse - tracing LLM calls from OpenAI or Anthropic, nested spans for retrieval and tools, user and session ids, user feedback scores, and flushing in web servers. Langfuse Python SDK v5.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# Langfuse tracing

Trace every LLM request end to end (retrieval, prompt, model call, post-processing) so you can debug bad answers, track cost and latency, and attach user feedback and eval scores to the exact request.

Written for the Langfuse Python SDK v5 (`langfuse>=5`), which is built on OpenTelemetry. Before writing code, check the installed major (`uv pip show langfuse`); if it is older than v5, upgrade or confirm the API with the user, since v2 and v3 code differs.

## Setup

1. `uv add langfuse`
2. Add to `.env` and `.env.example`:
   ```
   LANGFUSE_PUBLIC_KEY=pk-lf-...
   LANGFUSE_SECRET_KEY=sk-lf-...
   LANGFUSE_BASE_URL=https://cloud.langfuse.com    # or https://us.cloud.langfuse.com, or a self-hosted URL
   ```
3. v5 reads `LANGFUSE_BASE_URL` first and falls back to `LANGFUSE_HOST`. Never set either to an empty string (an unset CI variable does this): the client then sends traces nowhere, with no error.
4. Without keys the client disables itself and the app runs normally. Tests and local runs need no Langfuse account.

## Trace the LLM call (provider-neutral)

Copy [llm.py](templates/llm.py) into the package. It exposes one `complete()` function and picks the provider from `LLM_PROVIDER` (`openai` or `anthropic`):

- **OpenAI**: `from langfuse.openai import OpenAI` is a drop-in replacement that records model, tokens, latency and cost automatically.
- **Anthropic**: the call is wrapped in `@observe(as_type="generation")` and reports model and token usage with `update_current_generation`. Current Claude models reject `temperature` and other sampling parameters, so the template sends none to Anthropic. For automatic capture instead, install `opentelemetry-instrumentation-anthropic` and call `AnthropicInstrumentor().instrument()` at startup; Langfuse picks up its spans.

Keep the rest of the app calling `complete()` so switching providers is a config change.

## Structure the trace

```python
from langfuse import get_client, observe, propagate_attributes

@observe(as_type="retriever", name="retrieve")
def retrieve(question: str, top_k: int = 4) -> list[Chunk]: ...

@observe(name="answer")
def answer(question: str, user_id: str, session_id: str) -> str:
    with propagate_attributes(user_id=user_id, session_id=session_id, tags=["rag"]):
        chunks = retrieve(question)
        return complete(build_prompt(question, chunks))
```

- `@observe` on each meaningful step gives a readable tree. Use `as_type` (`retriever`, `tool`, `agent`, `generation`, `embedding`, `guardrail`) so the UI groups steps correctly.
- `propagate_attributes` sets user id, session id, tags and metadata on every observation created inside it. Use it once at the request entry point.
- Don't trace secrets or full personal data. Pass `capture_input=False` on functions whose arguments are sensitive, and record a redacted summary with `get_client().update_current_span(input=...)`.

## User feedback

Capture the trace id while the request is active, return it to the client with the answer, and score it when feedback arrives:

```python
lf = get_client()

@observe(name="chat")
def chat(message: str) -> tuple[str, str | None]:
    reply = answer(message, ...)
    return reply, lf.get_current_trace_id()

def record_feedback(trace_id: str | None, liked: bool, comment: str | None = None) -> None:
    if trace_id:
        lf.create_score(trace_id=trace_id, name="user_feedback", value=1 if liked else 0,
                        data_type="BOOLEAN", comment=comment)
```

Store the trace id per message (in the response payload or UI state), never in a module-level global: concurrent users would overwrite each other.

## Flushing

Langfuse sends data in the background. Long-running servers need nothing extra. Short-lived processes (scripts, eval runs, serverless jobs, Cloud Run jobs) must call `get_client().flush()` before exit, or the last traces are lost. For FastAPI, call `get_client().shutdown()` in the lifespan shutdown hook.

## Checklist

- [ ] `langfuse>=5`, keys in env, app works without them
- [ ] All LLM calls go through one traced `complete()`; both providers supported
- [ ] `@observe` with `as_type` on retrieval, tools and other key steps
- [ ] `propagate_attributes` sets user id and session id at the entry point
- [ ] Sensitive inputs not captured, or redacted
- [ ] Trace id returned per response; feedback recorded with `create_score`
- [ ] `flush()` or `shutdown()` in short-lived processes

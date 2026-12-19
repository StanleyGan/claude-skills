"""Provider-neutral LLM call with Langfuse tracing.

Set LLM_PROVIDER to "openai" or "anthropic" and LLM_MODEL to the model id.
Langfuse is optional: without LANGFUSE_* keys tracing is a no-op.
"""

from __future__ import annotations

import os
from functools import cache
from typing import Any

from langfuse import get_client, observe

# `or` rather than a get() default: CI and some platforms pass unset variables as empty strings.
PROVIDER = os.environ.get("LLM_PROVIDER") or "openai"
MODEL = os.environ.get("LLM_MODEL") or ""
MAX_TOKENS = int(os.environ.get("LLM_MAX_TOKENS") or "16000")


@cache
def _openai() -> Any:
    from langfuse.openai import OpenAI  # drop-in client that traces every call

    return OpenAI()


@cache
def _anthropic() -> Any:
    from anthropic import Anthropic

    return Anthropic()


def complete(
    prompt: str,
    *,
    system: str = "",
    temperature: float | None = None,
    model: str | None = None,
    langfuse_prompt: Any = None,
) -> str:
    """Send one prompt and return the text reply.

    langfuse_prompt is the prompt object from Langfuse's get_prompt (see llm-ops:prompt-management);
    when set, the generation is linked to that prompt version.
    temperature applies to OpenAI only: current Claude models reject sampling parameters,
    so the Anthropic path ignores it (steer Claude with the prompt and output_config instead).
    """
    model = model or MODEL
    if not model:
        raise ValueError("Set LLM_MODEL or pass model=")
    if PROVIDER == "openai":
        return _complete_openai(prompt, system, temperature, model, langfuse_prompt)
    if PROVIDER == "anthropic":
        return _complete_anthropic(prompt, system, temperature, model, langfuse_prompt)
    raise ValueError(f"Unknown LLM_PROVIDER {PROVIDER!r}; use 'openai' or 'anthropic'")


def _complete_openai(prompt: str, system: str, temperature: float | None, model: str, langfuse_prompt: Any) -> str:
    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": prompt})
    kwargs: dict[str, Any] = {"model": model, "messages": messages, "max_completion_tokens": MAX_TOKENS}
    if temperature is not None:
        kwargs["temperature"] = temperature
    if langfuse_prompt is not None:
        kwargs["langfuse_prompt"] = langfuse_prompt  # read by the langfuse.openai wrapper, not sent to OpenAI
    response = _openai().chat.completions.create(**kwargs)
    return response.choices[0].message.content or ""


@observe(as_type="generation", name="anthropic-messages")
def _complete_anthropic(prompt: str, system: str, temperature: float | None, model: str, langfuse_prompt: Any) -> str:
    kwargs: dict[str, Any] = {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system
    response = _anthropic().messages.create(**kwargs)
    get_client().update_current_generation(
        model=model,
        model_parameters={"max_tokens": MAX_TOKENS},
        usage_details={"input": response.usage.input_tokens, "output": response.usage.output_tokens},
        prompt=langfuse_prompt,
    )
    if response.stop_reason == "refusal":
        raise RuntimeError(f"Model declined the request: {response.stop_details}")
    return "".join(block.text for block in response.content if block.type == "text")

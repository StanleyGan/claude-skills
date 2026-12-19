"""Prompts with Langfuse management and local fallbacks.

The DEFAULTS below live in git and are the source of truth for new prompts.
At runtime, get_prompt() serves the version labelled in Langfuse (default "production")
and falls back to DEFAULTS when Langfuse is not configured or unreachable.
Templates use Langfuse's {{variable}} syntax.
"""

from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass
from typing import Any

from langfuse import get_client

logger = logging.getLogger(__name__)

PROMPT_LABEL = os.environ.get("PROMPT_LABEL") or "production"
CACHE_TTL_SECONDS = int(os.environ.get("PROMPT_CACHE_TTL_SECONDS") or "300")

DEFAULTS: dict[str, str] = {
    "rag-system": (
        "You answer questions using only the provided context. "
        "If the context does not contain the answer, say you don't know."
    ),
    "rag-user": "Context:\n{{context}}\n\nQuestion: {{question}}",
}

_VAR = re.compile(r"\{\{\s*(\w+)\s*\}\}")


@dataclass
class Prompt:
    name: str
    template: str
    version: int | None  # None when served from DEFAULTS
    client: Any = None  # Langfuse prompt object, to link generations to this version

    def compile(self, **variables: str) -> str:
        missing = set(_VAR.findall(self.template)) - variables.keys()
        if missing:
            raise KeyError(f"Prompt {self.name!r} is missing variables: {sorted(missing)}")
        return _VAR.sub(lambda m: variables[m.group(1)], self.template)


def _langfuse_enabled() -> bool:
    return bool(os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY"))


def get_prompt(name: str) -> Prompt:
    """Return the labelled Langfuse version of a prompt, or the local default."""
    default = DEFAULTS[name]
    if _langfuse_enabled():
        try:
            client = get_client().get_prompt(
                name, label=PROMPT_LABEL, fallback=default, cache_ttl_seconds=CACHE_TTL_SECONDS
            )
            if not client.is_fallback:
                return Prompt(name=name, template=client.prompt, version=client.version, client=client)
        except Exception:
            logger.warning("Langfuse prompt %r unavailable; using local default", name, exc_info=True)
    return Prompt(name=name, template=default, version=None)

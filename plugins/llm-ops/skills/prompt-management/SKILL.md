---
name: prompt-management
description: Use when moving hardcoded LLM prompts into managed, versioned prompts with Langfuse - local defaults in git, labels for staging and production, caching, linking generations to prompt versions, and promoting a prompt only after it passes evals.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# Prompt management

Version prompts like code, but change them without a deploy: prompts live in Langfuse with `staging` and `production` labels, the repository keeps a default for each, and the app never breaks when Langfuse is down.

Related: `llm-ops:langfuse-tracing` (generations get linked to the prompt version) and `llm-ops:llm-evals` (the gate before promoting).

## How it fits together

1. **Repository defaults** in `prompts.py` are the starting point and the fallback.
2. **`sync_prompts.py`** pushes changed defaults to Langfuse as new versions labelled `staging`.
3. **Evals** run against `staging` (`PROMPT_LABEL=staging uv run python evals/run_eval.py`).
4. **Promote** the version to `production` in the Langfuse UI when it beats the baseline. The app picks it up within the cache TTL, with no deploy.
5. **Roll back** by moving the `production` label to the previous version.

## Setup

1. Copy [prompts.py](templates/prompts.py) to `src/<pkg>/prompts.py` and move every prompt string in the app into `DEFAULTS`, using `{{variable}}` placeholders.
2. Copy [sync_prompts.py](templates/sync_prompts.py) to `scripts/sync_prompts.py` and fix the import path.
3. Replace inline prompts with:
   ```python
   system = get_prompt("rag-system")
   user = get_prompt("rag-user")
   reply = complete(
       user.compile(context=ctx, question=q),
       system=system.compile(),
       langfuse_prompt=user.client,
   )
   ```
4. Passing `langfuse_prompt=` links the generation to the prompt version, so Langfuse shows quality and cost per version. `complete()` from `llm-ops:langfuse-tracing` handles both providers: OpenAI through the `langfuse.openai` wrapper, Anthropic through `update_current_generation`. `user.client` is `None` when the repository default was used, and then nothing is linked.
5. Add `PROMPT_LABEL` and `PROMPT_CACHE_TTL_SECONDS` to `.env.example`.

## Rules

- **Never edit `production` directly** in the UI for anything but a rollback; change the default in git, sync to `staging`, eval, promote.
- **Missing variables fail loudly**: `Prompt.compile` raises instead of sending a half-filled prompt.
- **Keep model settings out of prompt text**; if a prompt needs a specific model or effort, store it in the prompt's `config` and read it next to the template.
- **Fallbacks are logged**, so a silent switch to defaults in production is visible.
- Tests use `DEFAULTS` (no Langfuse keys in CI), so they stay offline and deterministic.

## Checklist

- [ ] No prompt strings left inline in application code
- [ ] Every prompt has a repository default and a Langfuse version
- [ ] `staging` and `production` labels in use; app reads `PROMPT_LABEL`
- [ ] Generations linked to prompt versions
- [ ] Evals gate promotion to `production`
- [ ] App works with Langfuse unset or down

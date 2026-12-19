---
name: llm-evals
description: Use when measuring the quality of an LLM or RAG app - building an eval dataset, retrieval accuracy, LLM-as-judge faithfulness and relevancy scores, comparing runs after prompt or model changes, and running evals on a schedule rather than in per-PR CI. Works with OpenAI or Anthropic.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# LLM evals

Unit tests check that code is correct; evals check that answers are good. LLM output varies, so evals score each answer and track averages across a fixed dataset, run by run.

## When to run evals

- After changing a prompt, model, temperature, chunking, retrieval or reranking.
- On a schedule (weekly) to catch drift from provider model updates.
- **Not in per-PR CI**: they cost money, take minutes, and are noisy. Use [eval.yml](templates/eval.yml), which runs on a schedule and on demand.

## Steps

1. **Build the dataset** in `evals/dataset.json`, following [dataset.example.json](templates/dataset.example.json). Start with 20 to 50 items drawn from real user questions. Include:
   - typical questions, with `ground_truth` and `expected_sources`
   - hard ones (multi-document, ambiguous wording)
   - unanswerable ones (`expected_sources: null`) to test that the app says it doesn't know
2. **Add the eval dependencies**: `uv add --dev python-dotenv langfuse anthropic` (add `openai` too if either the app or the judge uses it), so `uv sync --locked` in the workflow installs them.
3. **Copy [run_eval.py](templates/run_eval.py)** to `evals/run_eval.py` and wire `answer_question()` to the app's real pipeline. It must return the answer, the retrieved context, and the source ids.
4. **Pick the judge model** with `JUDGE_PROVIDER` and `JUDGE_MODEL`. Use a strong model, and ideally a different provider or model family than the app's, to reduce self-preference bias. Keep its settings fixed between runs. The template sends no temperature, since current Claude models and many newer OpenAI models reject it; it asks for JSON instead (structured outputs on Anthropic, JSON mode on OpenAI).
5. **Run a baseline** (`uv run python evals/run_eval.py`) and commit the summary. Every later change is compared against it.
6. Add a `make eval` target and the scheduled workflow.

## Metrics

| Metric | Question it answers | How |
| --- | --- | --- |
| Retrieval hit rate | Did we fetch a right document? | Any `expected_sources` id in the retrieved sources. Deterministic, no LLM |
| Faithfulness | Is the answer supported by the retrieved context? | LLM judge, 1 to 5 |
| Answer relevancy | Does it address the question and match the ground truth? | LLM judge, 1 to 5 |
| Abstention | For unanswerable items, did it decline? | LLM judge, pass or fail |

Report each metric's mean and the list of the worst items, since averages hide the failures you need to read. The template ranks items by their weakest metric after rescaling judge scores to 0 to 1, and records app errors per item instead of stopping the run. Add app-specific checks (format, length, citations present) as plain code before reaching for another judge.

## Make the judge trustworthy

- Ask for JSON with a short reason before the score; the template parses it and records parse failures instead of crashing.
- Spot-check: read 10 judged items by hand after any judge prompt change. If you disagree often, fix the rubric.
- Keep the judge prompt and model fixed while comparing app changes; change one thing at a time.

## With Langfuse

When `LANGFUSE_*` keys are set, each item runs inside a trace and its scores are attached with `create_score`, so you can open the exact trace behind a low score (see `llm-ops:langfuse-tracing`). For datasets stored in Langfuse, `get_client().run_experiment(name=..., data=dataset.items, task=..., evaluators=[...])` runs the same loop and groups results as a dataset run in the UI.

## Checklist

- [ ] Dataset of 20+ items, including unanswerable ones
- [ ] `answer_question()` calls the real pipeline
- [ ] Retrieval hit rate, faithfulness, relevancy, abstention reported
- [ ] Judge model and settings fixed, JSON output with reasons
- [ ] Baseline result committed; changes compared against it
- [ ] Scheduled and manual workflow, not per-PR CI
- [ ] Scores linked to traces when Langfuse is configured

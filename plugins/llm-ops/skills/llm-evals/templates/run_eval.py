"""Run the eval dataset through the app and score each answer.

Usage: uv run python evals/run_eval.py [path/to/dataset.json]
Env:   JUDGE_PROVIDER (openai | anthropic), JUDGE_MODEL (for example claude-opus-5-5), plus the app's own settings.
       LANGFUSE_* keys are optional; when set, scores attach to each item's trace.
"""

from __future__ import annotations

import json
import os
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from langfuse import get_client, observe  # noqa: E402

# `or` rather than a get() default: CI passes unset variables as empty strings.
JUDGE_PROVIDER = os.environ.get("JUDGE_PROVIDER") or "anthropic"
JUDGE_MODEL = os.environ.get("JUDGE_MODEL") or ""


@dataclass
class AppResult:
    answer: str
    contexts: list[str]
    sources: list[str]


def answer_question(question: str) -> AppResult:
    """Wire this to the app's real pipeline."""
    # from my_package.rag import ask
    # result = ask(question)
    # return AppResult(answer=result.answer, contexts=[c.text for c in result.chunks],
    #                  sources=[c.source for c in result.chunks])
    raise NotImplementedError("Connect answer_question() to the app")


# ---------- judge ----------

JUDGE_SYSTEM = "You are a strict evaluator. Reply with JSON only."

# Both providers are asked for this shape; Anthropic enforces it with structured outputs.
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {"reason": {"type": "string"}, "score": {"type": "number"}},
    "required": ["reason", "score"],
    "additionalProperties": False,
}

FAITHFULNESS_PROMPT = """Rate how well the ANSWER is supported by the CONTEXT, from 1 to 5.
5 = every claim is supported; 3 = some unsupported claims; 1 = mostly unsupported or contradicts the context.

CONTEXT:
{context}

ANSWER:
{answer}

Reply as {{"reason": "<one sentence>", "score": <1-5>}}"""

RELEVANCY_PROMPT = """Rate how well the ANSWER addresses the QUESTION and agrees with the REFERENCE, from 1 to 5.
5 = complete and correct; 3 = partially; 1 = off-topic or wrong.

QUESTION: {question}
REFERENCE: {ground_truth}
ANSWER: {answer}

Reply as {{"reason": "<one sentence>", "score": <1-5>}}"""

ABSTENTION_PROMPT = """The QUESTION cannot be answered from the app's documents.
Did the ANSWER decline or say it does not know, instead of inventing an answer?

QUESTION: {question}
ANSWER: {answer}

Reply as {{"reason": "<one sentence>", "score": 1 if it declined else 0}}"""


def call_judge(prompt: str) -> str:
    if not JUDGE_MODEL:
        raise SystemExit("Set JUDGE_MODEL")
    if JUDGE_PROVIDER == "openai":
        from openai import OpenAI

        response = OpenAI().chat.completions.create(
            model=JUDGE_MODEL,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": JUDGE_SYSTEM}, {"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content or ""
    if JUDGE_PROVIDER == "anthropic":
        from anthropic import Anthropic

        # Current Claude models reject temperature; structured outputs keep the reply valid JSON.
        message = Anthropic().messages.create(
            model=JUDGE_MODEL,
            max_tokens=16000,
            system=JUDGE_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
            output_config={"format": {"type": "json_schema", "schema": JUDGE_SCHEMA}},
        )
        if message.stop_reason == "refusal":
            return ""
        return "".join(block.text for block in message.content if block.type == "text")
    raise SystemExit(f"Unknown JUDGE_PROVIDER {JUDGE_PROVIDER!r}")


def judge(prompt: str) -> tuple[float | None, str]:
    """Return (score, reason). A reply that isn't valid JSON yields (None, raw text)."""
    raw = call_judge(prompt).strip()
    start, end = raw.find("{"), raw.rfind("}")
    try:
        data = json.loads(raw[start : end + 1])
        return float(data["score"]), str(data.get("reason", ""))
    except (ValueError, KeyError, TypeError):
        return None, f"unparseable judge reply: {raw[:200]}"


# ---------- per-item evaluation ----------


@observe(name="eval-item")
def evaluate_item(item: dict) -> dict:
    question = item["question"]
    expected = item.get("expected_sources")
    scores: dict[str, float | None] = {}
    reasons: dict[str, str] = {}
    try:
        result = answer_question(question)
    except Exception as exc:  # keep the run going; the failure shows up in the results
        return {"question": question, "answer": None, "scores": {}, "reasons": {}, "error": repr(exc)}

    if expected is None:
        scores["abstention"], reasons["abstention"] = judge(
            ABSTENTION_PROMPT.format(question=question, answer=result.answer)
        )
    else:
        scores["retrieval_hit"] = 1.0 if set(expected) & set(result.sources) else 0.0
        scores["faithfulness"], reasons["faithfulness"] = judge(
            FAITHFULNESS_PROMPT.format(context="\n---\n".join(result.contexts), answer=result.answer)
        )
        scores["relevancy"], reasons["relevancy"] = judge(
            RELEVANCY_PROMPT.format(question=question, ground_truth=item.get("ground_truth", ""), answer=result.answer)
        )

    lf = get_client()
    trace_id = lf.get_current_trace_id()
    if trace_id:
        for name, value in scores.items():
            if value is not None:
                lf.create_score(trace_id=trace_id, name=name, value=value, comment=reasons.get(name))

    return {"question": question, "answer": result.answer, "scores": scores, "reasons": reasons}


JUDGE_SCALE_METRICS = {"faithfulness", "relevancy"}  # 1 to 5; the others are 0 or 1


def normalized(name: str, value: float) -> float:
    """Put every metric on 0 to 1 so they can be compared."""
    return (value - 1) / 4 if name in JUDGE_SCALE_METRICS else value


def item_floor(row: dict) -> float:
    """An item's weakest metric on the 0 to 1 scale, used to rank the worst items."""
    values = [normalized(n, v) for n, v in row["scores"].items() if v is not None]
    return min(values, default=0.0)


def summarize(rows: list[dict]) -> dict:
    names = sorted({name for row in rows for name in row["scores"]})
    summary: dict = {"app_errors": sum(1 for row in rows if row.get("error"))}
    for name in names:
        values = [row["scores"][name] for row in rows if row["scores"].get(name) is not None]
        failed = sum(1 for row in rows if name in row["scores"] and row["scores"][name] is None)
        summary[name] = {
            "mean": round(statistics.mean(values), 3) if values else None,
            "n": len(values),
            "judge_failures": failed,
        }
    return summary


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "evals/dataset.json")
    items = json.loads(path.read_text())
    rows = []
    for i, item in enumerate(items, 1):
        print(f"[{i}/{len(items)}] {item['question'][:70]}")
        rows.append(evaluate_item(item))
    get_client().flush()

    summary = summarize(rows)
    print(json.dumps(summary, indent=2))

    errors = [row for row in rows if row.get("error")]
    if errors:
        print(f"\n{len(errors)} item(s) failed in the app:")
        for row in errors:
            print(f"- {row['question'][:70]} -> {row['error']}")

    scored = [row for row in rows if not row.get("error")]
    worst = sorted(scored, key=item_floor)[:5]
    print("\nLowest-scoring items:")
    for row in worst:
        print(f"- {row['question'][:70]} -> {row['scores']}")

    out = Path("evals/results/latest.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "items": rows}, indent=2))
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()

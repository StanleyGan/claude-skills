---
name: python-mlops-setup
description: Use when starting or auditing a Python project that needs production defaults - src layout, uv, ruff, pytest, GitHub Actions CI, Docker, Makefile - and, for LLM/RAG apps, evals and Langfuse tracing. Scaffolds new projects or reports gaps in existing ones.
metadata:
  status: experimental
  last-verified: "2026-12-19"
---

# Python MLOps Setup Skill

When the user invokes this skill, help them set up or improve their Python project following these best practices. Adapt to what already exists — don't overwrite existing config, offer to enhance it.

## How to use this skill

- **New project**: Walk through the checklist, setting up each component
- **Existing project**: Audit what's already in place, suggest improvements
- **LLM/RAG project**: Include Part 2 (evals + observability) in addition to the base setup

Ask the user which components they want before making changes.

---

# Part 1: Any Python Project

---

## 1. Project Organization

### Use a `src` layout with a Python package

```
├── app.py                          <- Entry point (web UI / API)
├── run.py                          <- Entry point (CLI)
├── src/<package_name>/             <- Library package
│   ├── __init__.py
│   ├── config.py                   <- All tunable parameters in one place
│   ├── models.py                   <- Data models / schemas
│   └── core.py                     <- Core business logic
├── tests/                          <- Unit tests
├── Makefile
├── Dockerfile
├── pyproject.toml
└── .github/workflows/ci.yml
```

### Why `src` layout?

- Prevents accidental imports from the working directory
- Forces proper package installation (`uv sync` / `pip install -e .`)
- Clean separation between entry points and library code

### Centralized config

Put all tunable parameters in `config.py`:

```python
# src/<package>/config.py
DATABASE_URL = "sqlite:///app.db"
MAX_RETRIES = 3
PAGE_SIZE = 50
DEBUG = False
```

Import from config everywhere — never hardcode values in business logic.

### pyproject.toml with hatch build

```toml
[project]
name = "my-project"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [...]

[dependency-groups]
dev = ["pytest>=8.0", "ruff>=0.11"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/<package_name>"]
```

### .gitignore essentials

```gitignore
# Environment
.env
.venv/
__pycache__/

# Build
*.egg-info/
dist/

# IDE
.idea/
.vscode/

# Data (add project-specific dirs)
*.db
*.sqlite3
```

---

## 2. Code Quality & Linting

### Ruff setup

Ruff replaces flake8, isort, pyupgrade, and black in a single fast tool.

```toml
# pyproject.toml
[tool.ruff]
target-version = "py311"
line-length = 120

[tool.ruff.lint]
select = [
    "E",   # pycodestyle errors
    "F",   # pyflakes
    "I",   # isort (import sorting)
    "UP",  # pyupgrade (modern Python syntax)
]

[tool.ruff.lint.per-file-ignores]
"scripts/*" = ["E402"]       # scripts that configure env before imports

[tool.ruff.lint.isort]
known-first-party = ["<package_name>"]
```

### Commands

```bash
# Check
ruff check .
ruff format --check .

# Auto-fix
ruff check --fix .
ruff format .
```

### Pattern: dotenv before imports

When entry points need env vars loaded before library imports:

```python
from dotenv import load_dotenv
load_dotenv()

from my_package.module import something  # noqa: E402
```

This ensures env vars are available when modules initialize clients at import time.

---

## 3. Testing

### Principles

- **Tests must be offline** — no API keys, no network calls, no external database
- Test pure functions and data transformations
- Mock external services at the boundary
- Test edge cases: `None`, empty inputs, unexpected types

### Structure

```
tests/
├── test_config.py       <- Config sanity checks (values are positive, non-empty)
├── test_core.py         <- Core business logic
└── test_utils.py        <- Helper / utility functions
```

### What to test

| Layer | What to test | Example |
|-------|-------------|---------|
| Config | Values are sane | `MAX_RETRIES > 0`, `PAGE_SIZE > 0` |
| Data processing | Loading, parsing, transforming | Correct output shape, metadata preserved |
| Formatting | Output building | Function output matches expected format |
| Utilities | Helpers, converters | Edge cases, type handling |
| **Not unit-tested** | External API behavior | Use integration tests or eval pipelines |

### Running

```bash
uv run pytest tests/ -v
```

---

## 4. CI/CD with GitHub Actions

### Workflow: lint + test on every push/PR

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v7
        with:
          python-version: "3.11"
      - run: uv sync --frozen
      - run: uv run ruff check .
      - run: uv run ruff format --check .

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v7
        with:
          python-version: "3.11"
      - run: uv sync --frozen
      - run: uv run pytest tests/ -v
```

### Key decisions

- **Use `actions/checkout@v5`** and **`astral-sh/setup-uv@v7`** (or latest) to avoid Node.js deprecation warnings
- **`uv sync --frozen`** ensures CI uses the exact lockfile versions
- **Separate lint and test jobs** — they run in parallel and fail independently
- **Don't run slow/paid tasks in CI** (API calls, evals, load tests) — use scheduled or on-demand workflows instead

### For non-uv projects (pip)

Replace the uv steps:

```yaml
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install -e ".[dev]"
      - run: pytest tests/ -v
```

---

## 5. Docker Containerization

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Install dependencies first (cached layer)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Copy source code
COPY README.md src/ app.py ./

# Install the project itself
RUN uv sync --frozen --no-dev

EXPOSE 8000

CMD ["uv", "run", "python", "app.py"]
```

### Key patterns

- **Two-stage dependency install** — `COPY pyproject.toml uv.lock` then `COPY src/` — so the dependency layer is cached when only code changes
- **`--no-dev`** — don't install test/lint dependencies in production
- **`--frozen`** — use exact lockfile versions

### .dockerignore

```
.git/
.venv/
__pycache__/
*.egg-info/
.env
tests/
.github/
```

### Run

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 -e MY_API_KEY my-app
```

---

## 6. Makefile

A Makefile provides a consistent interface for all common operations:

```makefile
.PHONY: install serve test lint format ci docker-build docker-run clean

install:
	uv sync

serve:
	uv run python app.py

test:
	uv run pytest tests/ -v

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

ci: lint test

docker-build:
	docker build -t my-app .

docker-run:
	docker run --rm -p 8000:8000 my-app

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -rf dist/ *.egg-info/
```

Add project-specific targets as needed (e.g., `ingest`, `migrate`, `eval`).

---

# Part 2: LLM / RAG Applications

These sections apply when building applications that use LLMs (chatbots, RAG systems, AI agents, etc.).

---

## 7. Evaluation Pipeline

### Why evals, not unit tests, for LLM quality

Unit tests check code correctness. Evals check output quality. LLM outputs are non-deterministic, so you need scoring metrics instead of exact assertions.

### Three metrics for RAG

| Metric | What it measures | Method |
|--------|-----------------|--------|
| **Retrieval accuracy** | Did we find the right documents? | Check if expected source is in retrieved chunks |
| **Faithfulness** | Is the answer grounded in context? | LLM-as-judge (1-5 scale) |
| **Answer relevancy** | Does the answer address the question? | LLM-as-judge (1-5 scale) |

### Dataset format

```json
[
  {
    "question": "What are the early symptoms?",
    "ground_truth": "Early symptoms include...",
    "expected_sources": ["symptoms.txt", "overview.txt"]
  }
]
```

- `expected_sources` is a list — a question may be answerable from multiple documents
- Set to `null` for questions that should be unanswerable (tests the "I don't know" behavior)

### LLM-as-judge pattern

```python
def judge(prompt: str) -> dict:
    client = OpenAI()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,  # deterministic judging
    )
    return json.loads(response.choices[0].message.content)
```

### Don't run evals in CI

Evals hit paid APIs, are slow, and non-deterministic. Run them:
- **On-demand** — when you change prompts, chunking, or retrieval logic
- **Scheduled** — weekly cron job in GitHub Actions with API keys in secrets

```yaml
# .github/workflows/eval.yml
name: Eval (scheduled)

on:
  schedule:
    - cron: '0 6 * * 1'  # Weekly on Monday 6am UTC
  workflow_dispatch:       # Manual trigger

jobs:
  eval:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v7
        with:
          python-version: "3.11"
      - run: uv sync --frozen
      - run: uv run python evals/run_eval.py
    env:
      OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
      LANGFUSE_PUBLIC_KEY: ${{ secrets.LANGFUSE_PUBLIC_KEY }}
      LANGFUSE_SECRET_KEY: ${{ secrets.LANGFUSE_SECRET_KEY }}
      LANGFUSE_HOST: https://cloud.langfuse.com
```

---

## 8. Observability with Langfuse

### Setup

1. Install: `uv add langfuse`
2. Add to `.env`:
   ```
   LANGFUSE_PUBLIC_KEY=pk-...
   LANGFUSE_SECRET_KEY=sk-...
   LANGFUSE_HOST=https://cloud.langfuse.com
   ```
3. Langfuse is a no-op when keys are missing — the app works without it.

### Tracing with `@observe`

Use `from langfuse import observe` and `from langfuse.openai import OpenAI` (drop-in replacement):

```python
from langfuse import get_client, observe
from langfuse.openai import OpenAI  # auto-traces all OpenAI calls

@observe(as_type="retriever", name="retrieve_documents")
def retrieve(collection, question, top_k=4):
    ...

@observe(name="generate_answer")
def generate_answer(question, context, history=None):
    client = OpenAI()  # calls are auto-traced
    ...

@observe(name="rag_pipeline")
def ask(question):
    retrieved = retrieve(...)     # nested span
    answer = generate_answer(...) # nested span
    get_client().flush()          # ensure traces are sent
    return answer
```

### Key patterns

- **`as_type="retriever"`** on retrieval functions — shows them as retriever spans in Langfuse
- **Named spans** (`name="..."`) for readable trace trees
- **`flush()`** after request completion in long-running apps (web servers)
- **`from langfuse.openai import OpenAI`** instead of `from openai import OpenAI` — automatically captures model, tokens, latency

### User feedback

Capture thumbs up/down from the UI and link to traces:

```python
last_trace_id = None

@observe(name="respond")
def respond(message, history):
    global last_trace_id
    answer = ...
    last_trace_id = langfuse.get_current_trace_id()
    langfuse.flush()
    return answer

def handle_feedback(data: gr.LikeData):
    if last_trace_id:
        langfuse.create_score(
            trace_id=last_trace_id,
            name="user_feedback",
            value=1 if data.liked else 0,
        )
        langfuse.flush()

# Wire up in Gradio (must be inside Blocks context)
with gr.Blocks() as demo:
    chat = gr.ChatInterface(fn=respond, ...)
    chat.chatbot.like(handle_feedback, None, None)
```

### Prompt management

Manage prompts in the Langfuse dashboard instead of hardcoding:

```python
def get_prompts():
    try:
        system_obj = langfuse.get_prompt("rag-system-prompt")
        user_obj = langfuse.get_prompt("rag-user-prompt")
        return system_obj.compile(), user_obj.prompt, user_obj
    except Exception:
        return _DEFAULT_SYSTEM_PROMPT, _DEFAULT_USER_TEMPLATE, None
```

- Create text prompts in Langfuse with `{{variable}}` mustache syntax
- Label as "production" for `get_prompt()` to pick up
- Pass the prompt object to OpenAI via `langfuse_prompt=prompt_obj` to track usage metrics
- Local defaults ensure the app works without Langfuse

### Pushing eval scores to Langfuse

```python
@observe(name="eval_question")
def eval_single_question(collection, item, index, total):
    # ... run pipeline + judge ...
    trace_id = langfuse.get_current_trace_id()
    if trace_id:
        langfuse.create_score(trace_id=trace_id, name="retrieval", value=score)
        langfuse.create_score(trace_id=trace_id, name="faithfulness", value=score)
        langfuse.create_score(trace_id=trace_id, name="relevancy", value=score)
```

---

## 9. Checklists

### Any Python project

- [ ] `src/<package>/` layout with `pyproject.toml` (hatch build)
- [ ] Centralized `config.py` for tunable parameters
- [ ] `.gitignore` covering `.env`, `.venv/`, `__pycache__/`
- [ ] Ruff configured (E, F, I, UP rules)
- [ ] Type hints on function signatures
- [ ] Offline unit tests with pytest
- [ ] Config sanity tests
- [ ] Edge case tests (None, empty, unexpected types)
- [ ] GitHub Actions CI: lint + test on push/PR
- [ ] Latest action versions (checkout@v5, setup-uv@v7)
- [ ] `uv sync --frozen` in CI
- [ ] Makefile with install, serve, test, lint, format targets
- [ ] Two-stage Dockerfile (deps first, code second)
- [ ] `.dockerignore` excluding tests, .env, .git
- [ ] Env vars passed at runtime, not baked into image
- [ ] `README.md` with quick start and architecture overview

### Additional for LLM / RAG applications

- [ ] Eval dataset with questions, ground truth, expected sources
- [ ] LLM-as-judge scoring (faithfulness, relevancy)
- [ ] Retrieval accuracy metric
- [ ] Evals run on-demand or scheduled, not in CI
- [ ] Langfuse (or equivalent) for tracing
- [ ] `@observe` decorators on key functions
- [ ] `from langfuse.openai import OpenAI` for auto-tracing
- [ ] `flush()` after requests in web servers
- [ ] User feedback scores linked to traces
- [ ] Prompt management with local fallbacks
- [ ] Graceful no-op when observability keys are not set
- [ ] Eval scores pushed to observability platform

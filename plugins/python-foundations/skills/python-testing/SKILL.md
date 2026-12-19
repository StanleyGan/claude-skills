---
name: python-testing
description: Use when adding or improving a pytest suite for a Python project - offline unit tests, fixtures, mocking external services at the boundary, coverage, and separating slow integration tests. Also use to audit an existing test suite for gaps.
metadata:
  status: experimental
  last-verified: "2026-12-19"
---

# Python testing

Build a pytest suite that runs offline in seconds, so it can gate every pull request.

## Principles

- **Offline by default**: unit tests need no API keys, network or external database. Anything that does is marked `@pytest.mark.integration` and excluded from the default run.
- **Mock at the boundary**: replace the HTTP client, SDK client or DB session where your code calls it, not deep inside libraries. Prefer passing clients in (dependency injection) so tests hand in a fake.
- **Test behaviour, not implementation**: assert on outputs and side effects at the public function, so refactors don't break tests.
- **Edge cases first**: `None`, empty input, wrong types, boundary values, and the error paths.
- **LLM output quality is not a unit test**: test the code around the model (prompt building, parsing, retries). Judge answer quality with the `llm-ops:llm-evals` skill.

## Pick a mode

- **Scaffold**: create `tests/`, the shared [conftest.py](templates/conftest.py), and [test_config.py](templates/test_config.py), then one test module per core module.
- **Audit**: run `uv run pytest --cov=src --cov-report=term-missing`, then report untested modules, tests that hit the network (run once with networking blocked, see conftest), and slow tests (`--durations=10`). Propose specific tests for the riskiest gaps first.

## Layout

```
tests/
├── conftest.py          <- shared fixtures, network guard
├── test_config.py       <- settings are sane
├── test_<module>.py     <- one file per module in src/<package>/
└── integration/         <- marked tests that need real services
```

## What to test

| Layer | What to assert | Example |
| --- | --- | --- |
| Config | Values are sane and env overrides work | `MAX_RETRIES > 0`; `monkeypatch.setenv` changes the value after reload |
| Parsing and transforms | Output shape, preserved fields, bad input raises | Loader keeps metadata; malformed row raises `ValueError` |
| Business rules | Each branch and boundary | Discount at exactly the threshold |
| Clients | Your retry, timeout and error mapping, with a fake client | Third 500 raises `UpstreamError` |
| Prompt code | Prompt assembly and response parsing | Missing JSON key yields a clear error |

## Patterns

- `monkeypatch.setenv` plus `importlib.reload(config)` to test env-driven settings, with a fixture that restores the env and reloads config afterwards (see [test_config.py](templates/test_config.py)).
- `pytest.mark.parametrize` for tables of inputs and expected outputs.
- `tmp_path` for file IO instead of fixtures on disk.
- `freezegun` or an injected clock for time-dependent logic.
- For HTTP, `respx` (httpx) or `responses` (requests) to stub calls without a network.

## Commands

```bash
uv run pytest -m "not integration"                       # default, used in CI
uv run pytest --cov=src --cov-report=term-missing        # coverage report
uv run pytest -m integration                             # needs real services and keys
uv run pytest --durations=10                             # find slow tests
```

Set a coverage floor once the suite is stable (`--cov-fail-under=80` in CI); don't start with one on a new suite.

## Checklist

- [ ] `tests/conftest.py` blocks real network calls in unit tests
- [ ] Config sanity tests
- [ ] Each core module has a test file covering edge cases and error paths
- [ ] External services faked at the boundary
- [ ] Integration tests marked and excluded from the default run
- [ ] Suite runs in under a minute; `make test` and CI use the same command

---
name: python-project-setup
description: Use when creating a new Python project or auditing an existing one's layout and tooling - src layout, uv, pyproject.toml, ruff, mypy, Makefile, .gitignore, centralized config. Scaffolds new projects or reports gaps in existing ones without overwriting.
metadata:
  status: experimental
  last-verified: "2026-12-19"
---

# Python project setup

Set up a Python project with a `src` layout, `uv` for dependencies, `ruff` for lint and format, `mypy` for types, and a Makefile as the single entry point for common commands.

Related skills: `python-testing` (pytest suite), `delivery:github-actions-ci` (CI), `delivery:docker-packaging` (container).

## Pick a mode

- **Scaffold**: the folder has no `pyproject.toml`. Ask for the package name and whether the project has a web/API entry point, a CLI, or both. Then create everything below.
- **Audit**: the project exists. Compare it against the checklist at the end, report each gap in a short table (item, current state, proposed change), and ask which to apply. Never overwrite an existing config file wholesale; merge the missing keys into it.

## Before writing files

Check the latest stable versions and use them, since the templates' pins age:

- `uv --version` locally, or the latest release of astral-sh/uv
- Latest `ruff`, `mypy`, `pytest` on PyPI (`uv add --dev ruff` picks the latest automatically)
- Default to the newest Python minor that the project's key dependencies support; `requires-python` should not go below 3.12 for new projects

## Layout

```
├── src/<package>/
│   ├── __init__.py
│   ├── config.py        <- every tunable value, read from env with defaults
│   └── ...              <- core logic, models, clients
├── tests/
├── app.py / cli.py      <- thin entry points that import from the package
├── pyproject.toml
├── uv.lock              <- committed
├── Makefile
├── .env.example         <- every env var the app reads, with dummy values
└── .gitignore
```

Why `src`: it stops tests from importing the working directory by accident and forces the package to be installed (`uv sync`), which matches how it runs in production.

## Steps

1. `uv init --package <name>` if starting from nothing, then reshape to the layout above.
2. Copy and adapt the templates in this skill's `templates/` folder:
   - [pyproject.toml](templates/pyproject.toml): project metadata, dev dependency group, ruff and mypy config. Replace `my_package` and `my-project`.
   - [config.py](templates/config.py): settings read from environment variables with typed defaults. Put every tunable value here; business logic imports from it and never hardcodes.
   - [Makefile](templates/Makefile): `install`, `lint`, `format`, `typecheck`, `test`, `ci`. Add project targets (`serve`, `migrate`, `eval`) as needed.
   - [gitignore](templates/gitignore): save as `.gitignore`.
3. Create `.env.example` listing every variable `config.py` reads. Real `.env` stays git-ignored.
4. `uv add --dev ruff mypy pytest pytest-cov` so the lockfile holds current versions.
5. Run `make ci` and fix what it reports before finishing.

## Conventions

- **Config from env**: `config.py` reads `os.environ` with defaults, so the same image runs in every environment. Load `.env` only in entry points (`from dotenv import load_dotenv; load_dotenv()` before importing the package, with `# noqa: E402` on the imports that follow).
- **Type hints** on every public function signature. mypy runs in CI; start non-strict and tighten per module.
- **Entry points stay thin**: parse input, call the package, format output.
- **Secrets** never in code, config defaults, or committed files.

## Checklist

- [ ] `src/<package>/` layout, installed via `uv sync`
- [ ] `pyproject.toml` with `[dependency-groups] dev`, hatchling build, `requires-python`
- [ ] `uv.lock` committed
- [ ] `config.py` holds all tunables, read from env with defaults
- [ ] `.env.example` lists every env var; `.env` is git-ignored
- [ ] ruff lint (E, F, I, UP, B) and format configured
- [ ] mypy configured and passing
- [ ] Makefile with `install`, `lint`, `format`, `typecheck`, `test`, `ci`
- [ ] README with quick start (`make install`, `make ci`, how to run)

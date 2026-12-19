---
name: github-actions-ci
description: Use when adding or auditing GitHub Actions CI for a Python repo - lint, type check and test jobs on every pull request, uv caching, concurrency, least-privilege permissions, pinned action versions and Dependabot updates.
metadata:
  status: experimental
  last-verified: "2026-12-19"
---

# GitHub Actions CI

Add a CI workflow that runs the same checks as `make ci` on every pull request and push to `main`, fast enough that nobody is tempted to skip it.

## Pick a mode

- **Scaffold**: copy [ci.yml](templates/ci.yml) to `.github/workflows/ci.yml` and [dependabot.yml](templates/dependabot.yml) to `.github/dependabot.yml`, then adapt.
- **Audit**: read every file in `.github/workflows/`, then report against the checklist below: outdated action majors, missing `permissions`, no lockfile enforcement, no concurrency, secrets used in `pull_request` jobs, slow or paid steps running on every push.

## Before writing files

Action versions in the templates age. Check the latest major tag of each action used (for example `git ls-remote --tags https://github.com/actions/checkout.git`) and use it. As of the last-verified date: `actions/checkout@v7`, `astral-sh/setup-uv@v7`.

## How the template is built

- **Three parallel jobs** (`lint`, `typecheck`, `test`) so failures are reported separately and the slowest job sets the wall time.
- **`uv sync --locked`** fails if `uv.lock` is out of date with `pyproject.toml`, so CI tests exactly what was locked.
- **`setup-uv` with `enable-cache: true`** caches downloaded packages keyed on the lockfile.
- **`concurrency`** groups pull request runs by branch, so a new push cancels the old run, and groups `main` runs by commit, so no merged commit loses its result (GitHub would otherwise cancel a queued run when a newer one joins its group).
- **`permissions: contents: read`** at the top; grant more per job only where needed.
- **Same commands as the Makefile**, so local and CI results match.

## Keep out of per-PR CI

Paid, slow or flaky work runs on a schedule or by hand (`workflow_dispatch`) instead: LLM evals (see `llm-ops:llm-evals`), load tests, integration tests against real services, full Docker image scans.

## Adapting

- **Python version matrix**: only for libraries that promise several versions. Apps test the one version they deploy.
- **Services** (Postgres, Redis): add a `services:` block to the test job and point `DATABASE_URL` at it.
- **Monorepo**: add `paths:` filters per workflow.
- **Docker**: add the build check job from `delivery:docker-packaging`.
- **Branch protection**: after the first green run, require the `lint`, `typecheck` and `test` checks on `main` (Settings > Branches). Tell the user; this needs repo admin rights.

## Checklist

- [ ] Workflow runs on `pull_request` and `push` to `main`
- [ ] Latest major of every action
- [ ] Top-level `permissions: contents: read`
- [ ] `concurrency` cancels superseded pull request runs, not `main` runs
- [ ] `uv sync --locked` and uv cache enabled
- [ ] Lint, typecheck and test as separate jobs, same commands as `make ci`
- [ ] No secrets needed for the per-PR jobs
- [ ] Dependabot keeps actions and Python dependencies current
- [ ] Required status checks set on `main`

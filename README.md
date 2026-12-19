# stan-dev-skills

A Claude Code plugin marketplace of software engineering skills that have earned their place in real projects: project setup, delivery, LLM ops and production readiness.

## Install

In Claude Code, add the marketplace once:

```
/plugin marketplace add StanleyGan/claude-skills
```

Then install the plugins a project needs:

```
/plugin install python-foundations@stan-dev-skills
/plugin install delivery@stan-dev-skills
/plugin install llm-ops@stan-dev-skills
```

Skills run as `/<plugin>:<skill>` (for example `/delivery:github-actions-ci`), and Claude also uses them on its own when a task matches their description. Get updates with `/plugin marketplace update stan-dev-skills`.

## Plugins

| Plugin | Skill | What it does | Status |
| --- | --- | --- | --- |
| python-foundations | [python-project-setup](plugins/python-foundations/skills/python-project-setup/SKILL.md) | src layout, uv, ruff, mypy, Makefile, env-based config | experimental |
| python-foundations | [python-testing](plugins/python-foundations/skills/python-testing/SKILL.md) | Offline pytest suite, network guard, mocking at the boundary | experimental |
| delivery | [github-actions-ci](plugins/delivery/skills/github-actions-ci/SKILL.md) | Lint, typecheck and test jobs, uv cache, Dependabot | experimental |
| delivery | [docker-packaging](plugins/delivery/skills/docker-packaging/SKILL.md) | Multi-stage uv image, non-root, Cloud Run ready | draft |
| llm-ops | [llm-evals](plugins/llm-ops/skills/llm-evals/SKILL.md) | Eval dataset, retrieval and LLM-judge metrics, scheduled runs | draft |
| llm-ops | [langfuse-tracing](plugins/llm-ops/skills/langfuse-tracing/SKILL.md) | Langfuse v5 tracing for OpenAI and Anthropic, user feedback | draft |

**Upgrading from 0.1:** `python-mlops-setup` was split into the six skills above. Run `/plugin marketplace update stan-dev-skills`, then install `delivery` and `llm-ops` alongside `python-foundations` to keep the same coverage.

Each skill ships its config files in `templates/` and test prompts in `evals/evals.json`. Planned: `production-readiness` and `web-foundations`. Status labels and the bar for "proven" are in [docs/STANDARDS.md](docs/STANDARDS.md).

## Use in claude.ai

Skills keep portable frontmatter, so any skill folder can be zipped and uploaded to claude.ai as a custom skill.

## Contributing a skill

See [docs/STANDARDS.md](docs/STANDARDS.md#adding-a-skill). Before pushing, run:

```
python scripts/validate_skills.py
claude plugin validate .
```

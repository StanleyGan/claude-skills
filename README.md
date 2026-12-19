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
```

Skills run as `/<plugin>:<skill>` (for example `/python-foundations:python-mlops-setup`), and Claude also uses them on its own when a task matches their description. Get updates with `/plugin marketplace update stan-dev-skills`.

## Plugins

| Plugin | Skills | Status |
| --- | --- | --- |
| [python-foundations](plugins/python-foundations) | [python-mlops-setup](plugins/python-foundations/skills/python-mlops-setup/SKILL.md): src layout, uv, ruff, pytest, CI, Docker, Makefile, and LLM/RAG evals and Langfuse tracing | experimental |

Planned: `delivery`, `llm-ops`, `production-readiness` and `web-foundations`. Status labels and the bar for "proven" are in [docs/STANDARDS.md](docs/STANDARDS.md).

## Use in claude.ai

Skills keep portable frontmatter, so any skill folder can be zipped and uploaded to claude.ai as a custom skill.

## Contributing a skill

See [docs/STANDARDS.md](docs/STANDARDS.md#adding-a-skill). Before pushing, run:

```
python scripts/validate_skills.py
claude plugin validate .
```

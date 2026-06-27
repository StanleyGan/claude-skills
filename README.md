# Claude Skills

Reusable skills for Claude Code that set up and improve projects with battle-tested defaults.

## Available Skills

| Skill | Command | Description |
|-------|---------|-------------|
| [Python MLOps Setup](skills/python-mlops-setup/SKILL.md) | `/python-mlops-setup` | Production-ready Python project: src layout, ruff, pytest, CI/CD, Docker, and optionally LLM/RAG tooling (evals, Langfuse) |

## Quick Start

Run this inside Claude Code in any project:

```
/install-skill github.com/StanleyGan/claude-skills
```

Select the skill you want to install. Then invoke it with the command listed above.

## Creating a Skill

1. Create a directory under `skills/` (e.g. `skills/my-skill/`)
2. Add a `SKILL.md` with frontmatter:

```yaml
---
name: my-skill
description: What this skill does
command: my-command
---
```

3. Write the skill instructions below the frontmatter
4. Push — the next invocation pulls the latest version automatically

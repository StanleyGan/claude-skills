# Claude Skills

A collection of reusable Claude Code skills for setting up and improving projects.

## Available Skills

| Skill | Command | Description |
|-------|---------|-------------|
| [Python MLOps Setup](skills/python-mlops-setup.md) | `/python-mlops-setup` | Production-ready Python project: src layout, ruff, pytest, CI/CD, Docker, and optionally LLM/RAG tooling |

## Installation

In any project, run inside Claude Code:

```
/install-skill github.com/StanleyGan/claude-skills
```

You'll be prompted to select which skill to install.

## Adding New Skills

1. Create a new `.md` file in `skills/`
2. Add frontmatter with `name`, `description`, and `command`
3. Push to the repo

Example frontmatter:

```yaml
---
name: my-new-skill
description: What this skill does
command: my-command
---
```

## Iterating

Edit any skill file and push. Next time you use the skill in a project, it pulls the latest version.

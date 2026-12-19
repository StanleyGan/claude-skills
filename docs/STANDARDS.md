# Skill standards

Every skill in this repository meets these rules. `scripts/validate_skills.py` checks the ones marked **(CI)** on every pull request.

## Frontmatter

- Only portable fields, so a skill works in Claude Code and can be zipped and uploaded to claude.ai: `name`, `description`, `allowed-tools`, `license`, `compatibility`, `metadata`. **(CI)**
- `name` matches the folder name: lowercase letters, digits and hyphens, at most 64 characters. **(CI)**
- `description` leads with the job and when to use it ("Use when setting up GitHub Actions CI for a Python repo..."), at most 1024 characters, no angle brackets. **(CI)**
- `metadata.status` is `draft`, `experimental` or `proven`, and `metadata.last-verified` is the date the skill was last checked against current tools. **(CI)**

```yaml
---
name: github-actions-ci
description: Use when adding or auditing GitHub Actions CI for a Python repo - lint, type check, tests, caching, pinned action versions.
metadata:
  status: draft
  last-verified: "2026-12-19"
---
```

## Structure

```
plugins/<plugin>/skills/<skill>/
├── SKILL.md         <- steps and decisions, under 500 lines (CI warns above that)
├── references/      <- long reference material, loaded only when needed
├── templates/       <- files to copy into a project (ci.yml, Dockerfile, pyproject.toml)
├── scripts/         <- helpers Claude runs rather than reads
└── evals/evals.json <- 3 to 5 test prompts and what a good result must contain
```

- Relative links in `SKILL.md` point at files that exist. **(CI)**
- Config files live in `templates/`, not as long code blocks in the prose.

## Behaviour

- Setup skills support two modes: **scaffold** a new project, or **audit** an existing one (report gaps, then offer fixes without overwriting).
- Ask before changes that touch many files, and say which choices were made.
- Version-sensitive values (action versions, base images, SDK calls) tell Claude to check the latest release before writing them.
- LLM skills are provider-neutral: show OpenAI and Anthropic examples side by side.
- Deployment skills target Google Cloud (Cloud Run, Artifact Registry, Secret Manager, Workload Identity Federation).

## Lifecycle

| Status | Meaning | To move up |
| --- | --- | --- |
| draft | Written, not yet used for real | Used end to end in one real project |
| experimental | Used once, notes captured | Used in a second project, and its evals pass |
| proven | Reliable across projects | Re-verified at least every 6 months, or it drops back to experimental |

Evals run with Anthropic's `skill-creator` plugin, which compares results with and without the skill.

## Adding a skill

1. Pick the plugin it belongs to under `plugins/`, or create a new plugin folder with a `.claude-plugin/plugin.json` and list it in `.claude-plugin/marketplace.json`.
2. Create `skills/<skill-name>/SKILL.md` with the frontmatter above and `status: draft`.
3. Run `python scripts/validate_skills.py` and `claude plugin validate .`.
4. Bump the plugin's `version` in its `plugin.json` so installed copies update.

## Community plugins

Plugins from other repositories can be listed in `.claude-plugin/marketplace.json` with a `github` or `git-subdir` source pinned to a `sha`, and a description starting `[community, trial]`. Before listing one, review it as described in [COMMUNITY-REVIEW.md](COMMUNITY-REVIEW.md) and add a row there: read in full whatever runs automatically (hooks, MCP servers, agents, commands) and every script its skills run, and scan the skill text for risky instructions. Remove it if it hasn't helped in two projects (see `docs/USAGE.md`). Bump the `sha` deliberately, after reviewing what changed and updating its row.

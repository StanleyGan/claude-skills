# dev-essential-skills

A Claude Code plugin marketplace of software engineering skills that have earned their place in real projects: project setup, delivery, LLM ops and production readiness.

## Install

In Claude Code, add the marketplace once:

```
/plugin marketplace add StanleyGan/claude-skills
```

Then install the plugins a project needs:

```
/plugin install python-foundations@dev-essential-skills
/plugin install delivery@dev-essential-skills
/plugin install llm-ops@dev-essential-skills
```

Other plugins: `web-foundations`, `production-readiness`, `meta`, and the community plugins below.

New here? [docs/SKILLS-GUIDE.md](docs/SKILLS-GUIDE.md) explains what installing a plugin does, how to use the skills, which plugins fit which project, and what every skill does in plain words.

Skills run as `/<plugin>:<skill>` (for example `/delivery:github-actions-ci`), and Claude also uses them on its own when a task matches their description. Get updates with `/plugin marketplace update dev-essential-skills`.

## Plugins

| Plugin | Skill | What it does | Status |
| --- | --- | --- | --- |
| python-foundations | [python-project-setup](plugins/python-foundations/skills/python-project-setup/SKILL.md) | src layout, uv, ruff, mypy, Makefile, env-based config | experimental |
| python-foundations | [python-testing](plugins/python-foundations/skills/python-testing/SKILL.md) | Offline pytest suite, network guard, mocking at the boundary | experimental |
| web-foundations | [ts-project-setup](plugins/web-foundations/skills/ts-project-setup/SKILL.md) | Node TypeScript with pnpm, strict tsconfig, oxlint, Prettier, Vitest | draft |
| web-foundations | [react-app-setup](plugins/web-foundations/skills/react-app-setup/SKILL.md) | Vite React app with Vitest and Testing Library; when to use Next.js | draft |
| web-foundations | [e2e-testing](plugins/web-foundations/skills/e2e-testing/SKILL.md) | Playwright suite, traces, CI job with report | draft |
| delivery | [github-actions-ci](plugins/delivery/skills/github-actions-ci/SKILL.md) | Lint, typecheck and test jobs, uv cache, Dependabot | experimental |
| delivery | [docker-packaging](plugins/delivery/skills/docker-packaging/SKILL.md) | Multi-stage uv image, non-root, Cloud Run ready | draft |
| delivery | [pr-review-setup](plugins/delivery/skills/pr-review-setup/SKILL.md) | Automatic Claude PR reviews and @claude mentions | draft |
| delivery | [security-baseline](plugins/delivery/skills/security-baseline/SKILL.md) | Secret, dependency and code scanning; least-privilege CI and cloud; safe app defaults | draft |
| delivery | [release-and-deploy](plugins/delivery/skills/release-and-deploy/SKILL.md) | Keyless deploys to Cloud Run: image per commit, smoke test before traffic, rollback | draft |
| production-readiness | [api-service-setup](plugins/production-readiness/skills/api-service-setup/SKILL.md) | FastAPI skeleton: settings, versioned routers, error format, health, tests | draft |
| production-readiness | [structured-logging](plugins/production-readiness/skills/structured-logging/SKILL.md) | JSON logs for Cloud Logging with trace links and Error Reporting stack traces | draft |
| production-readiness | [service-observability](plugins/production-readiness/skills/service-observability/SKILL.md) | OpenTelemetry traces to Cloud Trace, uptime checks, alerts and SLOs | draft |
| llm-ops | [llm-evals](plugins/llm-ops/skills/llm-evals/SKILL.md) | Eval dataset, retrieval and LLM-judge metrics, scheduled runs | draft |
| llm-ops | [langfuse-tracing](plugins/llm-ops/skills/langfuse-tracing/SKILL.md) | Langfuse v5 tracing for OpenAI and Anthropic, user feedback | draft |
| llm-ops | [prompt-management](plugins/llm-ops/skills/prompt-management/SKILL.md) | Versioned prompts in Langfuse with local fallbacks and eval-gated promotion | draft |
| llm-ops | [llm-guardrails](plugins/llm-ops/skills/llm-guardrails/SKILL.md) | Input limits, PII redaction, injection containment, validated output, adversarial evals | draft |
| llm-ops | [rag-pipeline](plugins/llm-ops/skills/rag-pipeline/SKILL.md) | Chunking, Voyage or OpenAI embeddings, pgvector, cited answers, retrieval evals | draft |
| meta | [capture-learnings](plugins/meta/skills/capture-learnings/SKILL.md) | Turn each project's lessons into skill updates; log usage | draft |

Each skill ships its config files in `templates/` and test prompts in `evals/evals.json`. Status labels and the bar for "proven" are in [docs/STANDARDS.md](docs/STANDARDS.md); usage evidence goes in [docs/USAGE.md](docs/USAGE.md).

**Renamed from `stan-dev-skills`:** if you added the marketplace under its old name, run `/plugin marketplace remove stan-dev-skills`, then `/plugin marketplace add StanleyGan/claude-skills` and reinstall your plugins with `@dev-essential-skills`.

**Upgrading from 0.1:** `python-mlops-setup` was split into the skills above. Run `/plugin marketplace update dev-essential-skills`, then install `delivery` and `llm-ops` alongside `python-foundations` to keep the same coverage.

### Community plugins

Listed in this marketplace, pinned to a commit, so one `/plugin marketplace add` gives the whole kit. They are on trial: each stays only if it helps in two projects.

| Plugin | Source | Use it for |
| --- | --- | --- |
| skill-creator | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Writing skills and running their evals |
| frontend-design | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Deliberate UI design in front-end work |
| superpowers | [obra/superpowers](https://github.com/obra/superpowers) | Plan-first workflow, TDD, debugging (adds a SessionStart hook; see [the review](docs/COMMUNITY-REVIEW.md)) |
| agent-skills | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Spec, plan, build, test, review, ship commands |
| static-analysis | [trailofbits/skills](https://github.com/trailofbits/skills) | CodeQL and Semgrep scans |
| insecure-defaults | [trailofbits/skills](https://github.com/trailofbits/skills) | Hardcoded credentials and unsafe defaults |
| supply-chain-risk-auditor | [trailofbits/skills](https://github.com/trailofbits/skills) | Dependency supply-chain risk |

To take a newer version of a community plugin, update its `sha` in `.claude-plugin/marketplace.json`.

## Use in claude.ai

Skills keep portable frontmatter, so any skill folder can be zipped and uploaded to claude.ai as a custom skill.

## Contributing a skill

See [docs/STANDARDS.md](docs/STANDARDS.md#adding-a-skill). Before pushing, run:

```
python scripts/validate_skills.py
claude plugin validate .
```

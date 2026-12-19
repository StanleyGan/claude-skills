# How to use dev-essential-skills

This page explains how the marketplace works, what happens when you install a plugin, and what each skill does in plain words.

## The short version

1. Add the marketplace once per computer: `/plugin marketplace add StanleyGan/claude-skills`
2. Install the plugins a project needs, for example `/plugin install python-foundations@dev-essential-skills`
3. Work as usual. When you ask for something a skill covers ("set up CI for this repo", "add tracing"), Claude picks the skill up by itself. You can also call one directly: `/delivery:github-actions-ci`.

## Marketplace, plugins and skills

- **Marketplace**: this repository. It is a catalogue that lists plugins; adding it installs nothing yet.
- **Plugin**: a themed bundle, such as `delivery` or `llm-ops`. This is the unit you install.
- **Skill**: one job inside a plugin, such as `github-actions-ci`. Each is a `SKILL.md` with instructions, plus `templates/` with ready-made files (workflows, Dockerfiles, Python modules) that Claude copies and adapts.

## What happens when you install a plugin

**You get all of its skills.** Installing `llm-ops` makes all five of its skills available; you can't install a single skill on its own. That's why the plugins are kept small and themed: install only the bundles a project uses.

**Installed doesn't mean loaded.** At the start of each session Claude sees only each skill's name and one-line description. The full instructions and templates are read only when a skill is used. For example, `llm-ops` adds about 370 tokens to every session and roughly 1,000 more each time one of its skills runs. Run `claude plugin details <plugin>@dev-essential-skills` to see the numbers for any plugin.

**Where it applies** depends on the scope you install with:

| Scope | Command | Who gets it |
| --- | --- | --- |
| User (default) | `/plugin install delivery@dev-essential-skills` | You, in every project on this computer |
| Project | `claude plugin install delivery@dev-essential-skills --scope project` | Everyone who opens this repository; saved in `.claude/settings.json`, so commit it |
| Local | `claude plugin install delivery@dev-essential-skills --scope local` | Only you, only in this repository |

Project scope is the best fit for a team or for cloud sessions, because the repository itself says which plugins it uses.

**Nothing changes in your project by installing.** A skill only writes files when you ask for the work, and setup skills ask before changing many files.

## Using a skill

- **Let Claude choose**: describe the task. "Add structured logging to this service" triggers `structured-logging`.
- **Call it by name**: `/<plugin>:<skill>`, for example `/llm-ops:llm-evals`. Add a sentence after it to steer: `/delivery:security-baseline audit only, don't change anything`.
- **Two modes**: most setup skills either *scaffold* (create from scratch) or *audit* (check an existing project against a checklist, report gaps with file and line, then ask which to fix). Say "audit" if you only want the report.

## Day-to-day commands

| To | Run |
| --- | --- |
| Browse and manage plugins | `/plugin` |
| Get the latest skills | `/plugin marketplace update dev-essential-skills` |
| Turn a plugin off without removing it | `/plugin disable llm-ops@dev-essential-skills` |
| Remove a plugin | `/plugin uninstall llm-ops@dev-essential-skills` |
| See what a plugin contains and costs | `claude plugin details llm-ops@dev-essential-skills` |

**Using skills in claude.ai chat**: zip a skill's folder (the one containing `SKILL.md`) and upload it in claude.ai's skills settings. The frontmatter is kept portable for this.

## Which plugins for which project

| Project | Install |
| --- | --- |
| Python library or script | `python-foundations`, `delivery` |
| Python API on Cloud Run | `python-foundations`, `delivery`, `production-readiness` |
| LLM or RAG app | the API set above, plus `llm-ops` |
| TypeScript service or React front end | `web-foundations`, `delivery` |
| Any project, at the end | `meta`, to capture what you learned |

## Every skill

Status: **draft** = written and tested on sample projects, not yet used in a real one; **experimental** = used in one real project; **proven** = helped in two, with passing evals. See [STANDARDS.md](STANDARDS.md).

### python-foundations

| Skill | What it does for you | Ask for it with |
| --- | --- | --- |
| `python-project-setup` | Creates (or checks) a Python project the standard way: `src/` layout, uv for packages, ruff for linting, mypy for types, a Makefile with `make ci`, and settings read from environment variables | "Set up a new Python project", `/python-foundations:python-project-setup` |
| `python-testing` | Builds a pytest suite that runs offline: fixtures, fakes at the edges for APIs and databases, a guard that fails any test that touches the network, coverage, and slow tests kept separate | "Add tests", "Why are our tests flaky?" |

### web-foundations

| Skill | What it does for you | Ask for it with |
| --- | --- | --- |
| `ts-project-setup` | A Node.js TypeScript service, CLI or library with pnpm, strict TypeScript, oxlint, Prettier, Vitest, config from environment variables and a CI workflow | "Start a TypeScript service" |
| `react-app-setup` | A Vite React app in TypeScript with Vitest and Testing Library, environment handling and CI; explains when Next.js is the better choice | "Set up a React front end" |
| `e2e-testing` | Playwright browser tests of real user flows, run against a production build, with traces on failure and a CI job that keeps the report | "Add end-to-end tests" |

### delivery

| Skill | What it does for you | Ask for it with |
| --- | --- | --- |
| `github-actions-ci` | A CI workflow that lints, type-checks and tests every pull request, with caching, read-only permissions and Dependabot keeping versions current | "Set up CI" |
| `docker-packaging` | A small, secure Docker image for a Python app: multi-stage build, non-root user, health check, ready for Cloud Run | "Containerise this app" |
| `security-baseline` | The basics that prevent common incidents: scanning for leaked keys and vulnerable dependencies, GitHub security settings, least-privilege CI and cloud accounts, secrets in Secret Manager, safe app defaults | "Set up security basics", "Audit our security setup" |
| `release-and-deploy` | Automatic deploys to Cloud Run when CI passes on `main`: no stored keys, one image per commit, each release health-checked before it gets traffic, one-command rollback. Includes a one-time Google Cloud setup script for you to run | "Deploy this to Cloud Run", "How do we roll back?" |
| `pr-review-setup` | Claude reviews every pull request automatically with inline comments, answers `@claude` in issues and PRs, and loads your plugins so reviews follow these standards | "Set up automatic PR reviews" |

### production-readiness

| Skill | What it does for you | Ask for it with |
| --- | --- | --- |
| `api-service-setup` | A FastAPI service skeleton: typed settings, versioned routes, one error format, a health endpoint, shared clients opened at startup, offline tests | "Build an API for X" |
| `structured-logging` | Logs as one JSON line per event, so Google Cloud can filter by severity and field, group errors with stack traces, and link each log line to its request trace | "Fix our logging" |
| `service-observability` | Request tracing with OpenTelemetry sent to Cloud Trace, plus which uptime checks, alerts and reliability targets (SLOs) to set up so you hear about problems before users do | "Why is it slow?", "Set up monitoring" |

### llm-ops

| Skill | What it does for you | Ask for it with |
| --- | --- | --- |
| `langfuse-tracing` | Records every LLM call (prompt, answer, tokens, cost, latency) in Langfuse, for OpenAI or Anthropic, with user feedback scores | "Add tracing to our LLM calls" |
| `llm-evals` | Measures answer quality: an eval dataset, retrieval checks, an LLM judge for faithfulness and relevance, and comparisons between runs after you change a prompt or model | "How good are our answers?", "Did this prompt change help?" |
| `prompt-management` | Moves prompts out of code into Langfuse with versions and staging and production labels, keeping a fallback copy in git, and promotes a prompt only after it passes evals | "Manage our prompts properly" |
| `llm-guardrails` | Protects an LLM feature: input limits, removing personal data, containing prompt injection, checking the model's output, limiting what tools can do, rate and cost limits, and attack cases for the evals | "Add guardrails before launch" |
| `rag-pipeline` | Answers questions from your own documents: splitting them into chunks, embeddings, a Postgres vector database, answers that cite sources and say "I don't know" when the documents don't cover it, and evals for retrieval | "Build Q&A over our docs" |

### meta

| Skill | What it does for you | Ask for it with |
| --- | --- | --- |
| `capture-learnings` | At the end of a project, reviews what was repeated, corrected or broke, proposes improvements to these skills as a pull request, and logs which skills were used | `/meta:capture-learnings` |

### Community plugins (on trial)

Listed in the same marketplace and pinned to a reviewed version; install them the same way. What was checked is in [COMMUNITY-REVIEW.md](COMMUNITY-REVIEW.md).

| Plugin | Use it for |
| --- | --- |
| `skill-creator` (Anthropic) | Writing new skills and running their evals |
| `frontend-design` (Anthropic) | Distinctive, polished web UI |
| `superpowers` | Plan-first workflow, test-driven development, systematic debugging. Adds a hook to every session |
| `agent-skills` | Spec, plan, build, test, review and ship commands, plus reviewer agents |
| `static-analysis` (Trail of Bits) | CodeQL and Semgrep scans |
| `insecure-defaults` (Trail of Bits) | Finding fallback secrets, default credentials and fail-open settings |
| `supply-chain-risk-auditor` (Trail of Bits) | Checking dependencies for risk (sends package names to public security services) |

## Helping the library improve

When a skill gets something wrong or you correct Claude while it uses one, that's the signal to improve it. Run `/meta:capture-learnings` at the end of a project; it turns those moments into proposed edits and records usage in [USAGE.md](USAGE.md), which is how skills move from draft to proven.

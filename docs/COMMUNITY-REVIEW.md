# Community plugin review

What was checked before each community plugin was listed in the marketplace, at the pinned commit. Re-do the relevant rows when a `sha` is bumped.

**Scope of a review.** Read in full everything that runs without being asked: `hooks/hooks.json` and the scripts it calls, MCP and LSP servers, and agent and command definitions. Read every script a skill tells Claude to run, looking for network calls, subprocesses, credential use and writes outside the project. Scan the skill text for instructions to push, delete, skip checks, widen permissions or send data elsewhere, and read each hit in context. The prose of very large skill sets (Superpowers and agent-skills hold about 40,000 lines of Markdown) is scanned, not read line by line.

Reviewed 2026-12-19.

| Plugin | Pinned commit | Runs automatically | Scripts and network | Notes |
| --- | --- | --- | --- | --- |
| skill-creator | anthropics/claude-plugins-official `c9308d8f` | Nothing | Eval scripts run `claude -p` as a subprocess (uses your plan); the review viewer serves on localhost; the HTML report loads Google Fonts | Anthropic's own plugin |
| frontend-design | anthropics/claude-plugins-official `c9308d8f` | Nothing | None (one SKILL.md) | Anthropic's own plugin |
| superpowers | obra/superpowers `522986da` | SessionStart hook on startup, clear and compact | Hook only reads its own `using-superpowers/SKILL.md` (65 lines) and injects it as context: no network, no file writes. The optional brainstorming server binds to 127.0.0.1 with a per-session key, and its page loads a logo from primeradiant.com unless `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, `DISABLE_TELEMETRY` or `SUPERPOWERS_DISABLE_TELEMETRY` is set | `finishing-a-development-branch` pushes a branch only after you pick that option |
| agent-skills | addyosmani/agent-skills `57d90c8b` | Nothing: `hooks/` has scripts but no `hooks.json`, and the docs say they are deliberately not wired for Claude Code | None in skills; commands are prompt wrappers; five reviewer agents with no tool or permission overrides | Eval fixtures include a small local test server |
| static-analysis | trailofbits/skills `c8b88217` | Nothing | Runs Semgrep and CodeQL locally when asked; Semgrep may fetch Trail of Bits' public rules from GitHub | Cleanup steps delete only the scan's own output folders |
| insecure-defaults | trailofbits/skills `c8b88217` | Nothing | Read-only audit through the `Workflow` tool; reference data is local JSON | |
| supply-chain-risk-auditor | trailofbits/skills `c8b88217` | Nothing | Queries public package and security APIs (OSV, npm, PyPI, Go proxy, deps.dev, GitHub, OpenSSF Scorecard) about your dependencies, sending package names only. Reads your `gh auth token` to raise GitHub's rate limit. Runs `pip-audit` with flags that stop it installing anything | Package names go to those public services |

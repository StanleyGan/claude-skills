---
name: pr-review-setup
description: Use when setting up automatic Claude code review on a GitHub repository - every pull request reviewed with inline comments, @claude mentions in issues and PRs, review guidance in CLAUDE.md, and loading dev-essential-skills plugins so reviews follow your standards.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# PR review setup

Get every pull request reviewed by Claude automatically, with findings as inline comments, and let anyone with write access ask `@claude` for help on an issue or PR.

## Choose the route

| Route | Fits | Notes |
| --- | --- | --- |
| Claude Code GitHub Action (default) | Personal and small-team repos on any Claude plan | Workflow files in the repo; uses your subscription token or an API key; runs on GitHub Actions minutes |
| Code Review (managed) | Organizations on Team or Enterprise plans | No workflow file; an org Owner turns it on; multi-agent review with a verification step; tuned with `REVIEW.md` |
| `/code-review` in a session | Reviewing your own branch before opening a PR | On demand, any plan |

The rest of this skill covers the GitHub Action.

## Quick setup (recommended)

The user runs these on their machine, since they need a browser and repo admin rights:

1. In the repository, run `claude`, then `/install-github-app`.
2. Install the Claude GitHub App on the repository when the browser opens.
3. Keep both workflows (PR review and `@claude` mentions), and choose the subscription token as the credential (stored as the `CLAUDE_CODE_OAUTH_TOKEN` secret).
4. Merge the pull request it opens.

Then replace the generated review workflow with [claude-review.yml](templates/claude-review.yml) if you want reviews to load the dev-essential-skills plugins (step below).

## Manual setup

1. Install the [Claude GitHub App](https://github.com/apps/claude) on the repository.
2. Add the secret: `claude setup-token` locally, then save it as `CLAUDE_CODE_OAUTH_TOKEN` in the repo's Actions secrets (or an API key as `ANTHROPIC_API_KEY` and switch the input to `anthropic_api_key`).
3. Copy [claude-review.yml](templates/claude-review.yml) and [claude.yml](templates/claude.yml) to `.github/workflows/`.

## Make reviews follow your standards

- **Load your plugins**: the review workflow installs `code-review` plus the dev-essential-skills plugins the project uses. Edit the `plugins` list to match (for example `web-foundations@dev-essential-skills` for a front end).
- **CLAUDE.md**: add a short "Review guidance" section listing what matters in this repo (for example "flag any LLM call not going through `complete()`", "every endpoint needs a typed response model") and what to ignore (generated files, formatting that CI already checks). Keep it short; it is read on every run.
- **Severity**: ask for real bugs and risks over style; lint and format are CI's job.

## Things to know

- The review runs when a PR is opened, reopened or marked ready, not on every push: the review command skips PRs Claude already commented on, so a run per push would only spend minutes. It also skips drafts, closed PRs and PRs judged trivial. To review again after changes, comment `@claude please review this PR`; the mentions workflow runs an interactive review.
- On public repositories, GitHub withholds secrets from fork PRs, so reviews run only for branches in the same repository.
- A review never approves or blocks a merge by itself. To require it, make the `Claude review` check required in branch protection.
- Each run uses Actions minutes and your Claude plan's usage; add `--max-turns` to `claude_args` to cap long runs.

## Checklist

- [ ] Claude GitHub App installed; token stored as a repository secret
- [ ] Review workflow on `pull_request`; mentions workflow on comments
- [ ] Workflow loads `code-review` and the project's dev-essential-skills plugins
- [ ] CLAUDE.md has a short review guidance section
- [ ] First PR after setup shows inline review comments

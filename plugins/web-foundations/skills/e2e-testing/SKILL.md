---
name: e2e-testing
description: Use when adding or fixing end-to-end browser tests for a web app with Playwright - config that builds and serves the app, user-flow tests with resilient locators, traces on failure, and a CI job that uploads the report.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# End-to-end testing with Playwright

Cover the few user flows that must never break (sign in, the main task, checkout) with real-browser tests that run in CI against a production build.

Unit and component tests stay in Vitest (`react-app-setup`); e2e tests are slower, so keep them to critical paths. To explore or debug a page interactively, Anthropic's `webapp-testing` skill and the Playwright MCP server are useful companions; this skill is for the committed test suite.

## Setup

1. `pnpm add -D @playwright/test` and `pnpm exec playwright install chromium`.
2. Copy [playwright.config.ts](templates/playwright.config.ts). It builds the app and serves it with `vite preview` on port 4173, retries twice in CI, records a trace on the first retry, and fails if a `test.only` is committed. For Next.js or an API-backed app, change `webServer.command` to start that server.
3. Copy [e2e/home.spec.ts](templates/e2e/home.spec.ts) as a starting test and add `"e2e": "playwright test"` to `package.json` scripts.
4. Add `playwright.config.ts` and `e2e` to the `include` list of `tsconfig.node.json` (Vite apps) so `pnpm typecheck` covers them.
5. Add `playwright-report/` and `test-results/` to `.gitignore` and `.prettierignore`.
6. Add the job in [e2e-job.yml](templates/e2e-job.yml) to the CI workflow.

## Writing tests

- **Locators by role, label or text**: `page.getByRole('button', { name: 'Save' })`. Use `getByTestId` only when nothing user-visible is stable.
- **Web-first assertions** (`await expect(locator).toHaveText(...)`) wait automatically. Never use fixed sleeps.
- **One flow per test**, independent of the others, so tests can run in parallel.
- **Test data**: seed through the API or a fixture, not through the UI of another flow. Sign in once with a `storageState` setup project when many tests need a logged-in user.
- **Stub third parties** (payments, analytics) with `page.route`; hit your own backend for real.

## When a test fails in CI

Download the `playwright-report` artifact and open the trace (`pnpm exec playwright show-trace <trace.zip>`): it has the DOM, network and console at every step. Fix flakiness at the cause (a missing wait on a real condition, shared data), not with more retries.

## Checklist

- [ ] Config builds and serves the app itself (`webServer`)
- [ ] Critical flows covered, one per test
- [ ] Role and label locators, web-first assertions, no sleeps
- [ ] `forbidOnly` and retries in CI; trace on first retry
- [ ] CI job installs the browser and uploads the report
- [ ] E2E files type-checked

---
name: react-app-setup
description: Use when starting or auditing a React front end in TypeScript - Vite scaffold, strict TypeScript, oxlint, Prettier, Vitest with Testing Library, env handling and CI. Covers when to pick Next.js instead.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# React app setup

Start React apps from the official Vite template, then add the testing and checks it leaves out, so every app has the same `pnpm check` and CI.

Related: `web-foundations:ts-project-setup` (shared conventions), `web-foundations:e2e-testing` (Playwright).

## Vite or Next.js

- **Vite + React** (default): single-page apps, dashboards, internal tools, front ends for a separate API. Builds to static files.
- **Next.js**: you need server rendering for SEO, server components, or API routes in the same app. Scaffold with `pnpm create next-app@latest`, keep the testing and CI parts of this skill, and deploy it as a container (Cloud Run) rather than static files.

## Pick a mode

- **Scaffold**: run `pnpm create vite@latest <name> --template react-ts --no-interactive`, then follow the steps below.
- **Audit**: report gaps against the checklist in a table, then ask which to fix.

## Steps (Vite)

1. Scaffold, then `pnpm install`. The template already sets strict TypeScript (strict is the default from TypeScript 7) and oxlint.
2. Add test tooling: `pnpm add -D vitest @vitest/coverage-v8 @testing-library/react @testing-library/jest-dom @testing-library/user-event jsdom prettier`.
3. Copy from `templates/`:
   - [vite.config.ts](templates/vite.config.ts): adds the Vitest `test` block (jsdom, setup file, coverage).
   - [src/test/setup.ts](templates/src/test/setup.ts): jest-dom matchers and cleanup after each test.
   - [src/App.test.tsx](templates/src/App.test.tsx): an example test using roles and `userEvent`. Adapt it to the real `App`.
   - Merge [package-scripts.json](templates/package-scripts.json) into `package.json` scripts, and add a `packageManager` field (`pnpm@<version>`) and an `engines` field pinned to the Node major you build with (`"engines": { "node": "^22.18.0" }`). The Vite starter has neither, and the CI workflow reads both.
   - Add `.prettierrc.json` and `.prettierignore` from `ts-project-setup`, plus `coverage` to `.gitignore`.
4. Copy the CI workflow from `ts-project-setup` (it runs `pnpm lint`, `format:check`, `typecheck`, `test`, `build`).
5. Run `pnpm format` and `pnpm check`.

## Conventions

- **Test like a user**: query by role, label or text (`getByRole('button', { name: /save/i })`), drive with `userEvent`, and avoid test ids unless nothing else is stable. Don't test implementation details such as state or class names.
- **Mock the network, not components**: stub `fetch` or use MSW for API calls in component tests; keep the real child components.
- **Env**: only `VITE_`-prefixed variables reach the browser, through `import.meta.env`. They are baked in at build time and are public, so never put secrets in them. Read them in one `src/config.ts`.
- **Structure by feature** (`src/features/<name>/`) once the app outgrows a handful of components; keep shared UI in `src/components/`.
- **Accessibility**: every interactive element needs an accessible name; role queries in tests enforce this.

## Checklist

- [ ] Scaffolded from the current Vite `react-ts` template (or Next.js for SSR)
- [ ] `pnpm typecheck` passes with strict TypeScript
- [ ] Vitest with jsdom, jest-dom and Testing Library; tests query by role
- [ ] oxlint and Prettier; `pnpm check` runs everything
- [ ] Browser env vars read in one module; no secrets in `VITE_` variables
- [ ] CI runs check and build on every pull request
- [ ] Critical user flows covered by `e2e-testing`

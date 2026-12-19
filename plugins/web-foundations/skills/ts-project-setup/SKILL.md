---
name: ts-project-setup
description: Use when creating or auditing a TypeScript project for Node.js - a service, CLI or library - with pnpm, strict tsconfig, oxlint, Prettier, Vitest, env-based config and GitHub Actions CI. For React front ends use react-app-setup instead.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# TypeScript project setup

Set up a Node.js TypeScript project with pnpm, a strict compiler, fast linting and formatting, Vitest, and one `pnpm check` command that CI runs too.

## Pick a mode

- **Scaffold**: no `package.json` yet. Ask for the name and whether it is a service (HTTP server), CLI or library, then build from the templates.
- **Audit**: compare the project with the checklist below and report gaps in a table (item, current state, proposed change). Ask before changing anything; merge into existing configs rather than replacing them.

## Before writing files

Versions move fast here. Run `npm view <pkg> version` for `typescript`, `vitest`, `oxlint`, `prettier` and `pnpm`, and let `pnpm add -D` pick the latest. Check `node --version`: the templates need Node 22.18 or newer, which runs `.ts` files directly. Pin `engines.node` to the major you deploy: CI's setup-node picks the newest version the range allows, so an open range like `>=22.18` drifts to newer majors.

## Templates

Copy from this skill's `templates/` folder and replace `my-service`:

| Template | Save as | What it does |
| --- | --- | --- |
| [package.json](templates/package.json) | `package.json` | Scripts: `dev`, `build`, `typecheck`, `lint`, `format`, `test`, `check`; `engines.node` pinned to one major and `packageManager` (CI reads both; update the pnpm version) |
| [tsconfig.json](templates/tsconfig.json) | `tsconfig.json` | Strict, `nodenext` modules, `.ts` imports rewritten to `.js` on build |
| [tsconfig.build.json](templates/tsconfig.build.json) | `tsconfig.build.json` | Build config that leaves tests out of `dist/` |
| [prettierrc.json](templates/prettierrc.json), [prettierignore](templates/prettierignore) | `.prettierrc.json`, `.prettierignore` | Formatting |
| [gitignore](templates/gitignore) | `.gitignore` | Also stops oxlint scanning `node_modules` |
| [src/config.ts](templates/src/config.ts) | `src/config.ts` | Typed settings from env; empty strings count as unset |
| [src/config.test.ts](templates/src/config.test.ts) | `src/config.test.ts` | Env override tests with `vi.stubEnv` |
| [src/index.ts](templates/src/index.ts) | `src/index.ts` | Minimal HTTP service with `/healthz`, listening on `PORT` |
| [ci.yml](templates/ci.yml) | `.github/workflows/ci.yml` | Install with the lockfile, lint, format check, typecheck, test, build |

Then run `pnpm add -D typescript @types/node vitest oxlint prettier`, `pnpm format`, and `pnpm check`.

## Conventions

- **pnpm** with the lockfile committed; CI installs with `--frozen-lockfile`.
- **Strict TypeScript** plus `noUncheckedIndexedAccess`. Never weaken the config to silence an error; fix the type.
- **Import local files with `.ts`** (`./config.ts`); `rewriteRelativeImportExtensions` turns them into `.js` in `dist/`, and Node runs the source directly in development.
- **oxlint** for linting (what `create-vite` now ships). Add ESLint only for a plugin oxlint lacks.
- **Config from env** in one module; read `process.env` nowhere else. Treat empty strings as unset, because CI and some platforms pass unset variables that way.
- **Logs as JSON lines** to stdout, so Cloud Logging parses them.
- For containers, follow `delivery:docker-packaging` with a `node:<version>-slim` base, `pnpm install --frozen-lockfile --prod` and `node dist/index.js`.

## Checklist

- [ ] pnpm lockfile committed; `engines.node` set to the deployed major (for example `^22.18.0`), so CI and production run the same Node
- [ ] Strict tsconfig; `pnpm typecheck` passes
- [ ] oxlint and Prettier configured; `.gitignore` covers `node_modules` and `dist`
- [ ] Vitest tests next to the code; config tests cover env overrides
- [ ] Settings read from env in one module, with `.env.example`
- [ ] `pnpm check` runs lint, format check, typecheck and tests
- [ ] CI runs the same steps plus `pnpm build`

---
name: security-baseline
description: Use when setting up or auditing the security basics of a repository and service - secret scanning, vulnerable dependency checks, code scanning, least-privilege CI and cloud permissions, secrets in Secret Manager, and safe defaults in a Python or TypeScript web service. Not a penetration test.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# Security baseline

The handful of controls that stop the common incidents: a leaked key, a known-vulnerable dependency, an over-privileged token, an unsafe default. Set them up when a project starts; audit them before the first real deploy.

Related: `delivery:github-actions-ci` (Dependabot lives there), `delivery:release-and-deploy` (keyless deploys), and the community Trail of Bits plugins `insecure-defaults` and `supply-chain-risk-auditor` for deeper audits.

## Pick a mode

- **Set up**: work through the four layers below in order.
- **Audit**: check each item in the checklist, report findings as a table (item, status, evidence with file and line or setting, fix), then ask which to fix. Don't change repository settings without asking.

## 1. Repository (GitHub settings, once)

In **Settings → Advanced Security** (names move; search the settings page if needed):

- **Secret scanning and push protection**: on. Push protection blocks a push that contains a recognised key. Free on public repositories; private ones need GitHub Secret Protection.
- **Dependabot alerts and security updates**: on. Version updates come from `dependabot.yml` in `github-actions-ci`.
- **Code scanning, CodeQL default setup**: on, for Python, JavaScript/TypeScript and GitHub Actions. Free on public repositories; private ones need GitHub Code Security.
- **Branch protection on `main`**: require pull requests and the CI checks; block force pushes.

## 2. CI workflow

Copy [security.yml](templates/security.yml) to `.github/workflows/security.yml`. It runs:

| Job | When | What |
| --- | --- | --- |
| Secret scan (gitleaks) | Every PR and push, weekly | Whole git history; works on private repositories too |
| Dependency review | PRs | Fails on new dependencies with high-severity advisories or denied licences (needs a public repository or GitHub Code Security) |
| Vulnerabilities (OSV-Scanner) | Pushes to `main`, weekly | Every lockfile against OSV.dev; results in the Security tab |

Optional: copy [pre-commit-config.yaml](templates/pre-commit-config.yaml) to `.pre-commit-config.yaml` so gitleaks runs before each commit.

Rules for every workflow:

- `permissions: contents: read` at the top; grant more per job, only where needed.
- Never run code from a fork with secrets: avoid `pull_request_target` with a checkout of the PR's code.
- Use OIDC (workload identity federation) for cloud access instead of stored keys.
- Third-party actions: pin to a full commit SHA if the project handles sensitive data; Dependabot keeps SHAs updated.

## 3. Cloud and secrets (Google Cloud)

- **Secrets in Secret Manager**, exposed to Cloud Run as env vars or files. Never in the image, the repository, `.env` files that get committed, or workflow logs. `.env` stays in `.gitignore`; commit `.env.example` with names only.
- **One service account per service**, not the default compute account. Grant only what it uses: `roles/secretmanager.secretAccessor` on its own secrets, `roles/cloudtrace.agent`, `roles/logging.logWriter`, plus its data stores.
- **No service account keys.** CI uses workload identity federation; local development uses `gcloud auth application-default login`.
- **Ingress**: internal services use Cloud Run IAM (`--no-allow-unauthenticated`); public ones sit behind a load balancer with Cloud Armor once they matter.
- If a secret leaks: rotate it first, then remove it from history. Rewriting history does not un-leak it.

## 4. Application defaults

- Validate all input with typed models (Pydantic, Zod); reject unknown fields at trust boundaries.
- Parameterised SQL only; never build queries with string formatting.
- CORS limited to known origins; no `*` with credentials.
- Errors return a generic message to clients; details go to logs (see `api-service-setup`).
- Security headers on browser-facing responses: `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`.
- Rate limits on expensive or authentication endpoints (Cloud Armor or in the app).
- Containers run as a non-root user (see `docker-packaging`).
- Lockfiles committed and installs locked (`uv sync --locked`, `pnpm install --frozen-lockfile`).
- LLM features: treat model output as untrusted input and see `llm-ops:llm-guardrails`.

## Checklist

- [ ] Secret scanning with push protection on (or gitleaks in CI for private repositories without it)
- [ ] Dependabot alerts and updates on; lockfiles committed
- [ ] CodeQL (or equivalent) scanning the main languages and workflows
- [ ] `security.yml` running; findings triaged, not ignored
- [ ] Workflows default to read-only permissions; no long-lived cloud keys in secrets
- [ ] Secrets in Secret Manager; nothing secret in the repository or image
- [ ] Each service has its own least-privilege service account
- [ ] Input validation, parameterised queries, CORS, security headers, generic errors
- [ ] Branch protection on `main`

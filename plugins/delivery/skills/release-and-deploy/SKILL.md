---
name: release-and-deploy
description: Use when setting up or fixing deployment of a containerised service to Google Cloud Run from GitHub Actions - keyless auth with workload identity federation, one image per commit in Artifact Registry, deploy without traffic, smoke test, then promote, plus rollback and secrets. Also for "how do we ship this" on GCP.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# Release and deploy (Cloud Run)

Every commit on `main` that passes CI becomes an image, is deployed as a new revision that gets no traffic, is health-checked at its own URL, and only then receives all traffic. No stored cloud keys, no console clicking, and a rollback is one command.

Needs a working `Dockerfile` (`delivery:docker-packaging`) and a CI workflow named `CI` (`delivery:github-actions-ci`). Pairs with `delivery:security-baseline` and `production-readiness:service-observability`.

## One-time setup (the person runs this)

Copy [setup-gcp.sh](templates/setup-gcp.sh) to `scripts/setup-gcp.sh`. It creates everything in Google Cloud. It changes the person's project, so give them the command instead of running it. It needs `gcloud` and the GitHub CLI (`gh`), both signed in:

```bash
PROJECT_ID=my-project GITHUB_REPO=owner/repo SERVICE=my-service REGION=us-central1 \
  bash scripts/setup-gcp.sh
```

It enables the APIs and creates:

| What | Why |
| --- | --- |
| Artifact Registry repository `containers` | Stores one image per commit |
| `<service>-deployer` service account | Used only by GitHub Actions: pushes images, deploys, calls `/healthz` |
| `<service>-runtime` service account | What the service runs as: writes logs, traces and metrics, nothing else yet |
| Workload identity pool and GitHub provider | Lets only workflows running on `main` in this repository act as the deployer, with short-lived tokens. It matches the repository and owner by numeric ID, so a re-created repository or renamed owner can't inherit access |
| The Cloud Run service (placeholder image, private) | A deploy without traffic needs an existing service |

It prints the repository variables to add in GitHub (Settings → Secrets and variables → Actions → **Variables**; none of them are secret).

## Workflow

Copy [deploy.yml](templates/deploy.yml) to `.github/workflows/deploy.yml`. Then:

- Make sure the CI workflow is named `CI`, or change `workflows: [CI]`.
- Set the service size in `flags` (CPU, memory, instances, concurrency). Keep these in the workflow, not the console, so a deploy never undoes a manual change silently.
- Add secrets under `secrets:` as `ENV_NAME=secret-name:latest` after creating them in Secret Manager and granting the runtime account `roles/secretmanager.secretAccessor` on each one.
- In the repository settings, give the `production` environment a deployment branch rule allowing only `main`, and add required reviewers if you want a manual approval gate.
- To make the service public, run the `allUsers` command the setup script prints. Leave internal services private.

The job runs only for CI runs triggered by a push to `main` in this repository (not for pull requests, including a fork's PR from a branch named `main`), or when started by hand on `main`.

What a run does: build and push `REGION-docker.pkg.dev/PROJECT/containers/SERVICE:<commit sha>` → deploy it with tag `sha-<7 chars>` and no traffic → `GET /healthz` on the tag's URL (with an ID token, so private services work) → move 100% of traffic to it → remove older tags.

## Rollback

Traffic moves only after the health check passes, so a revision that can't start never serves. For a bad release that did pass:

```bash
gcloud run revisions list --service SERVICE --region REGION     # find the last good one
gcloud run services update-traffic SERVICE --region REGION --to-revisions REVISION=100
```

Then fix forward with a new commit; the next deploy moves traffic again.

## Environments

Start with one (`production`). When you need staging, deploy the same image to a second service (`SERVICE-staging`, its own runtime account and secrets) from the same workflow, before production, rather than building twice.

## Database migrations

Run them as a separate step before traffic moves (a Cloud Run job using the same image), and keep each migration backwards compatible with the running version: add columns first, remove them a release later.

## Verification

The workflow and script can't be tested without a Google Cloud project. After setup, run the workflow once by hand (`workflow_dispatch`) and check: the image is in Artifact Registry, the revision's URL answered `/healthz`, and the service URL serves the new version.

## Checklist

- [ ] Setup script run; repository variables set; no JSON keys anywhere
- [ ] Deploy runs only after CI passes on `main`
- [ ] Image tagged with the commit SHA; same image promoted, never rebuilt
- [ ] New revision health-checked before it gets traffic
- [ ] Runtime account separate from the deployer, with least privilege
- [ ] Secrets from Secret Manager; service settings kept in the workflow
- [ ] Rollback command written down where the team can find it

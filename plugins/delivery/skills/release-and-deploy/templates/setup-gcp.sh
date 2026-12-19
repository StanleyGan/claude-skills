#!/usr/bin/env bash
# One-time Google Cloud setup for deploying one Cloud Run service from GitHub Actions without keys.
# Run it yourself (it changes your project), after `gcloud auth login`:
#   PROJECT_ID=my-project GITHUB_REPO=owner/repo SERVICE=my-service bash setup-gcp.sh
# Safe to re-run: existing resources are reported and skipped.
set -euo pipefail

: "${PROJECT_ID:?set PROJECT_ID}"
: "${GITHUB_REPO:?set GITHUB_REPO as owner/repo}"
: "${SERVICE:?set SERVICE, the Cloud Run service name}"
REGION="${REGION:-us-central1}"
REPOSITORY="${REPOSITORY:-containers}"
POOL="${POOL:-github}"
PROVIDER="${PROVIDER:-github-actions}"
DEPLOYER="${SERVICE}-deployer"
RUNTIME="${SERVICE}-runtime"

gcloud config set project "$PROJECT_ID" >/dev/null
PROJECT_NUMBER=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
DEPLOYER_EMAIL="${DEPLOYER}@${PROJECT_ID}.iam.gserviceaccount.com"
RUNTIME_EMAIL="${RUNTIME}@${PROJECT_ID}.iam.gserviceaccount.com"
try() { "$@" 2>/dev/null || echo "  (exists or unchanged: $*)" | cut -c1-120; }

echo "Enabling APIs"
gcloud services enable run.googleapis.com artifactregistry.googleapis.com iamcredentials.googleapis.com \
  secretmanager.googleapis.com cloudtrace.googleapis.com telemetry.googleapis.com

echo "Artifact Registry repository"
try gcloud artifacts repositories create "$REPOSITORY" --repository-format=docker --location="$REGION"

echo "Service accounts: one deploys, one runs the service"
try gcloud iam service-accounts create "$DEPLOYER" --display-name="Deploys $SERVICE from GitHub Actions"
try gcloud iam service-accounts create "$RUNTIME" --display-name="Runs $SERVICE"

echo "Deployer permissions"
gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$DEPLOYER_EMAIL" \
  --role=roles/run.developer --condition=None >/dev/null
gcloud artifacts repositories add-iam-policy-binding "$REPOSITORY" --location="$REGION" \
  --member="serviceAccount:$DEPLOYER_EMAIL" --role=roles/artifactregistry.writer >/dev/null
gcloud iam service-accounts add-iam-policy-binding "$RUNTIME_EMAIL" \
  --member="serviceAccount:$DEPLOYER_EMAIL" --role=roles/iam.serviceAccountUser >/dev/null

echo "Runtime permissions (add roles/secretmanager.secretAccessor per secret as you add them)"
for role in roles/cloudtrace.agent roles/logging.logWriter roles/monitoring.metricWriter; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$RUNTIME_EMAIL" \
    --role="$role" --condition=None >/dev/null
done

echo "Workload identity federation: only $GITHUB_REPO can use the deployer"
try gcloud iam workload-identity-pools create "$POOL" --location=global --display-name="GitHub Actions"
try gcloud iam workload-identity-pools providers create-oidc "$PROVIDER" --location=global \
  --workload-identity-pool="$POOL" --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.ref=assertion.ref" \
  --attribute-condition="assertion.repository == '${GITHUB_REPO}'"
POOL_ID="projects/${PROJECT_NUMBER}/locations/global/workloadIdentityPools/${POOL}"
gcloud iam service-accounts add-iam-policy-binding "$DEPLOYER_EMAIL" \
  --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/${POOL_ID}/attribute.repository/${GITHUB_REPO}" >/dev/null

echo "Creating the service with a placeholder image (deploys without traffic need an existing service)"
if ! gcloud run services describe "$SERVICE" --region="$REGION" >/dev/null 2>&1; then
  gcloud run deploy "$SERVICE" --region="$REGION" --image=us-docker.pkg.dev/cloudrun/container/hello \
    --service-account="$RUNTIME_EMAIL" --no-allow-unauthenticated
fi
# The deploy workflow calls the new revision's /healthz before moving traffic
gcloud run services add-iam-policy-binding "$SERVICE" --region="$REGION" \
  --member="serviceAccount:$DEPLOYER_EMAIL" --role=roles/run.invoker >/dev/null

cat <<OUT

Done. Add these as GitHub repository variables (Settings > Secrets and variables > Actions > Variables):
  GCP_PROJECT_ID=${PROJECT_ID}
  GCP_REGION=${REGION}
  CLOUD_RUN_SERVICE=${SERVICE}
  ARTIFACT_REPOSITORY=${REPOSITORY}
  GCP_WIF_PROVIDER=${POOL_ID}/providers/${PROVIDER}
  GCP_DEPLOY_SERVICE_ACCOUNT=${DEPLOYER_EMAIL}
  CLOUD_RUN_RUNTIME_SERVICE_ACCOUNT=${RUNTIME_EMAIL}

The service is private. To make it public:
  gcloud run services add-iam-policy-binding ${SERVICE} --region=${REGION} --member=allUsers --role=roles/run.invoker
OUT

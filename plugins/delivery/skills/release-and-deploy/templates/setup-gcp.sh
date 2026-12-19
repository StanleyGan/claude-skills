#!/usr/bin/env bash
# One-time Google Cloud setup for deploying one Cloud Run service from GitHub Actions without keys.
# Run it yourself (it changes your project), after `gcloud auth login`:
#   PROJECT_ID=my-project GITHUB_REPO=owner/repo SERVICE=my-service bash setup-gcp.sh
# Safe to re-run: existing resources are reported and skipped; any other error stops the script.
# Needs the GitHub CLI (`gh`) signed in, to look up the repository's numeric IDs.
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
# Create something only if `describe` can't find it; real errors (permissions, typos) still fail.
ensure() {
  local what="$1" describe="$2"; shift 2
  if eval "$describe" >/dev/null 2>&1; then echo "  $what exists"; else "$@"; fi
}

# Trust the repository by numeric ID, not name: a deleted and re-created repository, or a
# renamed owner, gets new IDs and can't inherit access.
REPO_ID=$(gh api "repos/${GITHUB_REPO}" --jq .id)
OWNER_ID=$(gh api "repos/${GITHUB_REPO}" --jq .owner.id)

echo "Enabling APIs"
gcloud services enable run.googleapis.com artifactregistry.googleapis.com iamcredentials.googleapis.com \
  secretmanager.googleapis.com cloudtrace.googleapis.com telemetry.googleapis.com

echo "Artifact Registry repository"
ensure "Repository $REPOSITORY" "gcloud artifacts repositories describe $REPOSITORY --location=$REGION" \
  gcloud artifacts repositories create "$REPOSITORY" --repository-format=docker --location="$REGION"

echo "Service accounts: one deploys, one runs the service"
ensure "$DEPLOYER_EMAIL" "gcloud iam service-accounts describe $DEPLOYER_EMAIL" \
  gcloud iam service-accounts create "$DEPLOYER" --display-name="Deploys $SERVICE from GitHub Actions"
ensure "$RUNTIME_EMAIL" "gcloud iam service-accounts describe $RUNTIME_EMAIL" \
  gcloud iam service-accounts create "$RUNTIME" --display-name="Runs $SERVICE"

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

echo "Workload identity federation: only workflows on main in $GITHUB_REPO can use the deployer"
ensure "Pool $POOL" "gcloud iam workload-identity-pools describe $POOL --location=global" \
  gcloud iam workload-identity-pools create "$POOL" --location=global --display-name="GitHub Actions"
MAPPING="google.subject=assertion.sub,attribute.repository_id=assertion.repository_id,attribute.repository=assertion.repository,attribute.ref=assertion.ref"
CONDITION="assertion.repository_id == '${REPO_ID}' && assertion.repository_owner_id == '${OWNER_ID}' && assertion.ref == 'refs/heads/main'"
if gcloud iam workload-identity-pools providers describe "$PROVIDER" --location=global \
  --workload-identity-pool="$POOL" >/dev/null 2>&1; then
  echo "  Provider $PROVIDER exists; updating its mapping and condition"
  gcloud iam workload-identity-pools providers update-oidc "$PROVIDER" --location=global \
    --workload-identity-pool="$POOL" --attribute-mapping="$MAPPING" --attribute-condition="$CONDITION" >/dev/null
else
  gcloud iam workload-identity-pools providers create-oidc "$PROVIDER" --location=global \
    --workload-identity-pool="$POOL" --issuer-uri="https://token.actions.githubusercontent.com" \
    --attribute-mapping="$MAPPING" \
    --attribute-condition="$CONDITION"
fi
POOL_ID="projects/${PROJECT_NUMBER}/locations/global/workloadIdentityPools/${POOL}"
gcloud iam service-accounts add-iam-policy-binding "$DEPLOYER_EMAIL" \
  --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/${POOL_ID}/attribute.repository_id/${REPO_ID}" >/dev/null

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

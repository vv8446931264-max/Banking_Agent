#!/bin/bash
set -e

echo "========================================"
echo "  Banking Agent - GCP Deployment"
echo "========================================"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "ERROR: gcloud CLI is not installed."
    echo "Install it from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if logged in
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
    echo "ERROR: Not logged into gcloud. Run 'gcloud auth login' first."
    exit 1
fi

# Check API key
if [ -z "$GEMINI_API_KEY" ]; then
    echo "ERROR: GEMINI_API_KEY is not set."
    echo "Run: export GEMINI_API_KEY=your_api_key"
    exit 1
fi

# Get project ID from env or prompt
if [ -z "$GCP_PROJECT_ID" ]; then
    read -p "Enter your GCP Project ID: " PROJECT_ID
else
    PROJECT_ID="$GCP_PROJECT_ID"
fi
REGION="us-central1"

BACKEND_IMAGE="gcr.io/$PROJECT_ID/banking-agent-backend"
FRONTEND_IMAGE="gcr.io/$PROJECT_ID/banking-agent-frontend"

echo "Project ID: $PROJECT_ID"
echo "Region: $REGION"
echo ""

# Set project
echo "[1/7] Setting GCP project..."
gcloud config set project "$PROJECT_ID"

# Enable APIs
echo "[2/7] Enabling required APIs..."
gcloud services enable cloudbuild.googleapis.com run.googleapis.com containerregistry.googleapis.com

# Build backend
echo "[3/7] Building backend image..."
cd backend
gcloud builds submit --tag "$BACKEND_IMAGE" .
cd ..

# Build frontend
echo "[4/7] Building frontend image..."
cd frontend
gcloud builds submit --tag "$FRONTEND_IMAGE" .
cd ..

# Deploy backend
echo "[5/7] Deploying backend to Cloud Run..."
gcloud run deploy banking-agent-backend \
    --image "$BACKEND_IMAGE" \
    --platform managed \
    --region "$REGION" \
    --allow-unauthenticated \
    --set-env-vars GEMINI_API_KEY="$GEMINI_API_KEY" \
    --set-env-vars GEMINI_BASE_URL="https://generativelanguage.googleapis.com/v1beta" \
    --port 8080 \
    --memory 512Mi \
    --cpu 1

# Get backend URL
echo "[6/7] Retrieving backend URL..."
BACKEND_URL=$(gcloud run services describe banking-agent-backend --region="$REGION" --format="value(status.url)")
echo "Backend URL: $BACKEND_URL"

# Deploy frontend
echo "[7/7] Deploying frontend to Cloud Run..."
gcloud run deploy banking-agent-frontend \
    --image "$FRONTEND_IMAGE" \
    --platform managed \
    --region "$REGION" \
    --allow-unauthenticated \
    --set-env-vars BACKEND_URL="$BACKEND_URL" \
    --port 8080 \
    --memory 512Mi \
    --cpu 1

FRONTEND_URL=$(gcloud run services describe banking-agent-frontend --region="$REGION" --format="value(status.url)")

echo ""
echo "========================================"
echo "    Deployment Successful!"
echo "========================================"
echo ""
echo "Backend API:  $BACKEND_URL"
echo "Frontend App: $FRONTEND_URL"
echo ""
echo "Your banking agent is now live!"

@echo off
setlocal enabledelayedexpansion

echo ========================================
echo   Banking Agent - GCP Deployment
echo ========================================
echo.

REM Check if gcloud is installed
gcloud --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: gcloud CLI is not installed.
    echo Install it from: https://cloud.google.com/sdk/docs/install
    exit /b 1
)

REM Check API key
if "%GEMINI_API_KEY%"=="" (
    echo ERROR: GEMINI_API_KEY is not set.
    echo Please run: set GEMINI_API_KEY=your_api_key
    pause
    exit /b 1
)

REM Get project ID from env or prompt
if "%GCP_PROJECT_ID%"=="" (
    set /p PROJECT_ID="Enter your GCP Project ID: "
) else (
    set PROJECT_ID=%GCP_PROJECT_ID%
)
set REGION=us-central1

set BACKEND_IMAGE=gcr.io/%PROJECT_ID%/banking-agent-backend
set FRONTEND_IMAGE=gcr.io/%PROJECT_ID%/banking-agent-frontend

echo Project ID: %PROJECT_ID%
echo Region: %REGION%
echo.

REM Set the project
echo [1/7] Setting GCP project...
gcloud config set project %PROJECT_ID%
if errorlevel 1 (
    echo ERROR: Failed to set project. Check your project ID.
    pause
    exit /b 1
)

REM Enable required APIs
echo [2/7] Enabling required APIs...
gcloud services enable cloudbuild.googleapis.com run.googleapis.com containerregistry.googleapis.com
if errorlevel 1 (
    echo ERROR: Failed to enable APIs.
    pause
    exit /b 1
)

REM Build backend
echo [3/7] Building backend image...
cd backend
gcloud builds submit --tag %BACKEND_IMAGE% .
if errorlevel 1 (
    echo ERROR: Backend build failed.
    cd ..
    pause
    exit /b 1
)
cd ..

REM Build frontend
echo [4/7] Building frontend image...
cd frontend
gcloud builds submit --tag %FRONTEND_IMAGE% .
if errorlevel 1 (
    echo ERROR: Frontend build failed.
    cd ..
    pause
    exit /b 1
)
cd ..

REM Deploy backend
echo [5/7] Deploying backend to Cloud Run...
gcloud run deploy banking-agent-backend ^
    --image %BACKEND_IMAGE% ^
    --platform managed ^
    --region %REGION% ^
    --allow-unauthenticated ^
    --set-env-vars GEMINI_API_KEY="%GEMINI_API_KEY%" ^
    --set-env-vars GEMINI_BASE_URL="https://generativelanguage.googleapis.com/v1beta" ^
    --port 8080 ^
    --memory 512Mi ^
    --cpu 1
if errorlevel 1 (
    echo ERROR: Backend deployment failed.
    pause
    exit /b 1
)

REM Get backend URL
echo [6/7] Retrieving backend URL...
for /f "tokens=*" %%i in ('gcloud run services describe banking-agent-backend --region=%REGION% --format="value(status.url)"') do set BACKEND_URL=%%i
echo Backend URL: !BACKEND_URL!

REM Deploy frontend
echo [7/7] Deploying frontend to Cloud Run...
gcloud run deploy banking-agent-frontend ^
    --image %FRONTEND_IMAGE% ^
    --platform managed ^
    --region %REGION% ^
    --allow-unauthenticated ^
    --set-env-vars BACKEND_URL="!BACKEND_URL!" ^
    --port 8080 ^
    --memory 512Mi ^
    --cpu 1
if errorlevel 1 (
    echo ERROR: Frontend deployment failed.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('gcloud run services describe banking-agent-frontend --region=%REGION% --format="value(status.url)"') do set FRONTEND_URL=%%i

echo.
echo ========================================
echo     Deployment Successful!
echo ========================================
echo.
echo Backend API:  !BACKEND_URL!
echo Frontend App: !FRONTEND_URL!
echo.
echo Your banking agent is now live!
echo.
pause

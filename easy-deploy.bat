@echo off
echo ========================================
echo   Banking Agent GCP Deployment
echo ========================================
echo.

REM Check if user has set environment variables
if "%GEMINI_API_KEY%"=="" (
    echo ERROR: GEMINI_API_KEY environment variable not set!
    echo Please run: set GEMINI_API_KEY=your_actual_api_key
    echo.
    pause
    exit /b 1
)

REM Set your project ID from environment or prompt
if "%GCP_PROJECT_ID%"=="" (
    set /p PROJECT_ID="Enter your GCP Project ID: "
) else (
    set PROJECT_ID=%GCP_PROJECT_ID%
)
set REGION=us-central1

echo Project ID: %PROJECT_ID%
echo Region: %REGION%
echo API Key: %GEMINI_API_KEY:~0,10%...
echo.

echo Step 1: Setting GCP project...
gcloud config set project %PROJECT_ID%
if errorlevel 1 (
    echo ERROR: Failed to set project. Make sure project ID is correct.
    pause
    exit /b 1
)

echo Step 2: Enabling required APIs...
gcloud services enable cloudbuild.googleapis.com run.googleapis.com containerregistry.googleapis.com
if errorlevel 1 (
    echo ERROR: Failed to enable APIs.
    pause
    exit /b 1
)

echo Step 3: Building backend Docker image...
cd backend
gcloud builds submit --tag gcr.io/%PROJECT_ID%/banking-agent-backend .
if errorlevel 1 (
    echo ERROR: Backend build failed.
    pause
    exit /b 1
)
cd ..

echo Step 4: Building frontend Docker image...
cd frontend
gcloud builds submit --tag gcr.io/%PROJECT_ID%/banking-agent-frontend .
if errorlevel 1 (
    echo ERROR: Frontend build failed.  
    pause
    exit /b 1
)
cd ..

echo Step 5: Deploying backend to Cloud Run...
gcloud run deploy banking-agent-backend ^
    --image gcr.io/%PROJECT_ID%/banking-agent-backend ^
    --platform managed ^
    --region %REGION% ^
    --allow-unauthenticated ^
    --set-env-vars GEMINI_API_KEY="%GEMINI_API_KEY%" ^
    --set-env-vars GEMINI_BASE_URL="https://generativelanguage.googleapis.com/v1beta" ^
    --port 8080 ^
    --memory 1Gi ^
    --cpu 1
if errorlevel 1 (
    echo ERROR: Backend deployment failed.
    pause
    exit /b 1
)

echo Step 6: Getting backend URL...
for /f "tokens=*" %%i in ('gcloud run services describe banking-agent-backend --region=%REGION% --format="value(status.url)"') do set BACKEND_URL=%%i
echo Backend URL: %BACKEND_URL%

echo Step 7: Deploying frontend to Cloud Run...
gcloud run deploy banking-agent-frontend ^
    --image gcr.io/%PROJECT_ID%/banking-agent-frontend ^
    --platform managed ^
    --region %REGION% ^
    --allow-unauthenticated ^
    --set-env-vars BACKEND_URL="%BACKEND_URL%" ^
    --port 8080 ^
    --memory 1Gi ^
    --cpu 1
if errorlevel 1 (
    echo ERROR: Frontend deployment failed.
    pause
    exit /b 1
)

echo Step 8: Getting frontend URL...
for /f "tokens=*" %%i in ('gcloud run services describe banking-agent-frontend --region=%REGION% --format="value(status.url)"') do set FRONTEND_URL=%%i

echo.
echo ========================================
echo     DEPLOYMENT SUCCESSFUL! 
echo ========================================
echo.
echo Backend API: %BACKEND_URL%
echo Frontend App: %FRONTEND_URL%
echo.
echo Your banking agent is now live!
echo Open the Frontend App URL in your browser.
echo.
pause
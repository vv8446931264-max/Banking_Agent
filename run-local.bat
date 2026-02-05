@echo off
echo ========================================
echo    Banking Agent - Local Development
echo ========================================
echo.

REM Load API key from .env file or environment
if "%GEMINI_API_KEY%"=="" (
    for /f "tokens=1,2 delims==" %%a in (.env) do (
        if "%%a"=="GEMINI_API_KEY" set GEMINI_API_KEY=%%b
    )
)
if "%GEMINI_API_KEY%"=="" (
    echo ERROR: GEMINI_API_KEY not set! Create a .env file with your key.
    echo Example: GEMINI_API_KEY=your_api_key_here
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please create it first: python -m venv .venv
    pause
    exit /b 1
)

echo Starting Banking Agent locally...
echo.
echo Backend will run on: http://localhost:8000
echo Frontend will run on: http://localhost:8501
echo.
echo Press Ctrl+C to stop both services
echo.

REM Start backend in background
start "Banking Agent Backend" cmd /k "cd backend && ..\\.venv\\Scripts\\activate && python -m uvicorn app:app --reload --port 8000"

REM Wait a moment for backend to start
timeout /t 3 /nobreak > nul

REM Start frontend
cd frontend
call ..\\.venv\\Scripts\\activate
python -m streamlit run streamlit_app.py

pause
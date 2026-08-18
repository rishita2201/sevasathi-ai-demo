@echo off
setlocal enabledelayedexpansion
title SevaSathi AI - Startup

echo ============================================
echo   SevaSathi AI - One-Command Startup
echo ============================================
echo.

REM ---- Check Ollama ----
echo [1/5] Checking Ollama...
where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo   WARNING: Ollama is not installed or not on PATH.
    echo   Download it from https://ollama.com and run: ollama pull qwen2.5:7b
    echo   The app will still start, but AI answers will show a degraded message.
) else (
    curl -s http://localhost:11434/api/tags >nul 2>nul
    if !errorlevel! neq 0 (
        echo   Ollama is installed but not running. Starting it now...
        start "Ollama" ollama serve
        timeout /t 3 /nobreak >nul
    ) else (
        echo   Ollama is already running.
    )
)
echo.

REM ---- Backend setup ----
echo [2/5] Setting up backend virtual environment...
cd backend
if not exist ".venv" (
    python -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -q -r requirements.txt
echo.

echo [3/5] Seeding database and ingesting knowledge base (safe to re-run)...
python scripts\seed_db.py
python scripts\ingest_knowledge.py
python scripts\generate_sample_pdfs.py
echo.

echo [4/5] Starting backend (FastAPI) on http://localhost:8000 ...
start "SevaSathi Backend" cmd /k ".venv\Scripts\activate.bat && uvicorn app.main:app --reload --port 8000"
cd ..
timeout /t 3 /nobreak >nul
echo.

REM ---- Frontend setup ----
echo [5/5] Starting frontend (Vite) on http://localhost:5173 ...
cd frontend
if not exist "node_modules" (
    call npm install
)
start "SevaSathi Frontend" cmd /k "npm run dev"
cd ..

echo.
echo ============================================
echo   SevaSathi AI is starting up!
echo   Backend:  http://localhost:8000/docs
echo   Frontend: http://localhost:5173
echo ============================================
pause

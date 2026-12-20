@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [setup] Creating .venv and installing requirements...
    python -m venv .venv || (echo Python not found. Install Python 3 first. & pause & exit /b 1)
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || (pause & exit /b 1)
)

if not exist ".env" echo [warn] .env not found: AI is off, offline extractor will be used. Copy .env.example to .env and set GROQ_API_KEY.

rem open the browser a few seconds after the server starts
start "" /b cmd /c "timeout /t 4 >nul & start http://127.0.0.1:5000"

".venv\Scripts\python.exe" run.py
pause

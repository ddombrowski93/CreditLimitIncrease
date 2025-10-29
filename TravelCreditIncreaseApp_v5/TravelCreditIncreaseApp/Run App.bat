@echo off
setlocal ENABLEDELAYEDEXPANSION
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
  echo [!] Python not found. Install Python 3.10+ and re-run.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [+] Creating virtual environment...
  python -m venv .venv
)

echo [+] Upgrading pip...
".venv\Scripts\python.exe" -m pip install --upgrade pip

echo [+] Installing requirements...
".venv\Scripts\python.exe" -m pip install -r requirements.txt

echo [+] Launching app...
start "" ".venv\Scripts\python.exe" -m streamlit run app.py --server.headless=false
pause

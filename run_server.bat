@echo off
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo Missing venv\Scripts\python.exe - create venv and: pip install -r requirements.txt
  pause
  exit /b 1
)
venv\Scripts\python.exe run_server.py
pause

@echo off
title BankFlow - FastAPI Server
cd /d "%~dp0"

if not exist ".env" (
    echo ERROR: Configure .env before starting.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 goto error
)

call .venv\Scripts\activate.bat

python -c "import fastapi, sqlalchemy, pg8000, multipart, werkzeug, openpyxl, requests, itsdangerous, jinja2" >nul 2>&1

if errorlevel 1 (
    python -m pip install -r requirements.txt
    if errorlevel 1 goto error
)

echo Checking PostgreSQL connection...

python -c "from backend.database import engine; from sqlalchemy import text; c=engine.connect(); print(c.execute(text('SELECT current_database()')).scalar()); c.close()"

if errorlevel 1 goto error

echo.
echo ========================================
echo BankFlow - Banking Management System
echo Website: http://127.0.0.1:8001
echo Swagger: http://127.0.0.1:8001/docs
echo ========================================
echo.

python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001

if errorlevel 1 goto error
exit /b 0

:error
echo.
echo Startup failed. Check Python and PostgreSQL.
pause
exit /b 1

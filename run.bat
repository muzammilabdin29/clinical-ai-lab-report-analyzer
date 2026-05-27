@echo off
title Clinical AI Lab Report Analyzer Runner
echo ========================================================
echo   🩺 Clinical AI - Smart Lab Report Analyzer Runner 🩺
echo ========================================================
echo.

:: Check if Python is installed
python --version >/dev/null 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in your system PATH!
    echo Please download and install Python 3.8+ first.
    pause
    exit /b
)

:: Navigate to backend
cd backend

:: Check if virtual environment exists, if not create it
if not exist venv (
    echo [INFO] Creating Python Virtual Environment (venv)...
    python -m venv venv
)

echo [INFO] Installing/updating backend dependencies...
:: Use the venv python to install requirements
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -r requirements.txt

echo.
echo [SUCCESS] Backend dependencies installed!
echo.

:: Start the FastAPI backend in a separate window
echo [INFO] Starting FastAPI Backend on port 8080...
start "Clinical AI Backend Server" cmd /c "venv\Scripts\python app.py"

:: Go back to root and open index.html in default browser
cd ..
echo [INFO] Opening the application in your default browser...
start index.html

echo.
echo ========================================================
echo   🎉 Successfully Launched!
echo   - Backend running in the new window on http://127.0.0.1:8080
echo   - Frontend UI opened in your default web browser
echo ========================================================
echo.
pause

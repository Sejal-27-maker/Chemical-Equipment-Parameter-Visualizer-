@echo off
title Chemical Equipment Visualizer - Launcher
color 0A

echo ============================================
echo   Chemical Equipment Parameter Visualizer
echo ============================================
echo.

:: Check if Node.js is in PATH, if not add it
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo Adding Node.js to PATH...
    set "PATH=C:\Program Files\nodejs;%PATH%"
)

:: Navigate to project directory
cd /d "%~dp0"

echo Starting Backend Server...
start "Backend - Django" cmd /k "cd backend && venv\Scripts\python manage.py runserver"

:: Wait a moment for backend to initialize
timeout /t 3 /nobreak >nul

echo Starting Web Frontend...
start "Frontend - React" cmd /k "cd frontend-web && npm run dev"

:: Wait for frontend to start
timeout /t 5 /nobreak >nul

echo.
echo ============================================
echo   Application Started!
echo ============================================
echo.
echo   Backend API:  http://localhost:8000
echo   Web App:      http://localhost:3000
echo.
echo   Opening browser...
echo ============================================

:: Open the web app in default browser
start http://localhost:3000

echo.
echo Press any key to close this window...
echo (The servers will continue running in their windows)
pause >nul

@echo off
echo ========================================================
echo       Land Registration System - Quick Start
echo ========================================================
echo.
echo 1. Opening Web Browser...
start "" "http://127.0.0.1:8000"

echo 2. Starting Django Server...
echo    (Press Ctrl+C to stop the server)
echo.

python manage.py runserver --noreload

pause

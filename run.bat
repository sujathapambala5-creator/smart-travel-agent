@echo off
echo ==================================================
echo      Sojourn Travel Agent - Launcher
echo ==================================================
echo.
echo [1/2] Installing Dependencies...
echo (This makes sure uvicorn and fastapi are installed)
python -m pip install -r requirements.txt
echo.
echo [2/2] Starting Backend Server...
cd backend
python -m uvicorn server:app --reload
pause

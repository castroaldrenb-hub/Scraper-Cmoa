@echo off
echo ========================================
echo   Cmoa Scraper - Build Executable
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo [2/3] Building executable...
python -m PyInstaller --onefile --windowed --name "CmoaScraper" cmoa_scraper_gui.py
if %errorlevel% neq 0 (
    echo ERROR: Failed to build executable.
    pause
    exit /b 1
)

echo.
echo [3/3] Build complete!
echo.
echo The executable is located at: dist\CmoaScraper.exe
echo.
pause

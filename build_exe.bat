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
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
pip install -r requirements.txt

echo.
echo [2/3] Building executable...
pyinstaller --onefile --windowed --name "CmoaScraper" --icon=NONE cmoa_scraper_gui.py

echo.
echo [3/3] Build complete!
echo.
echo The executable is located at: dist\CmoaScraper.exe
echo.
pause

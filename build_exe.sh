#!/bin/bash

echo "========================================"
echo "  Cmoa Scraper - Build Executable"
echo "========================================"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed."
    echo "Please install Python from https://www.python.org/downloads/"
    exit 1
fi

echo "[1/3] Installing dependencies..."
pip3 install -r requirements.txt

echo
echo "[2/3] Building executable..."
pyinstaller --onefile --windowed --name "CmoaScraper" cmoa_scraper_gui.py

echo
echo "[3/3] Build complete!"
echo
echo "The executable is located at: dist/CmoaScraper"
echo

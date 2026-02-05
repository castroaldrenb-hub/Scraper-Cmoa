# Cmoa Publisher Scraper

A desktop application to scrape content from Cmoa publishers with a user-friendly GUI.

## Features

- **Publisher ID Input**: Enter any publisher ID (no longer hardcoded)
- **Configurable Settings**: Set max pages and batch size
- **Real-time Progress**: View scraping progress and logs
- **Stop/Start Control**: Stop scraping at any time
- **Auto-save**: Results saved in batches to CSV files on your Desktop

## Quick Start

### Option 1: Run directly with Python

1. Install Python 3.7+ from https://www.python.org/downloads/
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python cmoa_scraper_gui.py
   ```

### Option 2: Build as Executable

**Windows:**
```batch
build_exe.bat
```

**Linux/macOS:**
```bash
chmod +x build_exe.sh
./build_exe.sh
```

The executable will be created in the `dist/` folder.

## Usage

1. Launch the application
2. Enter the **Publisher ID** (e.g., 76, 78, etc.)
3. Set **Max Pages** (0 for unlimited)
4. Set **Batch Size** (saves CSV every N pages)
5. Click **Start Scraping**
6. Results are saved to `Desktop/cmoa_scraper_results/`

## Output

CSV files contain the following columns:
- Title (JP) - Original Japanese title
- Title (EN) - Auto-translated English title
- Author - Author name
- Rating - Rating score
- Reviews - Number of reviews
- Raw Info - Raw text snippet for debugging

## Requirements

- Python 3.7+
- requests
- beautifulsoup4
- deep-translator
- tkinter (included with Python)

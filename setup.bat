@echo off
echo ========================================
echo eCourts Fetcher - Setup Script
echo ========================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://www.python.org/
    pause
    exit /b 1
)

echo Python found!
python --version
echo.

echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo You can now use the tool:
echo   python ecourts_fetcher.py --help
echo.
echo To start the web API:
echo   python web_api.py
echo.
echo See QUICKSTART.md for usage examples.
echo.
pause

@echo off
echo ========================================
echo Starting AI Resume Analyzer
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first.
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Starting Streamlit application...
echo.
echo The application will open in your default web browser.
echo Press Ctrl+C to stop the server.
echo.

streamlit run app.py

pause

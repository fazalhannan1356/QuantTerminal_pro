@echo off
echo.
echo ==========================================
echo   Quant Trading Terminal - Quick Start
echo ==========================================
echo.

REM Use .venv if it exists, otherwise venv
if exist ".venv\Scripts\python.exe" (
    set "VENV=.venv"
    echo Using existing .venv
) else if exist "venv\Scripts\python.exe" (
    set "VENV=venv"
    echo Using existing venv
) else (
    echo Creating virtual environment...
    py -m venv .venv 2>nul || python -m venv .venv 2>nul
    if exist ".venv\Scripts\python.exe" (
        set "VENV=.venv"
    ) else (
        echo ERROR: Could not create venv. Install Python and add it to PATH.
        echo Then run: .\.venv\Scripts\python.exe -m pip install -r requirements.txt
        echo Then run: .\.venv\Scripts\python.exe -m streamlit run app.py
        exit /b 1
    )
)
echo.

REM Install/upgrade dependencies using venv Python (no PATH needed)
echo Installing dependencies...
"%CD%\%VENV%\Scripts\python.exe" -m pip install -r requirements.txt
echo.

REM Launch Streamlit using venv Python
echo ==========================================
echo   Starting Quant Trading Terminal...
echo ==========================================
echo.
echo Opening browser at http://localhost:8501
echo Press Ctrl+C to stop the server
echo.
"%CD%\%VENV%\Scripts\python.exe" -m streamlit run app.py

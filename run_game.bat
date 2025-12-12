@echo off
cls
cd /d "%~dp0"
set VENV_DIR=.venv

echo ==================================================
echo      Z SURVIVAL - ISOLATED ENVIRONMENT SETUP
echo ==================================================

:: 1. Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found! Attempting to install via Winget...
    winget install -e --id Python.Python.3
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install Python. Please install manually from python.org.
        pause
        exit /b
    )
    echo Python installed. Please RESTART this script.
    pause
    exit /b
)

:: 2. Check/Create Virtual Environment
if not exist "%VENV_DIR%" (
    echo [SETUP] Creating virtual environment .venv...
    python -m venv %VENV_DIR%
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b
    )
    echo [SETUP] Environment created.
) else (
    echo [INFO] Virtual environment found.
)

:: 3. Activate Environment
echo [INFO] Activating isolated environment...
call "%VENV_DIR%\Scripts\activate.bat"
if %errorlevel% neq 0 (
    echo [ERROR] Failed to activate environment.
    pause
    exit /b
)

:: 4. Install Dependencies
echo [INFO] Checking dependencies...
python -m pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo [WARN] Dependencies missing or check failed. Retrying with verbose output...
    python -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Critical failure installing dependencies.
        pause
        exit /b
    )
)
echo [INFO] Dependencies verified.

:: 5. Run Game
cls
echo Starting Game in Isolated Container...
echo ==================================================
python main.py
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] The game crashed with error code %errorlevel%.
    pause
) else (
    echo.
    echo Game finished successfully.
    echo [MAINTENANCE] Updating File Manifest...
    python tools/update_manifest.py
)

deactivate
exit /b
@echo off
echo Backing up z_survival to S:\z_survival using ZIP-based transfer...
echo.
call .venv\Scripts\activate.bat

echo Running Pre-Backup Configuration (Release Setup)...
python tools\pre_compile_check.py --setup
if %errorlevel% neq 0 (
    echo [ERROR] Config setup failed! Backup aborted.
    pause
    exit /b 1
)

echo.
powershell -ExecutionPolicy Bypass -File "%~dp0tools\transfer_project.ps1" -Destination "S:\z_survival"
set TRANS_ERR=%errorlevel%

echo.
echo Restoring Development Settings...
python tools\pre_compile_check.py --restore

echo.
if %TRANS_ERR% equ 0 (
    echo Backup completed successfully.
) else (
    echo Backup finished with errors ^(Exit Code: %TRANS_ERR%^).
)
pause

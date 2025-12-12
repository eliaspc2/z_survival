@echo off
echo Compiling ZSurvival.exe...
echo.

if not exist "tools\ZSurvival.spec" (
    echo [ERROR] tools\ZSurvival.spec not found!
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat

echo Running Pre-Compile Configuration (Release Setup)...
python tools\pre_compile_check.py --setup
if %errorlevel% neq 0 (
    echo [ERROR] Config setup failed! Compilation aborted.
    pause
    exit /b 1
)

echo.
pyinstaller "tools\ZSurvival.spec" --clean --noconfirm

if %errorlevel% equ 0 (
    echo.
    echo Compilation SUCCESS!
    
    REM Get Version
    for /f "tokens=*" %%i in ('python tools\get_version.py') do set VERSION=%%i
    
    REM Rename and Report
    echo Version found: %VERSION%
    move /Y "dist\ZSurvival.exe" "dist\ZSurvival_%VERSION%.exe"
    echo Executable created: dist\ZSurvival_%VERSION%.exe
    
    echo.
    echo Restoring Development Settings...
    python tools\pre_compile_check.py --restore
) else (
    echo.
    echo Compilation FAILED.
    echo Restoring Development Settings...
    python tools\pre_compile_check.py --restore
)
pause

@echo off
:: ==============================================================================
:: ZZLUXORA v10.1 - One-Click Stage Lighting Console Launcher (Windows 10/11)
:: ==============================================================================

cd /d "%~dp0"
set PYTHONUTF8=1
set PYTHONUNBUFFERED=1

set "PYTHON_BIN="
if exist ".venv\Scripts\python.exe" (
    set "PYTHON_BIN=.venv\Scripts\python.exe"
) else (
    where python >nul 2>nul
    if %errorlevel% equ 0 (
        set "PYTHON_BIN=python"
    )
)

if not defined PYTHON_BIN (
    echo [ERROR] Python tidak ditemukan di .venv\Scripts\python.exe maupun sistem Windows PATH!
    pause
    exit /b 1
)

echo ==================================================
echo [ZZLUXORA] v10.1.0 - Stage Lighting Console
echo ==================================================
echo Memulai antarmuka konsol panggung...

"%PYTHON_BIN%" main.py %*

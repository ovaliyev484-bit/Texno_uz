@echo off
title Malika AI OS - Auto Setup & Run
color 0b
cls

echo ======================================================
echo           MALIKA AI OS - AUTO SETUP & RUN
echo ======================================================
echo.

set "APP_DIR=%~dp0"
cd /d "%APP_DIR%"

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Python topilmadi. Bootstrap ishga tushyapti...
    call "%APP_DIR%BOOTSTRAP_MALIKA.bat"
    exit /b %errorlevel%
)

:: Check for Virtual Environment
if not exist ".venv" (
    echo [INFO] Virtual muhit yaratilmoqda...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Virtual muhit yaratib bo'lmadi.
        pause
        exit /b 1
    )
    echo [OK] Virtual muhit yaratildi.
)

set "VENV_PY=%APP_DIR%.venv\Scripts\python.exe"

:: If key libs missing, ask permission to install
echo [INFO] Kutubxonalar tekshirilmoqda...
"%VENV_PY%" -c "import importlib.util as u,sys; sys.exit(0 if (u.find_spec('google.genai') and u.find_spec('requests')) else 1)" >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [RUXSAT] Ustoz, kerakli kutubxonalar yo'q yoki to'liq emas.
    echo         O'zim avtomatik o'rnatib tayyorlab beraymi? (Y/N)
    set /p "OK_INSTALL=> "
    if /I not "%OK_INSTALL%"=="Y" (
        echo [OK] O'rnatish bekor qilindi. Malika cheklangan (offline/text-only) rejimda ishlashi mumkin.
        echo      Agar keyin o'rnatmoqchi bo'lsangiz: python setup.py --profile core
        echo.
    ) else (
        echo [INFO] Kutubxonalar o'rnatilmoqda (core profil)...
        "%VENV_PY%" setup.py --profile core
        if %errorlevel% neq 0 (
            echo [ERROR] Setup jarayonida xatolik yuz berdi.
            pause
            exit /b 1
        )
    )
)

:: Check Playwright
"%VENV_PY%" -m playwright install --help >nul 2>&1
if %errorlevel% == 0 (
    echo [INFO] Playwright brauzerlari tekshirilmoqda...
    "%VENV_PY%" -m playwright install chromium
)

echo.
echo [OK] Hammasi tayyor! Malika ishga tushmoqda...
echo.
echo ======================================================

:: Run the app
"%VENV_PY%" main.py

if %errorlevel% neq 0 (
    echo.
    echo [!] Dastur to'xtadi. Xatolik borligini tekshiring.
    pause
)

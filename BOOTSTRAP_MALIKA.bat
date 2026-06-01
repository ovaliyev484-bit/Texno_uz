@echo off
setlocal EnableExtensions EnableDelayedExpansion
if /I "%BOOT_DEBUG%"=="1" echo on
title Malika AI OS - Bootstrap
color 0b
cls

echo ======================================================
echo            MALIKA AI OS - BOOTSTRAP
echo   (Python + Kutubxonalar + (ixtiyoriy) Modellar)
echo ======================================================
echo.

set "APP_DIR=%~dp0"
cd /d "%APP_DIR%"

set "PROFILE=core"
if /I "%~1"=="full" set "PROFILE=full"

set "PS=powershell -NoProfile -ExecutionPolicy Bypass -Command"

:: ---------------- Detect Python ----------------
set "PYEXE="
if exist "%APP_DIR%.venv\Scripts\python.exe" set "PYEXE=%APP_DIR%.venv\Scripts\python.exe"
if not defined PYEXE if exist "%APP_DIR%python\python.exe" set "PYEXE=%APP_DIR%python\python.exe"
if not defined PYEXE (
  py -3 --version >nul 2>&1
  if !errorlevel! EQU 0 set "PYEXE=py -3"
)
if not defined PYEXE (
  python --version >nul 2>&1
  if !errorlevel! EQU 0 set "PYEXE=python"
)

if not defined PYEXE (
  echo [INFO] Python topilmadi.
  echo.
  echo [RUXSAT - 1/4]
  echo Python kerak ^(Malika ishga tushishi uchun^).
  echo Savol: Pythonni avtomatik o'rnatib beraymi?
  echo Javob: ^(Y/N^)  [default: Y]
  set /p OK_PY=^>
  if "!OK_PY!"=="" set "OK_PY=Y"
  if /I not "!OK_PY!"=="Y" (
    echo [STOP] Python bo'lmasa Malika to'liq ishga tushmaydi.
    pause
    exit /b 1
  )

  winget --version >nul 2>&1
  if !errorlevel! EQU 0 (
    echo [INFO] Winget orqali Python o'rnatilmoqda...
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  )

  :: Re-check after install attempt
  py -3 --version >nul 2>&1
  if !errorlevel! EQU 0 set "PYEXE=py -3"
  if not defined PYEXE (
    python --version >nul 2>&1
    if !errorlevel! EQU 0 set "PYEXE=python"
  )

  if not defined PYEXE (
    echo [INFO] Winget ishlamadi yoki yo'q. Embeddable Python yuklab olinadi...
    set "PYDIR=%APP_DIR%python"
    if not exist "!PYDIR!" mkdir "!PYDIR!"

    set "PY_ZIP=!PYDIR!\python-embed.zip"
    set "PY_URL=https://www.python.org/ftp/python/3.12.4/python-3.12.4-embed-amd64.zip"
    echo [INFO] Download: !PY_URL!
    %PS% "Invoke-WebRequest -Uri '!PY_URL!' -OutFile '!PY_ZIP!'"
    if not exist "!PY_ZIP!" (
      echo [ERROR] Python yuklab olinmadi.
      pause
      exit /b 1
    )
    %PS% "Expand-Archive -Path '!PY_ZIP!' -DestinationPath '!PYDIR!' -Force"

    if exist "!PYDIR!\python312._pth" (
      %PS% "$p='!PYDIR!\\python312._pth'; $t=Get-Content $p; if(($t -join \"`n\") -notmatch 'import site'){ Add-Content -Path $p -Value 'import site' }"
    )

    set "PYEXE=!PYDIR!\python.exe"
  )
)

echo [OK] Python: %PYEXE%

:: ---------------- Ensure venv ----------------
if not exist "%APP_DIR%.venv\Scripts\python.exe" (
  echo [INFO] Virtual muhit yaratilmoqda...
  %PYEXE% -m venv .venv
  if errorlevel 1 (
    echo [ERROR] Virtual muhit yaratib bo'lmadi.
    pause
    exit /b 1
  )
)
set "VENV_PY=%APP_DIR%.venv\Scripts\python.exe"

:: ---------------- Install deps (ask) ----------------
echo.
echo [RUXSAT - 2/4]
echo Kutubxonalar (%PROFILE%) kerak.
echo Savol: barchasini avtomatik o'rnatib tayyorlaymi?
echo Javob: (Y/N)  [default: Y]
set /p OK_DEPS=^>
if "!OK_DEPS!"=="" set "OK_DEPS=Y"
if /I "!OK_DEPS!"=="Y" (
  "%VENV_PY%" setup.py --profile %PROFILE%
  if errorlevel 1 (
    echo [ERROR] Setup xatolik bilan tugadi.
    pause
    exit /b 1
  )
) else (
  echo [OK] O'rnatish o'tkazib yuborildi.
)

:: ---------------- Optional: Ollama + model ----------------
echo.
echo [RUXSAT - 3/4]
echo Oflayn model xohlaysizmi? (Ollama + llama3)
echo Javob: (Y/N)  [default: Y]
set /p OK_OLLAMA=^>
if "!OK_OLLAMA!"=="" set "OK_OLLAMA=Y"
if /I "!OK_OLLAMA!"=="Y" (
  ollama --version >nul 2>&1
  if !errorlevel! NEQ 0 (
    winget --version >nul 2>&1
    if !errorlevel! EQU 0 (
      echo [INFO] Ollama o'rnatilmoqda ^(winget^)...
      winget install -e --id Ollama.Ollama --accept-package-agreements --accept-source-agreements
    )
  )
  ollama --version >nul 2>&1
  if !errorlevel! EQU 0 (
    echo [INFO] Model yuklanmoqda: llama3
    ollama pull llama3
  ) else (
    echo [WARN] Ollama o'rnatilmadi.
  )
)

:: ---------------- Optional: ADB platform-tools ----------------
echo.
echo [RUXSAT - 4/4]
echo Telefon xabarlarini avtomatik o'qish uchun ADB (platform-tools) kerak.
echo Javob: (Y/N)  [default: Y]
set /p OK_ADB=^>
if "!OK_ADB!"=="" set "OK_ADB=Y"
if /I "!OK_ADB!"=="Y" (
  set "ADB_ZIP=%APP_DIR%platform-tools.zip"
  set "ADB_URL=https://dl.google.com/android/repository/platform-tools-latest-windows.zip"
  echo [INFO] Download: !ADB_URL!
  %PS% "Invoke-WebRequest -Uri '!ADB_URL!' -OutFile '!ADB_ZIP!'"
  if exist "!ADB_ZIP!" (
    %PS% "Expand-Archive -Path '!ADB_ZIP!' -DestinationPath '%APP_DIR%' -Force"
    echo [OK] ADB tayyor: %APP_DIR%platform-tools\adb.exe
  ) else (
    echo [WARN] ADB yuklab olinmadi.
  )
)

echo.
echo [OK] Tayyor. Malika ishga tushyapti...
echo ======================================================
echo.

"%VENV_PY%" main.py
if errorlevel 1 (
  echo.
  echo [!] Malika to'xtadi. Terminaldagi xatoni yuboring, tuzatib beraman.
  pause
)

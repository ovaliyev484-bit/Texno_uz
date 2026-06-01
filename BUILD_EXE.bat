@echo off
title Malika AI OS - EXE Builder
color 0becho 
cls

echo ======================================================
echo           MALIKA AI OS - EXE BUILD SYSTEM
echo ======================================================
echo.

set "APP_DIR=%~dp0"
cd /d "%APP_DIR%"

if not exist ".venv\Scripts\python.exe" goto NO_VENV

echo [INFO] Running PyInstaller build using virtual environment...
.venv\Scripts\pyinstaller --clean main.spec
if %errorlevel% neq 0 goto BUILD_FAILED

echo.echo 
echo [INFO] Copying essential runtime directories to dist...

xcopy /E /I /Y "static" "dist\static"
xcopy /E /I /Y "core" "dist\core"
xcopy /E /I /Y "config" "dist\config"
xcopy /E /I /Y "html" "dist\html"
xcopy /E /I /Y "emotions" "dist\emotions"
xcopy /E /I /Y "security" "dist\security"
xcopy /E /I /Y "memory" "dist\memory"

echo.
echo ======================================================
echo           APPLYING CERTIFICATE (CODE SIGNING)
echo ======================================================
echo [INFO] Antivirus dasturlari uchun EXE fayl imzolanmoqda...
if exist "malika.pfx" (
    signtool sign /f "malika.pfx" /p "YOUR_PASSWORD" /t http://timestamp.digicert.com /fd SHA256 "dist\Malik.exe"
    if %errorlevel% neq 0 (
        echo [WARNING] Sertifikatlashda xato yuz berdi. (signtool o'rnatilmagan yoki parol xato)
    ) else (
        echo [OK] Dastur muvaffaqiyatli imzolandi! Antiviruslar endi buni ishonchli deb topadi.
    )
) else (
    echo [WARNING] malika.pfx sertifikati topilmadi. Imzolash bekor qilindi.
)

echo.
echo ======================================================
echo           BUILD SUCCESSFUL!
echo ======================================================
echo.
echo [OK] Standalone executable ready in:
echo      dist\Malik.exe
echo.
pause
exit /b 0

:NO_VENV
echo [ERROR] Virtual environment (.venv) not found!
echo Please run RUN_APP.bat first to set up the environment.
pause
exit /b 1

:BUILD_FAILED
echo.
echo [ERROR] PyInstaller compilation failed!
pause
exit /b 1

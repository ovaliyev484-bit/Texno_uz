@echo off
REM ============================================================================
REM MALIKA OFFLINE MODE LAUNCHER
REM ============================================================================
REM Oflayn rejimini boshlash va boshqarish

setlocal enabledelayedexpansion

cd /d "%~dp0"

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                MALIKA OFFLINE MODE LAUNCHER               ║
echo ║                  Oflayn Rejim Ishga Tushesh               ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (Malika AI Offline Mode
    echo ❌ Python topilmadi! Python o'rnatib oling.
    pause
    exit /b 1
)

echo ✅ Python topildi
echo.

REM Check virtual environment
if not exist ".venv\Scripts\activate.bat" (
    echo ⚠️ Virtual environment topilmadi
    echo 🔧 Yaratilmoqda...
    python -m venv .venv
    echo ✅ Virtual environment yaratildi
)

REM Activate venv
call .venv\Scripts\activate.bat
echo ✅ Virtual environment faolashtirildi

echo.
echo 📦 Paketlar tekshirilmoqda...
pip install -q -r requirements.txt >nul 2>&1
echo ✅ Paketlar tayyor

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║ OFLAYN REJIM OPTSIYALARI                                   ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo 1. Oflayn Rejimi Boshlash
echo 2. Diktovka Rejimi
echo 3. Oflayn Buyyalarni Test
echo 4. Tarmoq Status
echo 5. Joylashuvni Aniqlash
echo 6. Hamma Testlarni Run
echo 7. Exit
echo.

set /p choice="Tanlovingizni kiriting (1-7): "

if "%choice%"=="1" (
    echo.
    echo 🔌 Oflayn rejim boshlanimoqda...
    python -c "from actions.offline_manager import offline_manager; result = offline_manager({'action': 'start'}); print(result)"
    echo ✅ Oflayn rejim faol
    echo.
    pause
) else if "%choice%"=="2" (
    echo.
    echo 📝 Diktovka rejimi boshlanimoqda...
    python -c "from actions.enhanced_dictation import enhanced_dictation; result = enhanced_dictation({'action': 'start', 'language': 'uz'}); print(result)"
    echo ✅ Diktovka faol
    echo.
    pause
) else if "%choice%"=="3" (
    echo.
    echo 🧪 Oflayn buyularni test qilmoqda...
    python -c "^
from core.offline_mode import OfflineMode; ^
om = OfflineMode(); ^
commands = ['merhaba', 'soni', 'sana', 'kalkulyator']; ^
for cmd in commands: ^
    result = om.process_command_offline(cmd); ^
    print(f'✅ {cmd} → {result.get(\"action\")}')"
    echo ✅ Testlar tugadi
    echo.
    pause
) else if "%choice%"=="4" (
    echo.
    echo 🌐 Tarmoq status tekshirilmoqda...
    python -c "from actions.offline_manager import offline_manager; result = offline_manager({'action': 'network_check'}); print(result)"
    echo.
    pause
) else if "%choice%"=="5" (
    echo.
    echo 📍 Joylashuv aniqlanimoqda...
    python -c "from actions.offline_manager import offline_manager; result = offline_manager({'action': 'location'}); print(result)"
    echo.
    pause
) else if "%choice%"=="6" (
    echo.
    echo 🧪 Hamma testlar run qilinimoqda...
    python tests/test_offline_integration.py
    echo.
    pause
) else if "%choice%"=="7" (
    echo 👋 Xayr!
    exit /b 0
) else (
    echo ❌ Noto'g'ri tanlov!
    pause
    goto :start
)

pause

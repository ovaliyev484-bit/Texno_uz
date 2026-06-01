@echo off
title Malika AI — Startup System
echo [Malika AI] Tizim tekshirilmoqda...

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [Malika AI] ⚠️ Python topilmadi.
    echo [Malika AI] 📥 Python o'rnatilmoqda (winget)...
    winget install --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
    if %errorlevel% neq 0 (
        echo [Malika AI] ❌ Pythonni o'rnatib bo'lmadi. Iltimos, o'zingiz o'rnating.
        pause
        exit /b
    )
    echo [Malika AI] ✅ Python o'rnatildi. Iltimos, ushbu faylni qayta ishga tushiring.
    pause
    exit /b
)

echo [Malika AI] 🚀 Malika ishga tushmoqda...
python main.py
pause

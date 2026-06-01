@echo off
title Malika AI Ecosystem - Mustaqil Tizim
color 0b

echo.
echo ========================================================
echo     MALIKA AI - GIBRID VA MUSTAQIL TIZIM ISHGA TUSHYAPTI
echo ========================================================
echo.

echo [1/3] Shaxsiy API Portal (MALIKA_API_KEY markazi) ishga tushirilmoqda...
start "Malika API Portal" cmd /c "python services\api_portal\main.py"

echo.
echo [2/3] Mahalliy AI Dvigateli (Ollama) tekshirilmoqda...
rem Check if Ollama is running, if not start it silently in background
tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="1" (
    echo Ollama ishga tushirilmoqda...
    start /b ollama serve
) else (
    echo Ollama allaqachon ishlamoqda.
)

echo.
echo [3/3] Malika AI (Asosiy Dastur) yuklanmoqda...
echo.

python main.py

echo.
echo Dastur yakunlandi.
pause

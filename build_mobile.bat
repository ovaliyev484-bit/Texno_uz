@echo off
echo ===================================================
echo   Malika AI Mobile App Builder (Capacitor)
echo ===================================================
echo.

cd mobile-app

echo [1/3] Dependencies tekshirilmoqda...
if not exist node_modules (
    echo node_modules topilmadi. Install qilinmoqda...
    call npm install
)

echo [2/3] Web fayllarni sinxronizatsiya qilish...
call npx cap sync android

echo [3/3] Android loyihasini ochish...
echo Android Studio-da loyihani oching va 'Build APK' ni tanlang.
call npx cap open android

echo.
echo ===================================================
echo   Tayyor! Android Studio-da 'Run' yoki 'Build' qiling.
echo ===================================================
pause

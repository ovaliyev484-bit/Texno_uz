@echo off
echo [Malika AI] Kutubxonalarni o'rnatish boshlanmoqda...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo [Malika AI] Qo'shimcha kutubxonalar o'rnatilmoqda...
pip install paho-mqtt psutil pyttsx3 comtypes pythoncom-browser playwright pyautogui pyperclip opencv-python numpy mss psutil send2trash pycaw win10toast duckduckgo-search youtube-transcript-api flask flask-socketio python-telegram-bot deepface
echo [Malika AI] Hammasi tayyor! 
pause

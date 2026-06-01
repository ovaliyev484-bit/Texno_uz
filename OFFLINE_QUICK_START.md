# 🔌 OFFLINE MODE - QUICK START GUIDE

## ⚡ Tez Boshlash

### 1. **Paketlarni O'rnatish**

```bash
# Offline mode paketlarini o'rnatish
pip install -r requirements.txt

# Yoki individual:
pip install vosk speech-recognition pyttsx3
```

### 2. **Offline Rejimini Boshlash**

```bash
# Windows
OFFLINE_MODE_LAUNCHER.bat

# Linux/Mac
python -c "from actions.offline_manager import offline_manager; offline_manager({'action': 'start'})"
```

## 🎤 DIKTOVKA REJIMI

### Boshlash

```python
from actions.enhanced_dictation import enhanced_dictation

# Diktovkani boshlash
enhanced_dictation({"action": "start", "language": "uz"})
```

### Buyyalar

- **"to'xtat"** - Diktovkani to'xtat
- **"tugat"** - Diktovkani tugat

### Matnni Olish

```python
result = enhanced_dictation({"action": "buffer"})
print(result["text"])  # Yozilgan matn
```

## 🎤 OFLAYN TINGLASH

### Boshlash

```python
from actions.offline_manager import offline_manager

# Oflayn tinglashni boshlash
offline_manager({"action": "listen"})
```

### Oflayn Buyyalar

| Buyu | Tafsiri |
|------|---------|
| `merhaba` | Salomlash |
| `assalomu alaikum` | Salomlash |
| `soni` | Vaqtni ko'rsatish |
| `sana` | Sanani ko'rsatish |
| `kalkulyator` | Calculator ochish |
| `brauzer` | Browser ochish |
| `oyna` | Notepad ochish |
| `slayd` | PowerPoint ochish |
| `rasmlar` | Explorer ochish |
| `oflayn` | Status ko'rsatish |

## 🔊 OFFLINE NUTQ (TTS)

### Manual Nutq

```python
from core.offline_mode import OfflineMode

om = OfflineMode()
om.speak_offline("Assalomu alaikum, Ustoz!")
```

### Xususiyatlar

- ✅ Oflayn ishlaydi (internet kerak emas)
- ✅ Tez va tiniq
- ✅ Erkak va ayol ovozlar
- ✅ Multi-language support

## 📡 TARMOQ BOSHQARUVI

### Avtomatik Ulanish

```python
from actions.offline_manager import offline_manager

# Avtomatik tarmoq monitoring
offline_manager({"action": "start"})  # Auto-reconnect enabled
```

### Tarmoq Status

```python
result = offline_manager({"action": "network_check"})
# Output: "✅ Tarmoq ulanilgan" yoki "❌ Tarmoq ulanmagan"
```

## 📍 JOYLASHUV ANIQLASH

### Joylashuvni Olish

```python
from actions.offline_manager import offline_manager

result = offline_manager({"action": "location"})
# Output: {"city": "Tashkent", "country": "Uzbekistan", ...}
```

## 🧪 TESTLAR

### Hamma Testlarni Run

```bash
# Windows
OFFLINE_MODE_LAUNCHER.bat
# Keyin 6 ni tanlang

# Linux/Mac
python tests/test_offline_integration.py
```

### Individual Test

```python
# Oflayn buyyalarni test
from core.offline_mode import OfflineMode
om = OfflineMode()

result = om.process_command_offline("merhaba")
print(result)  # {"action": "greet", "text": "Assalomu alaikum, Ustoz!"}
```

## ⚙️ ADVANCED USAGE

### Custom Oflayn Buyu Qo'shish

```python
from core.offline_mode import OfflineMode

class MyOfflineMode(OfflineMode):
    def process_command_offline(self, command: str) -> dict:
        result = super().process_command_offline(command)
        
        # Custom buyyalar
        command = command.lower().strip()
        if "mening nomai" in command:
            return {"action": "show_name", "text": "Men Malik, sizning AI assistant!"}
        
        return result

om = MyOfflineMode()
result = om.process_command_offline("mening nomai")
```

### Diktovka Bufferini Saqlash

```python
from actions.enhanced_dictation import enhanced_dictation
import json

# Bufferdan matn olish
result = enhanced_dictation({"action": "buffer"})
buffer_data = json.loads(result)

# Faylga saqlash
with open("dictation.txt", "w", encoding="utf-8") as f:
    f.write(buffer_data["text"])
```

### Network Monitoring

```python
from core.offline_mode import OfflineMode
import time

om = OfflineMode()
om.start_auto_network_thread()

# 2 daqiqa monitoring
for i in range(24):
    print(f"Online: {om.is_online}")
    time.sleep(5)
```

## 🆘 MUAMMOLARI VA YECHIMI

### Problem: "Vosk o'rnatilmagan"

**Yechim:**
```bash
pip install vosk vosk-model-uz
```

### Problem: pyttsx3 ovoz chiqarmaydi

**Windows:**
```bash
pip install --upgrade pyttsx3
# Keyin computer reboot qilish
```

**Linux:**
```bash
sudo apt-get install espeak
pip install pyttsx3
```

### Problem: Microphone indexnumeri noto'g'ri

**Yechim:**
```python
import speech_recognition as sr

# Mavjud microphones ni topish
sr_recognizer = sr.Recognizer()
for i, name in enumerate(sr.Microphone.list_microphone_names()):
    print(f"{i}: {name}")
```

## 📊 ARCHITECTURE

```
Offline Mode
├── Oflayn Nutq (pyttsx3) ✅
├── Oflayn Tinglash (Vosk/SpeechRec) 🚀
├── Buyu Qayta Ishlash
│   ├── Oflayn Buyyalar
│   ├── Sistem Buyulari
│   └── Foydalanuvchi Buyulari
├── Tarmoq Monitoring
│   ├── Connection Check
│   ├── Auto-Reconnect
│   └── WiFi Management
└── Joylashuv Aniqlash
    ├── IP Geolocation
    ├── System Info
    └── Manual Input
```

## 🎯 PERFORMANCE TIPS

1. **Vosk Modelini Offline Saqlash**
   - Model fayllarini qo'l bilan yuklab oling
   - Dastur papkasida saqlang

2. **pyttsx3 Optimallashtirish**
   - `rate` parametrni 150-180 ga o'rnating
   - `volume` ni 0.8-0.9 ga o'rnating

3. **Memory Optimization**
   - Diktovka bufferini vaqti-vaqti bilan tozalang
   - Katta fayllarni chunks bilan qayta ishlang

## 📚 DOKUMENTATSIYA

- [OFFLINE_MODE.md](docs/OFFLINE_MODE.md) - Batafsil dokumentatsiya
- [test_offline_integration.py](tests/test_offline_integration.py) - Integration testlar
- [offline_mode.py](core/offline_mode.py) - Source code
- [enhanced_dictation.py](actions/enhanced_dictation.py) - Diktovka kodi

## ✅ CHECKLIST

- [ ] Vosk o'rnatildi
- [ ] speech_recognition o'rnatildi
- [ ] pyttsx3 o'rnatildi
- [ ] Microphone tekshirildi
- [ ] Offline testlar passed
- [ ] Diktovka ishlaydi
- [ ] Buyyalar taniladi

## 🚀 KEYINGI QADAMLAR

1. **Advanced NLP** - Buyularni qo'shimcha tekshirish
2. **Custom Models** - O'z voice modelini yaratish
3. **Cloud Sync** - Offline data ni cloud sync qilish
4. **Mobile Support** - Mobile cihozlarga qo'llash

---

**Happy Offline Coding! 🔌✨**

Masalalar bo'lsa, GitHub issues ga murojaat qiling.

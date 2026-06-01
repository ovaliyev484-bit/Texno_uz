import time
import threading
import pyttsx3
import sys
import os

# Add parent directory to path so we can import actions
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from actions.pc_notifications import read_pc_notifications
from actions.send_message import send_message

_tts_lock = threading.Lock()
def speak(text):
    print(f"🔊 Ovozli: {text}")
    with _tts_lock:
        try:
            import pythoncom
            pythoncom.CoInitialize()
        except: pass
        try:
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"TTS Error: {e}")

def get_reply(sender, message):
    """Javobni mahalliy to'g'ri tarzda yarating."""
    speak(f"Ustoz, javob yozamizmi? Nima deb yozay?")
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as source:
            print("🎙️ Javobingizni kutmoqdaman...")
            audio = r.listen(source, timeout=10, phrase_time_limit=15)
            text = r.recognize_google(audio, language="uz-UZ")
            print(f"✅ Tushundim: {text}")
            
            # Agar foydalanuvchi "yo'q" yoki "kerak emas" desa, bekor qilamiz
            if text.lower() in ["yo'q", "kerak emas", "yozma", "bekor qil"]:
                speak("Xo'p, javob yuborilmaydi.")
                return None
            return text
    except Exception as e:
        print(f"Speech recognition error: {e}")
    
    speak("Ovozingizni aniqlay olmadim. Javob bekor qilindi.")
    return None

def main():
    print("🚀 Telegram / PC Bildirishnomalar kuzatuvchisi (Alohida jarayon) ishga tushdi...")
    print("Kuzatilmoqda... Yangi xabar kelsa aytaman va javob yozaman.")
    
    last_processed = set()
    
    initialized = False
    while True:
        try:
            notifs = read_pc_notifications()
            if "Windows Bildirishnomalari:" in notifs:
                lines = notifs.split("\n")[1:] # Skip header
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue

                    if line not in last_processed:
                        if initialized and ("Unigram" in line or "Telegram" in line):
                            app = "Telegram"
                            # Extract sender and msg roughly: [UnigramPreview_xxx] SenderName: Message Text
                            parts = line.split("] ", 1)
                            sender = "Telegram"
                            msg = ""
                            if len(parts) > 1:
                                content = parts[1].strip()
                                if ":" in content:
                                    c_parts = content.split(":", 1)
                                    sender = c_parts[0].strip()
                                    msg = c_parts[1].strip()
                                else:
                                    c_parts = content.split(" ", 2)
                                    if len(c_parts) > 2:
                                        sender = f"{c_parts[0]} {c_parts[1]}"
                                        msg = c_parts[2].strip()
                                    elif len(c_parts) > 1:
                                        sender = c_parts[0].strip()
                                        msg = " ".join(c_parts[1:]).strip()
                                    else:
                                        msg = content

                            if not msg:
                                msg = "xabar kelgan"

                            announce = f"Ustoz, Telegramda {sender}dan xabar keldi: {msg}"
                            print(announce)
                            threading.Thread(target=speak, args=(announce,), daemon=True).start()

                            reply = get_reply(sender, msg)
                            if reply:
                                print(f"✉️ {sender}ga javob yuborilmoqda: {reply}")
                                try:
                                    result = send_message({"receiver": sender, "platform": "telegram", "message_text": reply})
                                    print(f"[SendMessage] {result}")
                                    threading.Thread(target=speak, args=(f"{sender}ga javob yubordim: {reply}",), daemon=True).start()
                                except Exception as e:
                                    print(f"[SendMessage] Xato: {e}")
                                    threading.Thread(target=speak, args=(f"Javob yuborishda xatolik yuz berdi.",), daemon=True).start()

                        last_processed.add(line)
                initialized = True
        except Exception as e:
            print(f"Loop Error: {e}")

        time.sleep(3)

if __name__ == "__main__":
    main()

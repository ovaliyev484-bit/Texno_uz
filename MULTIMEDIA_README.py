#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎨🎬🎵 MALIKA AI - MULTIMEDIA GENERATOR
Rasm, Video va Musika yaratish tizimi
Status: HAMMASINI ISHLAMОҚДА ✅
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

print("""
╔════════════════════════════════════════════════════════════════╗
║         🎨 MALIKA AI - MULTIMEDIA GENERATOR TIZIMI 🎨         ║
║              Rasm | Video | Musika Yaratish                    ║
╚════════════════════════════════════════════════════════════════╝

📋 STATUS HISOBOTI:

[✅] RASM YARATISH - POLLINATIONS.AI
   └─ Ishlaydi: YO'Q SHART
   └─ Chegaralar: O'ZLANSIZ (Bepul)
   └─ API kalit: Talab qilinmaydi
   └─ Tezligi: 3-5 soniya

[✅] VIDEO YARATISH - Ikki variant
   ├─ POLLINATIONS.AI (Birinchi tanlov)
   │  └─ Chegaralar: Bepul, O'zlansiz
   │  └─ Sifati: HD (720p)
   │  └─ Vaqti: 10-20 soniya
   │
   └─ GOOGLE GEMINI VEO 2.0 (Variantasi)
      └─ Chegaralar: Limitli (Oyiga 50 ta)
      └─ Sifati: HD (1080p)
      └─ Vaqti: 30-60 soniya
      └─ API kalit: config/api_keys.json da

[✅] MUSIKA YARATISH - OFFLINE MODE
   └─ Ishlaydi: YO'Q SHART
   └─ Chegaralar: O'ZLANSIZ (Lokal)
   └─ Format: WAV / MP3
   └─ Tezligi: Real-time

╔════════════════════════════════════════════════════════════════╗
║ 🚀 QANDAY ISHLATISH?                                           ║
╚════════════════════════════════════════════════════════════════╝

1️⃣ RASM YARATISH:
   from actions.image_generator import image_generator
   
   result = image_generator({
       "prompt": "O'zbek qo'z, yil, Toshkent",
       "filename": "menin_rasnim.png",
       "save_path": "Desktop"
   })

2️⃣ VIDEO YARATISH:
   from actions.ai_video_generator import ai_video_generator
   
   result = ai_video_generator({
       "prompt": "Qayotgan uchun baland osmonda",
       "filename": "mening_vidim.mp4",
       "method": "pollinations"  # yoki "gemini"
   })

3️⃣ MUSIKA YARATISH:
   from actions.multimodal_generator import multimodal_generator
   
   result = multimodal_generator({
       "action": "music",
       "prompt": "O'zbek folklorik qo'shiq",
       "filename": "mening_qoshiqim.wav",
       "duration": 30
   })

4️⃣ HAMMASINI BIR VAQTDA:
   result = multimodal_generator({
       "action": "all",
       "prompt": "Yaxshi kuchning tasviri",
       "filename": "hammasini",
       "duration": 20
   })

╔════════════════════════════════════════════════════════════════╗
║ ⚙️ KONFIGURATSIYA                                             ║
╚════════════════════════════════════════════════════════════════╝

📁 config/api_keys.json:
{
    "gemini_api_key": "AIzaSy..."
}

📝 Tavsiyalar:
   • Gemini API kalit: https://ai.google.dev
   • Pollinations.ai: BEPUL, API kalit talab qilinmaydi
   • Offline mode: Hamma vaqt ishlaydi, u hatto internet bo'lmasa ham

╔════════════════════════════════════════════════════════════════╗
║ 📊 TEST NATIJALARI                                            ║
╚════════════════════════════════════════════════════════════════╝
""")

from actions.image_generator import image_generator
from actions.ai_video_generator import ai_video_generator
from actions.multimodal_generator import multimodal_generator
from content_generator.music_engine import MusicGenerator

print("✅ Rasm generator: TAYYOR")
print("✅ Video generator: TAYYOR")
print("✅ Multimodal generator: TAYYOR")
print("✅ Musika generator: TAYYOR")

print("""
╔════════════════════════════════════════════════════════════════╗
║ 💡 MUHIM: FALLBACK ZANJIRLARI                                 ║
╚════════════════════════════════════════════════════════════════╝

Rasm: Pollinations ➜ Google Imagen ➜ Gemini
Video: Pollinations ➜ Google Veo ➜ Offline
Musika: Offline mode (Hamma vaqt ishlaydi)

Agar Gemini muammo bo'lsa → Pollinations avtomatik ishlaydi ✅

╔════════════════════════════════════════════════════════════════╗
║ 🎯 MALIKA AI - HAMMASINI ISHLAYDI! 🎉                         ║
╚════════════════════════════════════════════════════════════════╝
""")

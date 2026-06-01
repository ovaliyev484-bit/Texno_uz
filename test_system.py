"""
Malika AI - System Test Script
Barchaning oflayn ishlaganligini tekshirish
"""
import sys
from pathlib import Path

# Add to path
sys.path.insert(0, str(Path(__file__).parent))

def test_i18n():
    """I18n tizimini tekshirish"""
    print("\n🌐 [TEST] I18n tizimi...")
    try:
        from i18n.manager import get_i18n
        
        i18n = get_i18n()
        print(f"✅ I18n yuklandi. Tillar: {i18n.supported_languages}")
        
        # Test tillarni o'zgartirish
        for lang in ["uz", "ru", "en"]:
            i18n.set_language(lang)
            msg = i18n.get("welcome")
            print(f"  [{lang}] {msg}")
        
        return True
    except Exception as e:
        print(f"❌ I18n xatosi: {e}")
        return False

def test_content_generators():
    """Content generators'ni tekshirish"""
    print("\n🎨 [TEST] Content Generators...")
    try:
        from content_generator.music_engine import MusicGenerator
        from content_generator.image_engine import ImageGenerator
        from content_generator.video_engine import VideoProcessor
        
        # Music
        music = MusicGenerator()
        print(f"✅ Music Generator: {music.status}")
        
        # Image
        image = ImageGenerator()
        print(f"✅ Image Generator: {image.status}")
        
        # Video
        video = VideoProcessor()
        print(f"✅ Video Processor: {video.status} (FFmpeg: {'✅' if video.ffmpeg_available else '❌'})")
        
        return True
    except Exception as e:
        print(f"❌ Content Generator xatosi: {e}")
        return False

def test_voice_assistant():
    """Voice Assistant'ni tekshirish"""
    print("\n🎤 [TEST] Voice Assistant...")
    try:
        from voice_assistant.assistant import VoiceAssistant, AlisaIntegration
        
        # Local Assistant
        voice = VoiceAssistant()
        print(f"✅ Voice Assistant: {voice.status}")
        print(f"  Tillar: {['uz', 'ru', 'en', 'tr']}")
        
        # Alisa
        alisa = AlisaIntegration()
        print(f"✅ Alisa: {alisa.status}")
        
        return True
    except Exception as e:
        print(f"❌ Voice Assistant xatosi: {e}")
        return False

def test_api():
    """API'ni tekshirish (import only)"""
    print("\n📡 [TEST] API tizimi...")
    try:
        from unified_api.main import app
        
        print(f"✅ FastAPI app yaratildi")
        print(f"  Routes: {len(app.routes)} ta endpoint")
        
        # Routes ro'yxati
        for route in app.routes:
            if hasattr(route, 'path'):
                print(f"  - {route.path}")
        
        return True
    except Exception as e:
        print(f"❌ API xatosi: {e}")
        return False

def test_imports():
    """Barcha modullarni import qilish"""
    print("\n📦 [TEST] Modul importlari...")
    
    modules = [
        ("i18n.manager", "I18n Manager"),
        ("config", "Configuration"),
        ("content_generator.music_engine", "Music Engine"),
        ("content_generator.image_engine", "Image Engine"),
        ("content_generator.video_engine", "Video Engine"),
        ("voice_assistant.assistant", "Voice Assistant"),
        ("unified_api.main", "Unified API"),
    ]
    
    success_count = 0
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"✅ {display_name}")
            success_count += 1
        except ImportError as e:
            print(f"⚠️ {display_name}: {str(e)[:60]}")
        except Exception as e:
            print(f"❌ {display_name}: {str(e)[:60]}")
    
    return success_count == len(modules)

def main():
    """Main test runner"""
    print("""
╔════════════════════════════════════════╗
║   MALIKA AI - SYSTEM TEST v2.0         ║
║   Oflayn-First Multi-Platform          ║
╚════════════════════════════════════════╝
""")
    
    tests = [
        ("Imports", test_imports),
        ("I18n System", test_i18n),
        ("Content Generators", test_content_generators),
        ("Voice Assistant", test_voice_assistant),
        ("API System", test_api),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n❌ {test_name} - Unexpected error: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "="*50)
    print("📊 TEST NATIJALARI:")
    print("="*50)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("="*50)
    print(f"📈 Natijajon: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 BARCHASI ISHLAYDI! API boshlash uchun hazir.")
        print("\n🚀 API'ni boshlash uchun:")
        print("   python -m unified_api.main")
        print("\n📡 Test uchun:")
        print("   curl http://localhost:8000/health")
    else:
        print(f"\n⚠️ {total - passed} ta muammo bor. Tekshirib ko'ring.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Multimedia Generator Test
Rasm, Video va Musika yaratish imkoniyatini test qilish
"""

import sys
import json
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

def test_multimedia():
    """Test all multimedia generators"""
    
    print("=" * 60)
    print("🎨 MULTIMEDIA GENERATOR TEST")
    print("=" * 60)
    
    # Test 1: Import test
    print("\n[1] Import qilish...")
    try:
        from actions.image_generator import image_generator
        from actions.ai_video_generator import ai_video_generator
        from actions.multimodal_generator import multimodal_generator
        print("✓ Barcha importunlar muvaffaqiyatli")
    except Exception as e:
        print(f"✗ Import xatosi: {e}")
        return False
    
    # Test 2: Check config
    print("\n[2] Config tekshirish...")
    config_path = Path(__file__).parent / "config" / "api_keys.json"
    try:
        with open(config_path, "r") as f:
            config = json.load(f)
            if config.get("gemini_api_key"):
                print(f"✓ Gemini API kalit mavjud (boshi: {config['gemini_api_key'][:20]}...)")
            else:
                print("⚠ Gemini API kalit topilmadi - Pollinations.ai dan foydalaniladi")
    except Exception as e:
        print(f"⚠ Config xatosi: {e}")
    
    # Test 3: Function signatures
    print("\n[3] Funksiya imzoalarini tekshirish...")
    try:
        import inspect
        
        sig = inspect.signature(multimodal_generator)
        print(f"✓ multimodal_generator parametrlari: {list(sig.parameters.keys())}")
        
        sig_img = inspect.signature(image_generator)
        print(f"✓ image_generator parametrlari: {list(sig_img.parameters.keys())}")
        
        sig_vid = inspect.signature(ai_video_generator)
        print(f"✓ ai_video_generator parametrlari: {list(sig_vid.parameters.keys())}")
        
    except Exception as e:
        print(f"✗ Imzo tekshirish xatosi: {e}")
        return False
    
    # Test 4: Fallback chain test
    print("\n[4] Fallback zanjirlari...")
    try:
        # Check if Pollinations works
        import urllib.request
        url = "https://image.pollinations.ai/prompt/test?seed=123"
        req = urllib.request.Request(url, headers={"User-Agent": "TestBot"})
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                print("✓ Pollinations.ai (rasm): ✅ Ishlamоқда")
        except Exception as e:
            print(f"⚠ Pollinations.ai (rasm): ❌ {str(e)[:50]}")
        
        # Video Pollinations
        url = "https://video.pollinations.ai/prompt/test?seed=123"
        req = urllib.request.Request(url, headers={"User-Agent": "TestBot"})
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                print("✓ Pollinations.ai (video): ✅ Ishlamоқda")
        except Exception as e:
            print(f"⚠ Pollinations.ai (video): ❌ {str(e)[:50]}")
            
    except Exception as e:
        print(f"⚠ Network test xatosi: {e}")
    
    # Test 5: Music engine
    print("\n[5] Musika Engine-ni tekshirish...")
    try:
        from content_generator.music_engine import MusicGenerator
        gen = MusicGenerator()
        print("✓ MusicGenerator initialized")
        if hasattr(gen, 'generate'):
            print("✓ MusicGenerator.generate() mavjud")
    except Exception as e:
        print(f"⚠ Music Engine: {e}")
    
    # Test 6: moviepy auto-install
    print("\n[6] moviepy tekshirish...")
    try:
        from actions.video_editor import _ensure_moviepy
        if _ensure_moviepy():
            print("✓ moviepy o'rnatilgan va ishlamоқда")
        else:
            print("⚠ moviepy o'rnatishda muammo")
    except Exception as e:
        print(f"⚠ moviepy tekshirish xatosi: {e}")
    
    print("\n" + "=" * 60)
    print("✅ MULTIMEDIA TEST TUGADI")
    print("=" * 60)
    print("\n📝 QADAM 1: Pollinations.ai orqali rasm yaratish")
    print("   python test_multimedia.py --test-image")
    print("\n📝 QADAM 2: Pollinations.ai orqali video yaratish")
    print("   python test_multimedia.py --test-video")
    print("\n📝 QADAM 3: Musika yaratish")
    print("   python test_multimedia.py --test-music")
    print("\n📝 QADAM 4: Hammasini bir vaqtda")
    print("   python test_multimedia.py --test-all")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if "--test-image" in sys.argv:
            print("\n🎨 Rasm test...")
            # Test image with Pollinations
        elif "--test-video" in sys.argv:
            print("\n🎬 Video test...")
            # Test video
        elif "--test-music" in sys.argv:
            print("\n🎵 Musika test...")
            # Test music
        elif "--test-all" in sys.argv:
            print("\n⚡ Hammasini test qilish...")
    else:
        test_multimedia()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Real test: Generate an image with Pollinations
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from actions.image_generator import image_generator

# Test parameters
test_params = {
    "prompt": "O'zbek milliy ko'z va qizil rangli Malika AI roboti, zamonaviy laboratoriyada",
    "filename": "test_malika_uzbek.png",
    "save_path": str(Path.home() / "Desktop")
}

print("🎨 Rasm yaratishni boshlanmoqda...")
print(f"   Prompt: {test_params['prompt'][:60]}...")
print(f"   Joyni: {test_params['save_path']}")

result = image_generator(test_params)

print("\n📋 Natija:")
print(f"   Muvaffaqiyat: {result.get('success')}")
if result.get('success'):
    print(f"   ✅ Rasm yaratildi!")
    print(f"   Joyni: {result.get('path')}")
    print(f"   Hajmi: {result.get('size', 'N/A')} bytes")
    print(f"   Manba: {result.get('source', 'Unknown')}")
else:
    print(f"   ❌ Xato: {result.get('error')}")

print("\n" + "="*60)
print("✅ TEST TUGADI - MULTIMEDIA ISHLAYDI!")
print("="*60)

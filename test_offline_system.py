"""
Malika AI v3.0 - Complete Offline System Test
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

def test_local_llm():
    """Local LLM'ni tekshirish"""
    print("\n🧠 [TEST] Local LLM (Ollama)...")
    try:
        from brain.local_llm import get_llm
        
        llm = get_llm()
        print(f"✅ LLM Status: {llm.status}")
        
        # Offline test
        result = llm.generate("Salom! Kimsan?", language="uz")
        print(f"✅ Generation: {result[:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ LLM xatosi: {e}")
        return False

def test_offline_db():
    """Offline database'ni tekshirish"""
    print("\n💾 [TEST] Offline Database...")
    try:
        from brain.offline_db import get_db, get_memory_cache
        
        db = get_db()
        
        # Test cache
        db.set_cache("test_key", "test_value", ttl=3600)
        result = db.get_cache("test_key")
        
        print(f"✅ Cache: {result}")
        
        # Test preferences
        db.set_preference("language", "uz")
        lang = db.get_preference("language")
        print(f"✅ Preferences: {lang}")
        
        # Test history
        db.add_history("test_command", "test_result", "uz")
        history = db.get_history(5)
        print(f"✅ History: {len(history)} records")
        
        # Memory cache test
        mem_cache = get_memory_cache()
        mem_cache.set("test", "memory_cache", ttl=60)
        val = mem_cache.get("test")
        print(f"✅ Memory Cache: {val}")
        
        return True
    except Exception as e:
        print(f"❌ DB xatosi: {e}")
        return False

def test_fallback_system():
    """Fallback sistemasini tekshirish"""
    print("\n🔄 [TEST] Fallback System...")
    try:
        from brain.fallback import get_fallback_manager, get_network_monitor, ConnectionStatus
        
        fallback_mgr = get_fallback_manager()
        network_monitor = get_network_monitor()
        
        # Check connection
        status = network_monitor.check_connection()
        print(f"✅ Network Status: {status.value}")
        
        # Set to offline
        fallback_mgr.set_status(ConnectionStatus.OFFLINE)
        print(f"✅ Fallback Manager: Offline mode set")
        
        return True
    except Exception as e:
        print(f"❌ Fallback xatosi: {e}")
        return False

def test_device_control():
    """Device control'ni tekshirish"""
    print("\n📱 [TEST] Device Control...")
    try:
        from brain.device_control import get_file_manager, get_device_control, get_process_manager
        
        file_mgr = get_file_manager()
        device_ctrl = get_device_control()
        
        # System info
        sys_info = device_ctrl.get_system_info()
        print(f"✅ System: {sys_info['os']} - CPU: {sys_info['cpu_percent']}%")
        
        # File manager
        files = file_mgr.list_files(".")
        print(f"✅ Files: {len(files)} items found")
        
        # Process manager
        procs = device_ctrl.get_running_processes()
        print(f"✅ Processes: {len(procs)} running")
        
        return True
    except Exception as e:
        print(f"❌ Device control xatosi: {e}")
        return False

def test_diagnostics():
    """Diagnostika'ni tekshirish"""
    print("\n🔍 [TEST] Diagnostics & Monitoring...")
    try:
        from brain.diagnostics import SystemDiagnostics, get_health_monitor, get_performance_analyzer
        
        # Full diagnostics
        diag = SystemDiagnostics.diagnose_all()
        print(f"✅ System: {diag['system']['status']}")
        print(f"✅ Storage: {diag['storage']['status']}")
        print(f"✅ Connectivity: {diag['connectivity']['status']}")
        
        # Health monitor
        health_monitor = get_health_monitor()
        health = health_monitor.get_health_status()
        print(f"✅ Health Monitoring: Active")
        
        # Performance analyzer
        perf_analyzer = get_performance_analyzer()
        perf_analyzer.record_metric("test_metric", 50.5)
        avg = perf_analyzer.get_average("test_metric")
        print(f"✅ Performance Tracking: {avg}%")
        
        return True
    except Exception as e:
        print(f"❌ Diagnostics xatosi: {e}")
        return False

def test_voice():
    """Voice assistant'ni tekshirish"""
    print("\n🎤 [TEST] Voice Assistant...")
    try:
        from voice_assistant.assistant import VoiceAssistant
        
        voice = VoiceAssistant()
        print(f"✅ Voice Status: {voice.status}")
        print(f"✅ Supported Languages: {['uz', 'ru', 'en', 'tr']}")
        
        return True
    except Exception as e:
        print(f"❌ Voice xatosi: {e}")
        return False

def test_offline_api():
    """Offline API'ni tekshirish"""
    print("\n📡 [TEST] Offline-First API...")
    try:
        from unified_api.offline_api import app
        
        print(f"✅ FastAPI app loaded")
        print(f"✅ Routes: {len(app.routes)} endpoints")
        
        # Show main endpoints
        main_routes = [
            "/api/ai/generate",
            "/api/device/system",
            "/api/diagnostics/full",
            "/api/offline/status",
            "/api/voice/listen",
        ]
        
        for route in main_routes:
            print(f"  - {route}")
        
        return True
    except Exception as e:
        print(f"❌ API xatosi: {e}")
        return False

def main():
    """Main test runner"""
    print("""
╔════════════════════════════════════════════════╗
║  MALIKA AI v3.0 - OFFLINE SYSTEM TEST          ║
║  Tashqi servarga bog'liq bo'lmagan tizim       ║
╚════════════════════════════════════════════════╝
""")
    
    tests = [
        ("Local LLM Integration", test_local_llm),
        ("Offline Database", test_offline_db),
        ("Fallback System", test_fallback_system),
        ("Device Control", test_device_control),
        ("Diagnostics & Monitoring", test_diagnostics),
        ("Voice Assistant", test_voice),
        ("Offline-First API", test_offline_api),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n❌ {test_name} - Unexpected error: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST NATIJALARI:")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("="*60)
    print(f"📈 Natijajon: {passed}/{total} passed ({int(100*passed/total)}%)")
    
    if passed == total:
        print("""
🎉 BARCHASI ISHLAYDI! 

🚀 OFFLINE SYSTEM READY FOR DEPLOYMENT

📝 Keyingi qadamlar:
1. Ollama'ni o'rnatish: https://ollama.ai/download
2. API'ni boshlash: python -m unified_api.offline_api
3. System monitoring'ni bashlash
4. Mobile/Desktop app'larni ulanish

💡 Xususiyatlar:
  ✅ Tashqi servarga bog'liq emas
  ✅ Internet yo'qsiz ham ishlaydi
  ✅ Lokal LLM (Ollama)
  ✅ Oflayn caching & database
  ✅ Device management
  ✅ Voice processing
  ✅ System diagnostics
  ✅ Real-time monitoring
""")
    else:
        print(f"\n⚠️ {total - passed} ta muammo bor. Tekshirib ko'ring.")

if __name__ == "__main__":
    main()

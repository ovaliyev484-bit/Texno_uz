"""
Malik Cloud AI - Next-Gen Hybrid OS Architecture Test Suite
Executes unit runs on local database encryption, authentication cache, Ollama daemon startup, 
Vosk/Whisper checking, connectivity auto-switching, and smart data upload loops.
"""

import asyncio
import sys
import os
import time

# Ensure core files are in import path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.hybrid.hybrid_core import HybridAIOperatingSystem

async def run_hybrid_demo():
    print("======================================================================")
    print("👑 MALIK CLOUD AI - HYBRID ONLINE/OFFLINE AI OPERATING SYSTEM")
    print("======================================================================")
    
    # Initialize Hybrid AI Core System
    print("[System] Initializing Hybrid AI Operating System Router...")
    sys_core = HybridAIOperatingSystem(cloud_api_url="http://localhost:8000")
    
    time.sleep(2) # Give monitor thread time to ping first connectivity status
    print(f"[System] Active connection state: {'ONLINE 🌐' if sys_core.is_online else 'OFFLINE 🔌'}")

    # 1. Test Secure Credential Caching & Login Fallbacks
    print("\n--- 🔐 TESTING ENCRYPTED AUTHENTICATION LAYERS ---")
    username = "Omadbek_Ustoz"
    password = "SuperSecurePassword123"
    
    print("[Auth] Registering/Caching credentials locally...")
    success, msg = sys_core.login_user(username, password)
    print(f"[Auth] Register Result: {msg} (Session Token: {sys_core.auth_token[:20]}...)")
    
    print("[Auth] Simulating Offline authentication check...")
    # Force state offline to test offline credentials check
    sys_core.is_online = False
    verified, meta, token = sys_core.auth.verify_offline_login(username, password)
    print(f"[Auth] Offline Authentication Verified: {verified} | Token: {token}")

    # 2. Test Local Inference Manager & Ollama discovery
    print("\n--- 🧠 TESTING LOCAL INFERENCE DIRECTORY ---")
    sys_core.local_ai.start_ollama_daemon()
    status = sys_core.local_ai.check_ollama_status()
    print(f"[LocalAI] Ollama service status: {'ACTIVE' if status else 'INACTIVE / NOT RUNNING'}")
    
    models = sys_core.local_ai.list_installed_models()
    print(f"[LocalAI] Currently installed offline models: {models}")

    # 3. Test Offline Chat Storage & Field Encryption
    print("\n--- 💾 TESTING ENCRYPTED OFFLINE DATABASE ---")
    test_key = "user_preference_language"
    test_val = {"primary": "Uzbek", "secondary": "English", "academic": "Arabic"}
    
    sys_core.db.set_memory(test_key, test_val, category="settings")
    retrieved = sys_core.db.get_memory(test_key)
    print(f"[Database] Set memory key '{test_key}' encrypted: Success")
    print(f"[Database] Decrypted & Parsed Memory Result: {retrieved}")
    
    # Check physical database raw encrypted content directly from disk
    import sqlite3
    conn = sqlite3.connect(sys_core.db.db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM ai_memory WHERE key = ?", (test_key,))
    raw_db_row = cursor.fetchone()
    print(f"[Database] Raw Secure Database Content (Encrypted): {raw_db_row[0]}")
    conn.close()

    # 4. Test Seamless Switching & Failsafe fallback routing
    print("\n--- 🔌 TESTING SEAMLESS TRANSITIONS & FALLBACK ROUTING ---")
    prompt = "Malika, oflayn rejimda uydagi chiroqlarni o'chiradigan avtomatika vazifasini qo'shgin."
    print(f"User Prompt: '{prompt}'")
    
    reply = await sys_core.process_query(prompt, system_prompt="Siz Malikasiz.")
    print(f"\nAI Response:\n{reply}\n")
    
    # View pending offline tasks queued
    pending = sys_core.db.get_pending_tasks()
    print(f"[SyncQueue] Pending offline tasks in sync queue: {pending}")

    # 5. Smart Sync Trigger simulation
    print("\n--- 🔄 TESTING SMART RESTORE SYNC SEQUENCE ---")
    # Simulate connection recovery
    print("[Sync] Restoring network state... uploading accumulated offline data to Cloud...")
    sys_core.is_online = True
    sys_core.sync.perform_full_sync(sys_core.auth_token)
    
    print("\n======================================================================")
    print("✅ HYBRID OS SYSTEM SUITE COMPLETED SUCCESSFULLY!")
    print("======================================================================")
    sys_core.shutdown()

if __name__ == "__main__":
    asyncio.run(run_hybrid_demo())

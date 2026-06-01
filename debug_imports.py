import sys
import time

def test_import(name):
    print(f"Importing {name}...", end="", flush=True)
    t0 = time.time()
    try:
        __import__(name)
        print(f" OK ({time.time()-t0:.2f}s)")
    except Exception as e:
        print(f" FAIL: {e}")

modules = [
    "asyncio", "inspect", "json", "subprocess", "traceback", "queue", "warnings", "logging",
    "os", "re", "sys", "threading", "pathlib", "pyaudio", "google.genai",
    "ui", "memory.pro_memory", "memory.memory_manager", "emotions.emotion_engine",
    "security.safety_guard", "robotics.mqtt_controller", "vision.vision_system",
    "automation.automation_agent", "brain.local_brain", "core.voice_guard",
    "actions.flight_finder", "actions.open_app", "actions.weather_report",
    "actions.send_message", "actions.reminder", "actions.computer_settings",
    "actions.screen_processor", "actions.youtube_video", "actions.cmd_control",
    "actions.desktop", "actions.browser_control", "actions.file_controller",
    "actions.code_helper", "actions.dev_agent", "actions.web_search",
    "actions.mood_detector", "actions.computer_control", "actions.game_mode",
    "actions.translate_text", "actions.email_sender", "actions.calendar_manager",
    "actions.system_monitor", "actions.network_tools", "actions.dayu_tools",
    "actions.music_control", "actions.note_manager", "actions.clipboard_manager",
    "actions.window_manager", "actions.meeting_assistant", "actions.ocr_reader",
    "actions.security_guard", "actions.windows11_pro_tools", "actions.business_advisor",
    "actions.kali_vm_control", "actions.office_tools", "actions.airgo_cast",
    "actions.jokes", "actions.image_generator", "actions.app_installer",
    "actions.video_editor", "actions.system_fixer", "actions.phone_adb",
    "actions.diagnostics", "actions.system_cleaner", "actions.hotkey_manager",
    "actions.smm_manager", "actions.planner", "actions.screen_recorder",
    "actions.survey_manager", "actions.power_control", "actions.report_manager",
    "actions.video_downloader", "actions.smart_home", "actions.medical_assistant",
    "actions.teacher_assistant", "mobile_panel", "actions.telegram_bot",
    "actions.face_unlock", "actions.pc_notifications"
]

for m in modules:
    test_import(m)

print("All imports tested.")

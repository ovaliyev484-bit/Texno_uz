"""
Malika AI - Configuration
"""
import os
from pathlib import Path

# Paths
ROOT_DIR = Path(__file__).parent
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"
OUTPUT_DIR = ROOT_DIR / "output"
LOG_DIR = ROOT_DIR / "logs"

# Create directories
for dir_path in [DATA_DIR, MODELS_DIR, OUTPUT_DIR, LOG_DIR]:
    dir_path.mkdir(exist_ok=True)

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Voice Configuration
VOICE_LANGUAGE = os.getenv("VOICE_LANGUAGE", "uz")
VOICE_TIMEOUT = int(os.getenv("VOICE_TIMEOUT", 10))
TTS_RATE = int(os.getenv("TTS_RATE", 145))

# Content Generation
OFFLINE_MODE = os.getenv("OFFLINE_MODE", "True").lower() == "true"
MAX_IMAGE_SIZE = (1024, 1024)
DEFAULT_IMAGE_SIZE = (512, 512)
DEFAULT_MUSIC_DURATION = 30

# Alisa Configuration
YANDEX_ALISA_KEY = os.getenv("YANDEX_ALISA_KEY", None)
ALISA_ENABLED = YANDEX_ALISA_KEY is not None

print(f"""
🚀 Malika AI Configuration
{'='*50}
API: {API_HOST}:{API_PORT}
Offline Mode: {OFFLINE_MODE}
Voice Language: {VOICE_LANGUAGE}
Debug: {DEBUG}
Alisa Enabled: {ALISA_ENABLED}
{'='*50}
""")

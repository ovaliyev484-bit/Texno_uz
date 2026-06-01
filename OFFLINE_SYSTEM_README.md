# 🚀 Malika AI v3.0 - Offline-First System

## Tashqi servarga bog'liq bo'lmagan, mustaqil AI tizimi

---

## 📋 Xususiyatlar

### ✅ **Offline-First Architecture**

- **Tashqi serverga bog'liq EMAS** ❌ Internet keraksiz
- **Lokal LLM** (Ollama) - AI model'lar lokal xotirida
- **Smart Caching** - tezkor response time
- **Fallback Mechanisms** - internet bo'lsa ham, oflayn mode optimal
- **Real-time Monitoring** - system health tracking

### 🧠 **Artificial Intelligence**

- **Local Language Model** (Mistral, Llama 2)
- **Natural Language Understanding** (Intent detection, Entity extraction)
- **Smart Response Generation** (Cache + Offline fallbacks)
- **Multi-language Support** (O'zbek, Rus, Ingliz, Turk)

### 🎤 **Voice & Audio**

- **Text-to-Speech** (pyttsx3 + Ollama TTS)
- **Speech-to-Text** (Google API + Vosk offline)
- **Voice Command Processing** (Intent-based)
- **Alisa Integration** (Optional, internet required)

### 📱 **Device Management**

- **File Operations** (Create, Read, Write, Delete, Search)
- **System Control** (Process management, Commands)
- **Screenshot & Capture** (Screen recording)
- **Performance Monitoring** (CPU, Memory, Disk)

### 🔍 **Diagnostics & Monitoring**

- **System Health Check** (CPU, Memory, Storage, Network)
- **Component Status** (LLM, API, Voice, Database)
- **Real-time Alerts** (High CPU/Memory/Disk warnings)
- **Health History** (24-hour tracking)
- **Performance Analytics** (Metrics & Statistics)

### 💾 **Data Management**

- **SQLite Database** (Persistent storage)
- **In-Memory Cache** (Fast access)
- **Command History** (Audit trail)
- **Preference Management** (User settings)
- **File Indexing** (Quick search)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│      MALIKA AI v3.0 - OFFLINE-FIRST SYSTEM      │
├─────────────────────────────────────────────────┤
│                                                 │
│  🧠 AI BRAIN                                   │
│  ├─ Local LLM (Ollama)                        │
│  ├─ NLU Engine                                │
│  └─ Cache System (RAM + Disk)                 │
│                                                 │
│  🎤 VOICE SYSTEM                              │
│  ├─ TTS (Text-to-Speech)                      │
│  ├─ STT (Speech-to-Text)                      │
│  └─ Voice Commands                            │
│                                                 │
│  📱 DEVICE CONTROL                            │
│  ├─ File Management                           │
│  ├─ Process Management                        │
│  ├─ System Commands                           │
│  └─ Monitoring                                │
│                                                 │
│  🔍 DIAGNOSTICS                               │
│  ├─ Health Check                              │
│  ├─ Performance Metrics                       │
│  ├─ Real-time Alerts                          │
│  └─ History Tracking                          │
│                                                 │
│  💾 DATA STORAGE                              │
│  ├─ SQLite Database                           │
│  ├─ Memory Cache                              │
│  ├─ File Index                                │
│  └─ Preference Manager                        │
│                                                 │
│  📡 UNIFIED API                               │
│  ├─ FastAPI (26+ endpoints)                   │
│  ├─ Offline-First Design                      │
│  ├─ Multi-language Support                    │
│  └─ Real-time Updates                         │
│                                                 │
│  🌐 I18N SYSTEM                               │
│  ├─ Uzbek (O'zbek)                           │
│  ├─ Russian (Русский)                        │
│  ├─ English (English)                        │
│  └─ Turkish (Türkçe)                         │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### 1. **Prerequisites**

```bash
# Python 3.11+
python --version

# Virtual environment
python -m venv .venv_311
.venv_311\\Scripts\\activate  # Windows
```

### 2. **Install Dependencies**

```bash
pip install -r requirements.txt
pip install fastapi pyttsx3 python-multipart
```

### 3. **Download Ollama** (Optional, for enhanced LLM)

```
https://ollama.ai/download
ollama pull mistral
ollama serve
```

### 4. **Start the API**

```bash
# Option 1: Offline API (Recommended)
python -m unified_api.offline_api

# Option 2: Standard API
python -m unified_api.main
```

### 5. **Access the System**

```
API Docs: http://localhost:8000/docs
Health Check: http://localhost:8000/health
```

---

## 📡 API Endpoints

### **AI & LLM**

- `POST /api/ai/generate` - AI text generation
- `POST /api/ai/nlu` - Natural Language Understanding

### **Device Control**

- `GET /api/device/system` - System information
- `GET /api/device/files` - List files
- `GET /api/device/files/{path}` - Read file
- `POST /api/device/files/{path}` - Write file
- `DELETE /api/device/files/{path}` - Delete file
- `POST /api/device/command` - Run command
- `GET /api/device/processes` - Running processes
- `GET /api/device/screenshot` - Take screenshot

### **Voice**

- `POST /api/voice/listen` - Listen to voice input
- `POST /api/voice/speak` - Speak text output

### **Diagnostics**

- `GET /api/diagnostics/full` - Full system diagnostics
- `GET /api/diagnostics/health` - Health status
- `GET /api/diagnostics/report` - Health report

### **Offline & Status**

- `GET /api/offline/status` - Offline mode status
- `GET /api/health` - API health
- `GET /` - Root info

### **Languages**

- `GET /api/languages` - Supported languages
- `PUT /api/language/{lang_code}` - Change language

### **Cache & Database**

- `GET /api/cache/status` - Cache status
- `GET /api/database/history` - Command history

---

## 🧪 Testing

### **Run Complete System Test**

```bash
python test_offline_system.py
```

### **Expected Output**

```
✅ PASS - Local LLM Integration
✅ PASS - Offline Database
✅ PASS - Fallback System
✅ PASS - Device Control
✅ PASS - Diagnostics & Monitoring
✅ PASS - Voice Assistant
✅ PASS - Offline-First API
```

---

## 📂 Project Structure

```
malika_ai/
├── brain/
│   ├── local_llm.py          # Local LLM + NLU
│   ├── offline_db.py         # Database + Caching
│   ├── fallback.py           # Fallback mechanisms
│   ├── device_control.py     # Device management
│   └── diagnostics.py        # Monitoring & health
├── voice_assistant/
│   └── assistant.py          # Voice TTS/STT + Alisa
├── content_generator/
│   ├── music_engine.py       # Music generation
│   ├── image_engine.py       # Image generation
│   └── video_engine.py       # Video processing
├── i18n/
│   ├── manager.py            # Language manager
│   └── translations.json     # Translation strings
├── unified_api/
│   ├── offline_api.py        # Offline-first API (v3.0)
│   └── main.py               # Standard API (v2.0)
├── data/
│   ├── malika.db             # SQLite database
│   └── llm_cache.json        # LLM cache
├── config.py                 # Configuration
├── test_offline_system.py   # Complete test suite
├── test_system.py           # Basic test
└── requirements.txt         # Dependencies
```

---

## ⚙️ Configuration

### **Environment Variables**

```bash
# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# Voice
VOICE_LANGUAGE=uz
VOICE_TIMEOUT=10

# AI
OFFLINE_MODE=True

# Optional: Alisa Integration
YANDEX_ALISA_KEY=your_key_here
```

### **Config File** (`config.py`)

- `OFFLINE_MODE` - Enable offline-only mode
- `API_HOST/PORT` - API settings
- `VOICE_LANGUAGE` - Default language
- `MAX_IMAGE_SIZE` - Image generation limits

---

## 🔄 Fallback Strategy

### **Priority Order**

1. **Primary**: Online services (if available)
2. **Fallback 1**: Local LLM (Ollama)
3. **Fallback 2**: Cache (if available)
4. **Fallback 3**: Default offline responses

### **Example: Music Generation**

```
Online API → Ollama Model → Offline Generator → Default
```

---

## 📊 Monitoring & Diagnostics

### **Real-time Health Check**

```bash
curl http://localhost:8000/diagnostics/full
```

### **Metrics Tracked**

- CPU Usage (%)
- Memory Usage (%)
- Disk Usage (%)
- Network Status
- Component Status
- LLM Availability
- Cache Performance

### **Alerts**

- ⚠️ High CPU (>90%)
- ⚠️ High Memory (>90%)
- ⚠️ Low Disk (<10%)
- ⚠️ Service Offline

---

## 🔐 Security & Privacy

### **Offline-First = Privacy-First**

- ✅ No cloud uploads
- ✅ Local data storage only
- ✅ No telemetry
- ✅ No tracking
- ✅ Encrypted cache (optional)

### **File Operations**

- Sandboxed file access (configurable root)
- Command filtering (unsafe commands blocked)
- Process isolation

---

## 🐛 Troubleshooting

### **Problem: LLM showing "offline"**

```bash
# Install Ollama
https://ollama.ai/download

# Start Ollama service
ollama serve

# Download a model
ollama pull mistral
```

### **Problem: FFmpeg not found**

```bash
# Windows
choco install ffmpeg

# Or download: https://ffmpeg.org/download.html
```

### **Problem: TTS not working**

```bash
# Ensure pyttsx3 is installed
pip install pyttsx3 --upgrade

# Or use SAPI5 (Windows built-in)
```

### **Problem: Database locked**

```bash
# Close all connections and retry
# Clear old cache
python -c "from brain.offline_db import get_db; get_db().clear_expired_cache()"
```

---

## 📈 Performance Optimization

### **Tips**

1. **Enable Caching** - Reduces repeated queries
2. **Use Offline Mode** - No network latency
3. **Limit Cache Size** - Prevent memory overflow
4. **Monitor Health** - Track performance metrics
5. **Update Models** - Regularly refresh local models

### **Benchmarks** (Average response times)

- LLM Generation: 500-2000ms
- Cache Lookup: <10ms
- File Operations: <50ms
- Voice Processing: 1-3s
- System Info: <100ms

---

## 🎯 Roadmap

- [x] Offline LLM integration
- [x] Voice processing
- [x] Device control
- [x] System diagnostics
- [x] Multi-language support
- [ ] Mobile app (Android/iOS)
- [ ] Desktop app (Electron)
- [ ] Web dashboard
- [ ] Encryption layer
- [ ] Distributed mode

---

## 📝 License

MIT License - See LICENSE file

---

## 👨‍💻 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Submit a pull request
4. Follow code style guidelines

---

## 📞 Support

For issues and questions:

- Create GitHub issue
- Check documentation
- Run diagnostics: `python test_offline_system.py`

---

**Made with ❤️ for offline-first computing**

Last Updated: May 28, 2026

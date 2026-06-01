"""
mobile_panel.py — Malika Mobil Asinxron Boshqaruv Paneli
Optimallashtirilgan FastAPI + Uvicorn + Asinxron Socket.IO arxitekturasi.
Redis + In-Memory kesh va Heavy task queue tizimiga ega.
"""

import asyncio
import io
import json
import os
import socket
import sys
import threading
import time
import pickle
from pathlib import Path
from typing import Dict, Any, List

# Core Backend Technologies
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import socketio

# Optional QR Code Support
try:
    import qrcode
    _QRCODE = True
except ImportError:
    _QRCODE = False

PORT = 5050
_panel_instance = None

def _get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


# ─── HIGH-SPEED REDIS & MEMORY CACHE ADAPTER ──────────────────────────────────
class AsyncCacheSystem:
    """High-speed caching system with Redis backend and transparent in-memory fallback."""
    def __init__(self, host="127.0.0.1", port=6379, db=0, default_ttl=300):
        self.redis_client = None
        self.local_cache = {}
        self.default_ttl = default_ttl
        
        try:
            import redis
            self.redis_client = redis.Redis(host=host, port=port, db=db, socket_timeout=1.0)
            self.redis_client.ping()
            print("[Cache System] ⚡ Redis connected successfully! Enterprise caching active.")
        except ModuleNotFoundError:
            self.redis_client = None
            print("[Cache System] ⚠️ Redis kutubxonasi topilmadi. `pip install redis` qilib o'rnating. High-Speed In-Memory Cache aktiv.")
        except Exception as e:
            self.redis_client = None
            print(f"[Cache System] ⚠️ Redis connection failed: {e}. High-Speed In-Memory Cache activated.")

    def get(self, key: str) -> Any:
        if self.redis_client:
            try:
                val = self.redis_client.get(key)
                if val:
                    return pickle.loads(val)
            except Exception:
                pass
        
        # Local cache lookup
        if key in self.local_cache:
            val, expiry = self.local_cache[key]
            if time.time() < expiry:
                return val
            else:
                del self.local_cache[key]
        return None

    def set(self, key: str, value: Any, ttl: int = None):
        expiry_seconds = ttl or self.default_ttl
        if self.redis_client:
            try:
                self.redis_client.setex(key, expiry_seconds, pickle.dumps(value))
                return
            except Exception:
                pass
        self.local_cache[key] = (value, time.time() + expiry_seconds)


# Initialize global cache
cache = AsyncCacheSystem()


# ─── PREMIUM ULTRA-MODERN FRONTEND (GLASSMORPHIC WEBVIEW & SPA) ───────────────
_HTML = """<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">
    <meta name="theme-color" content="#020617">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <title>Malika AI — Premium Dashboard</title>
    
    <!-- Google Fonts & Icons -->
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    
    <style>
        :root {
            --primary: #38bdf8;
            --primary-rgb: 56, 189, 248;
            --primary-glow: rgba(56, 189, 248, 0.25);
            --accent: #a855f7;
            --accent-rgb: 168, 85, 247;
            --accent-glow: rgba(168, 85, 247, 0.25);
            --gold: #fbbf24;
            --bg: #020617;
            --card-bg: rgba(15, 23, 42, 0.65);
            --border: rgba(255, 255, 255, 0.08);
            --text: #f8fafc;
            --text-dim: #94a3b8;
            --success: #10b981;
            --danger: #f43f5e;
            --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            -webkit-tap-highlight-color: transparent;
            font-family: 'Outfit', sans-serif;
        }

        body {
            background-color: var(--bg);
            color: var(--text);
            min-height: 100vh;
            overflow-x: hidden;
            display: flex;
            flex-direction: column;
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(56, 189, 248, 0.08) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(168, 85, 247, 0.08) 0%, transparent 40%),
                url("data:image/svg+xml,%3Csvg width='80' height='80' viewBox='0 0 80 80' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M40 0L20 40h40L40 0z' fill='%2338bdf8' fill-opacity='0.015' fill-rule='evenodd'/%3E%3C/svg%3E");
        }

        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }
        ::-webkit-scrollbar-track {
            background: rgba(255, 255, 255, 0.02);
        }
        ::-webkit-scrollbar-thumb {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 99px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: var(--primary);
        }

        /* Glassmorphism Header */
        header {
            position: sticky;
            top: 0;
            z-index: 100;
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border-bottom: 1px solid var(--border);
            background: rgba(2, 6, 23, 0.7);
            padding: 16px 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .logo {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .logo-icon {
            width: 42px;
            height: 42px;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 0 20px rgba(var(--primary-rgb), 0.35);
            font-weight: 800;
            font-size: 20px;
            color: #ffffff;
            letter-spacing: -1px;
            animation: float 4s ease-in-out infinite alternate;
        }

        .logo h1 {
            font-size: 22px;
            font-weight: 800;
            background: linear-gradient(to right, #ffffff, #e2e8f0);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .status-badge {
            padding: 8px 16px;
            border-radius: 99px;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--border);
            font-size: 13px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 8px;
            cursor: pointer;
            transition: var(--transition);
        }

        .status-badge:hover {
            background: rgba(255, 255, 255, 0.07);
            border-color: rgba(var(--primary-rgb), 0.3);
        }

        .status-dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: var(--text-dim);
            transition: var(--transition);
        }

        .status-dot.online {
            background: var(--success);
            box-shadow: 0 0 12px var(--success);
            animation: pulse 2s infinite;
        }

        .status-dot.offline {
            background: var(--danger);
            box-shadow: 0 0 10px var(--danger);
        }

        /* Container & Layout */
        main {
            flex: 1;
            padding: 24px;
            max-width: 650px;
            width: 100%;
            margin: 0 auto 100px;
            display: flex;
            flex-direction: column;
            gap: 24px;
        }

        /* Premium Visualizer */
        .ai-visualizer {
            height: 180px;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
            background: radial-gradient(circle, rgba(var(--primary-rgb), 0.05) 0%, transparent 70%);
        }

        .orbit {
            width: 130px;
            height: 130px;
            border: 2px solid rgba(var(--primary-rgb), 0.15);
            border-radius: 50%;
            position: absolute;
            animation: rotate 6s linear infinite;
        }

        .orbit::before {
            content: '';
            position: absolute;
            top: -6px;
            left: 50%;
            width: 12px;
            height: 12px;
            background: var(--primary);
            border-radius: 50%;
            box-shadow: 0 0 18px var(--primary);
        }

        .core {
            width: 66px;
            height: 66px;
            background: radial-gradient(circle, var(--primary), var(--accent));
            border-radius: 50%;
            box-shadow: 0 0 45px var(--primary-glow);
            z-index: 2;
            transition: var(--transition);
        }

        .ai-visualizer.listening .core {
            transform: scale(1.15);
            animation: pulse-core 1.2s infinite alternate;
        }

        /* Chat Window & Streaming response */
        .chat-preview {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 28px;
            padding: 20px;
            min-height: 280px;
            max-height: 400px;
            overflow-y: auto;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            display: flex;
            flex-direction: column;
            gap: 16px;
            box-shadow: 0 12px 40px rgba(0, 0, 0, 0.25);
        }

        .msg {
            font-size: 15px;
            line-height: 1.6;
            max-width: 85%;
            padding: 12px 18px;
            border-radius: 20px;
            animation: slideIn 0.3s ease-out forwards;
            position: relative;
        }

        .msg.ai {
            background: rgba(var(--primary-rgb), 0.08);
            border: 1px solid rgba(var(--primary-rgb), 0.15);
            color: var(--text);
            border-bottom-left-radius: 4px;
            align-self: flex-start;
        }

        .msg.user {
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.06);
            color: var(--text-dim);
            border-bottom-right-radius: 4px;
            align-self: flex-end;
        }

        /* Skeleton Loading styles */
        .skeleton-msg {
            align-self: flex-start;
            width: 70%;
            min-height: 60px;
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border);
            border-radius: 20px;
            border-bottom-left-radius: 4px;
            padding: 12px 18px;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .skeleton-line {
            height: 12px;
            background: linear-gradient(90deg, rgba(255,255,255,0.03) 25%, rgba(255,255,255,0.08) 50%, rgba(255,255,255,0.03) 75%);
            background-size: 200% 100%;
            animation: skeleton-wave 1.5s infinite;
            border-radius: 4px;
        }

        .skeleton-line.short { width: 50%; }
        .skeleton-line.medium { width: 85%; }
        .skeleton-line.long { width: 100%; }

        @keyframes skeleton-wave {
            0% { background-position: 200% 0; }
            100% { background-position: -200% 0; }
        }

        /* Streaming Typing Indicator */
        .typing-cursor::after {
            content: '▋';
            animation: blink 0.8s infinite;
            color: var(--primary);
            margin-left: 3px;
        }

        /* Premium Action Grid */
        .cards-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
        }

        .card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 20px;
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            transition: var(--transition);
            cursor: pointer;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .card:hover {
            transform: translateY(-4px);
            border-color: rgba(var(--primary-rgb), 0.35);
            box-shadow: 0 8px 30px rgba(var(--primary-rgb), 0.08);
            background: rgba(15, 23, 42, 0.85);
        }

        .card:active {
            transform: scale(0.97);
        }

        .card-icon {
            width: 46px;
            height: 46px;
            background: rgba(var(--primary-rgb), 0.1);
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            transition: var(--transition);
        }

        .card:hover .card-icon {
            background: linear-gradient(135deg, var(--primary), var(--accent));
            transform: rotate(6deg);
        }

        .card h3 {
            font-size: 16px;
            font-weight: 700;
            color: #ffffff;
        }

        .card p {
            font-size: 12px;
            color: var(--text-dim);
            line-height: 1.4;
        }

        /* Input Controls */
        .bottom-nav {
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            padding: 20px 24px 34px;
            background: linear-gradient(to top, var(--bg) 65%, transparent);
            display: flex;
            justify-content: center;
            z-index: 100;
        }

        .nav-wrapper {
            width: 100%;
            max-width: 650px;
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .input-container {
            flex: 1;
            background: rgba(15, 23, 42, 0.8);
            border: 1px solid var(--border);
            border-radius: 22px;
            display: flex;
            align-items: center;
            padding: 0 20px;
            height: 58px;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            transition: var(--transition);
        }

        .input-container:focus-within {
            border-color: var(--primary);
            box-shadow: 0 0 20px rgba(var(--primary-rgb), 0.2);
        }

        .input-container input {
            background: transparent;
            border: none;
            color: #ffffff;
            font-size: 15px;
            width: 100%;
            outline: none;
            font-weight: 500;
        }

        .input-container input::placeholder {
            color: var(--text-dim);
        }

        .voice-btn {
            width: 58px;
            height: 58px;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            border-radius: 22px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 8px 24px rgba(var(--primary-rgb), 0.35);
            border: none;
            cursor: pointer;
            color: white;
            font-size: 24px;
            transition: var(--transition);
        }

        .voice-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 30px rgba(var(--primary-rgb), 0.5);
        }

        .voice-btn:active {
            transform: scale(0.95);
        }

        /* Professional Modal Settings */
        .modal {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(2, 6, 23, 0.85);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            z-index: 200;
            display: none;
            align-items: center;
            justify-content: center;
            padding: 24px;
            animation: fadeIn 0.25s ease-out;
        }

        .modal-content {
            background: #0f172a;
            width: 100%;
            max-width: 400px;
            border-radius: 28px;
            padding: 28px;
            border: 1px solid var(--border);
            box-shadow: 0 20px 50px rgba(0,0,0,0.5);
            transform: scale(0.9);
            animation: scaleUp 0.3s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
        }

        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 24px;
        }

        .modal-header h2 {
            font-size: 20px;
            font-weight: 800;
            color: #ffffff;
        }

        .close-btn {
            background: none;
            border: none;
            color: var(--text-dim);
            font-size: 24px;
            cursor: pointer;
            transition: var(--transition);
        }

        .close-btn:hover {
            color: #ffffff;
            transform: rotate(90deg);
        }

        .form-group {
            margin-bottom: 20px;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .form-group label {
            font-size: 13px;
            color: var(--text-dim);
            font-weight: 600;
            letter-spacing: 0.5px;
        }

        .form-group input {
            width: 100%;
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 14px 18px;
            color: white;
            outline: none;
            font-size: 15px;
            transition: var(--transition);
        }

        .form-group input:focus {
            border-color: var(--primary);
            background: rgba(255, 255, 255, 0.07);
        }

        .save-btn {
            width: 100%;
            padding: 16px;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            border: none;
            border-radius: 16px;
            color: white;
            font-weight: 700;
            font-size: 16px;
            cursor: pointer;
            box-shadow: 0 8px 24px rgba(var(--primary-rgb), 0.25);
            transition: var(--transition);
        }

        .save-btn:hover {
            box-shadow: 0 12px 30px rgba(var(--primary-rgb), 0.4);
            transform: translateY(-1px);
        }

        /* Toast Notifications */
        #toast-container {
            position: fixed;
            top: 24px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 999;
            display: flex;
            flex-direction: column;
            gap: 10px;
            width: 90%;
            max-width: 380px;
            pointer-events: none;
        }

        .toast {
            background: rgba(15, 23, 42, 0.95);
            border-left: 4px solid var(--primary);
            border-radius: 12px;
            padding: 14px 20px;
            color: #ffffff;
            font-size: 14px;
            font-weight: 600;
            box-shadow: 0 10px 30px rgba(0,0,0,0.35);
            display: flex;
            align-items: center;
            gap: 12px;
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            animation: slideDown 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
        }

        .toast.success { border-left-color: var(--success); }
        .toast.error { border-left-color: var(--danger); }

        /* Animations */
        @keyframes rotate { 100% { transform: rotate(360deg); } }
        @keyframes float { 0% { transform: translateY(0px); } 100% { transform: translateY(-6px); } }
        @keyframes pulse { 0%, 100% { opacity: 0.6; } 50% { opacity: 1; } }
        @keyframes pulse-core { 0% { box-shadow: 0 0 35px var(--primary-glow); } 100% { box-shadow: 0 0 70px var(--primary); } }
        @keyframes slideIn { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes slideDown { from { opacity: 0; transform: translate(-50%, -20px); } to { opacity: 1; transform: translate(0, 0); } }
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        @keyframes scaleUp { from { transform: scale(0.9); opacity: 0; } to { transform: scale(1); opacity: 1; } }
        @keyframes blink { 0%, 100% { opacity: 0; } 50% { opacity: 1; } }
    </style>
</head>
<body>
    <div id="toast-container"></div>

    <header>
        <div class="logo">
            <img src="/static/Avatar.png" class="logo-icon" alt="Malika"/>
            <h1>Malika AI</h1>
        </div>
        <div class="status-badge" onclick="openSettings()">
            <div class="status-dot" id="status-dot"></div>
            <span id="status-text">Ulanmoqda...</span>
        </div>
    </header>

    <main>
        <div class="ai-visualizer" id="visualizer">
            <div class="orbit"></div>
            <div class="core"></div>
        </div>

        <!-- Chat Frame -->
        <div class="chat-preview" id="chat-container">
            <!-- Messages are loaded here -->
        </div>

        <div class="cards-grid">
            <div class="card" onclick="quickAction('Ob-havo')">
                <div class="card-icon">🌤️</div>
                <h3>Ob-havo</h3>
                <p>Hozirgi holat va ma'lumot</p>
            </div>
            <div class="card" onclick="quickAction('Vaqt')">
                <div class="card-icon">🕒</div>
                <h3>Toshkent Vaqti</h3>
                <p>Joriy vaqtni bilish</p>
            </div>
            <div class="card" onclick="quickAction('Musiqa')">
                <div class="card-icon">🎵</div>
                <h3>Musiqa</h3>
                <p>Pleyerni boshqarish</p>
            </div>
            <div class="card" onclick="openAdmin()">
                <div class="card-icon">🚀</div>
                <h3>Tezkor Admin</h3>
                <p>Buyruqlarni tez bajarish</p>
            </div>
            <div class="card" onclick="quickAction('Tizim Status')">
                <div class="card-icon">⚡</div>
                <h3>Tizim Holati</h3>
                <p>Kompyuter tezkor statusi</p>
            </div>
            <div class="card" onclick="openSettings()">
                <div class="card-icon">⚙️</div>
                <h3>Sozlamalar</h3>
                <p>Tizim parametrlari</p>
            </div>
        </div>
    </main>

    <div class="bottom-nav">
        <div class="nav-wrapper">
            <div class="input-container">
                <input type="text" id="user-input" placeholder="Malika bilan gaplashing..." onkeypress="if(event.key==='Enter') sendMessage()">
            </div>
            <button class="voice-btn" id="voice-btn" onclick="toggleVoice()">
                🎤
            </button>
        </div>
    </div>

    <!-- Sozlamalar Modal -->
    <div class="modal" id="settings-modal">
        <div class="modal-content">
            <div class="modal-header">
                <h2>Sozlamalar</h2>
                <button class="close-btn" onclick="closeSettings()">✕</button>
            </div>
            <div class="form-group">
                <label>PC IP Manzili</label>
                <input type="text" id="pc-ip" placeholder="192.168.1.64">
            </div>
            <div class="form-group">
                <label>Gemini API Key (Standalone)</label>
                <input type="password" id="gemini-key" placeholder="AIzaSy...">
            </div>
            <div style="margin-top: 15px; margin-bottom: 20px; text-align: center;">
                <a href="https://t.me/teacher_texno" target="_blank" style="color: var(--primary); text-decoration: none; font-weight: 700; font-size: 14px; display: inline-flex; align-items: center; gap: 8px;">
                    💎 <span>Litsenziya / API kaliti sotib olish</span>
                </a>
            </div>
            <button class="save-btn" onclick="saveSettings()">Saqlash</button>
        </div>
    </div>

    <!-- Tezkor Admin Modal -->
    <div class="modal" id="admin-modal">
        <div class="modal-content">
            <div class="modal-header">
                <h2>🚀 Tezkor Admin</h2>
                <button class="close-btn" onclick="closeAdmin()">✕</button>
            </div>
            <p style="font-size: 13px; color: var(--text-dim); margin-bottom: 15px;">Bu yerdagi buyruqlar AI o'ylamasdan darhol bajariladi.</p>
            <div class="cards-grid" style="grid-template-columns: 1fr;">
                <div class="card" style="padding: 12px; flex-direction: row; align-items: center;" onclick="quickAction('Kompyuterni qulfla'); closeAdmin();">
                    <div class="card-icon" style="width: 36px; height: 36px; font-size: 16px;">🔒</div>
                    <div><h3 style="font-size: 14px;">PC Qulflash</h3></div>
                </div>
                <div class="card" style="padding: 12px; flex-direction: row; align-items: center;" onclick="quickAction('Google Drive ni tekshir'); closeAdmin();">
                    <div class="card-icon" style="width: 36px; height: 36px; font-size: 16px;">📁</div>
                    <div><h3 style="font-size: 14px;">Google Drive</h3></div>
                </div>
                <div class="card" style="padding: 12px; flex-direction: row; align-items: center;" onclick="quickAction('Tizimni tozalash'); closeAdmin();">
                    <div class="card-icon" style="width: 36px; height: 36px; font-size: 16px;">🧹</div>
                    <div><h3 style="font-size: 14px;">Xotirani tozalash</h3></div>
                </div>
                <div class="card" style="padding: 12px; flex-direction: row; align-items: center;" onclick="quickAction('Ekran skrinshot'); closeAdmin();">
                    <div class="card-icon" style="width: 36px; height: 36px; font-size: 16px;">📸</div>
                    <div><h3 style="font-size: 14px;">Skrinshot</h3></div>
                </div>
            </div>
        </div>
    </div>

    <!-- Highly Optimized Socket.IO Client -->
    <script src="https://cdn.socket.io/4.7.5/socket.io.min.js"></script>
    <script>
        let socket = null;
        let isListening = false;
        let activeAiMessage = null; // Stream target
        let recognition = 'webkitSpeechRecognition' in window ? new webkitSpeechRecognition() : null;

        // Offline cache setup (0-sec startup response)
        const cacheLimit = 25;
        let cachedChat = [];
        try {
            cachedChat = JSON.parse(localStorage.getItem('malika_chat_history')) || [];
        } catch(e) { cachedChat = []; }

        // Render cache immediately on launch
        window.addEventListener('DOMContentLoaded', () => {
            const container = document.getElementById('chat-container');
            if (cachedChat.length > 0) {
                cachedChat.forEach(msg => {
                    const el = document.createElement('div');
                    el.className = `msg ${msg.type}`;
                    el.innerText = msg.text;
                    container.appendChild(el);
                });
            } else {
                addMessage("Salom! Men Malika. Bugun sizga qanday yordam bera olaman?", 'ai', false);
            }
            container.scrollTop = container.scrollHeight;
        });

        // Speech Recognition Setup
        if (recognition) {
            recognition.lang = 'uz-UZ';
            recognition.continuous = false;
            recognition.interimResults = false;

            recognition.onstart = () => {
                isListening = true;
                document.getElementById('visualizer').classList.add('listening');
                document.getElementById('voice-btn').innerHTML = '⭕';
                showToast("Ovoz tinglanmoqda...");
            };

            recognition.onend = () => {
                isListening = false;
                document.getElementById('visualizer').classList.remove('listening');
                document.getElementById('voice-btn').innerHTML = '🎤';
            };

            recognition.onresult = (event) => {
                const text = event.results[0][0].transcript;
                document.getElementById('user-input').value = text;
                sendMessage();
            };
        }

        function toggleVoice() {
            if (!recognition) {
                showToast("Tizimda ovoz qo'llab-quvvatlanmaydi.", "error");
                return;
            }
            if (isListening) recognition.stop();
            else recognition.start();
        }

        function openSettings() { document.getElementById('settings-modal').style.display = 'flex'; }
        function closeSettings() { document.getElementById('settings-modal').style.display = 'none'; }
        function openAdmin() { document.getElementById('admin-modal').style.display = 'flex'; }
        function closeAdmin() { document.getElementById('admin-modal').style.display = 'none'; }

        function showToast(text, type = 'info') {
            const container = document.getElementById('toast-container');
            const toast = document.createElement('div');
            toast.className = `toast ${type}`;
            toast.innerText = text;
            container.appendChild(toast);
            setTimeout(() => {
                toast.style.opacity = '0';
                toast.style.transform = 'translateY(-10px)';
                setTimeout(() => toast.remove(), 300);
            }, 3000);
        }

        function saveSettings() {
            const ip = document.getElementById('pc-ip').value.trim();
            const key = document.getElementById('gemini-key').value.trim();
            localStorage.setItem('malika_pc_ip', ip);
            localStorage.setItem('malika_gemini_key', key);
            showToast("Sozlamalar saqlandi. Qayta ulanmoqda...", "success");
            initSocket();
            closeSettings();
        }

        function initSocket() {
            const ip = localStorage.getItem('malika_pc_ip') || '127.0.0.1';
            const url = `http://${ip}:5050`;
            
            if (socket) socket.disconnect();
            
            socket = io(url, {
                reconnectionDelay: 1000,
                reconnectionDelayMax: 5000,
                timeout: 10000
            });
            
            socket.on('connect', () => {
                document.getElementById('status-dot').className = 'status-dot online';
                document.getElementById('status-text').innerText = 'Onlayn';
                showToast("PC Serverga ulandi!", "success");
            });

            socket.on('disconnect', () => {
                document.getElementById('status-dot').className = 'status-dot offline';
                document.getElementById('status-text').innerText = 'Offlayn';
                showToast("Serverdan uzildi. Qayta ulanmoqda...", "error");
            });

            // 1. Streaming response (AI chunks)
            socket.on('ai_chunk', (data) => {
                removeSkeletonLoader();
                if (!activeAiMessage) {
                    activeAiMessage = createStreamingMessageElement('ai');
                }
                activeAiMessage.innerText += data.text;
                const container = document.getElementById('chat-container');
                container.scrollTop = container.scrollHeight;
            });

            // 2. Final response delivery
            socket.on('ai_response', (data) => {
                removeSkeletonLoader();
                if (activeAiMessage) {
                    activeAiMessage.classList.remove('typing-cursor');
                    activeAiMessage = null;
                } else {
                    addMessage(data.text, 'ai');
                }
                speak(data.text);
            });

            // User messages from other sources synced
            socket.on('user_message', (data) => {
                addMessage(data.text, 'user');
            });
        }

        function createStreamingMessageElement(type) {
            const container = document.getElementById('chat-container');
            const msg = document.createElement('div');
            msg.className = `msg ${type} typing-cursor`;
            container.appendChild(msg);
            container.scrollTop = container.scrollHeight;
            
            // DOM memory leak prevention
            pruneMessages();
            return msg;
        }

        function addMessage(text, type, shouldCache = true) {
            removeSkeletonLoader();
            const container = document.getElementById('chat-container');
            const msg = document.createElement('div');
            msg.className = `msg ${type}`;
            msg.innerText = text;
            container.appendChild(msg);
            container.scrollTop = container.scrollHeight;
            
            // DOM memory leak prevention (RAM usage optimization)
            pruneMessages();

            // Cache management
            if (shouldCache) {
                cachedChat.push({ text, type });
                if (cachedChat.length > cacheLimit) {
                    cachedChat.shift();
                }
                localStorage.setItem('malika_chat_history', JSON.stringify(cachedChat));
            }
        }

        function showSkeletonLoader() {
            removeSkeletonLoader();
            const container = document.getElementById('chat-container');
            const loader = document.createElement('div');
            loader.className = 'skeleton-msg';
            loader.id = 'skeleton-loader';
            loader.innerHTML = `
                <div class="skeleton-line short"></div>
                <div class="skeleton-line long"></div>
                <div class="skeleton-line medium"></div>
            `;
            container.appendChild(loader);
            container.scrollTop = container.scrollHeight;
        }

        function removeSkeletonLoader() {
            const loader = document.getElementById('skeleton-loader');
            if (loader) loader.remove();
        }

        function pruneMessages() {
            const container = document.getElementById('chat-container');
            // Keep maximum 30 messages in DOM to protect RAM memory
            while (container.children.length > 30) {
                container.removeChild(container.firstChild);
            }
        }

        async function sendMessage() {
            const input = document.getElementById('user-input');
            const text = input.value.trim();
            if (!text) return;

            addMessage(text, 'user');
            input.value = '';
            
            showSkeletonLoader();
            activeAiMessage = null; // Reset current stream

            if (socket && socket.connected) {
                socket.emit('user_command', { text: text });
            } else {
                handleStandalone(text);
            }
        }

        async function handleStandalone(text) {
            const key = localStorage.getItem('malika_gemini_key');
            if (!key) {
                addMessage("PC Serverga ulanmagan va Gemini API kaliti topilmadi.", 'ai');
                return;
            }

            // Direct fallback connection logic (Standalone mode)
            try {
                const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=${key}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        contents: [{ parts: [{ text: text }] }]
                    })
                });
                const resData = await response.json();
                const reply = resData.candidates[0].content.parts[0].text;
                addMessage(reply, 'ai');
                speak(reply);
            } catch(e) {
                addMessage("Kechirasiz, standalone rejimda so'rov muvaffaqiyatsiz tugadi.", 'ai');
            }
        }

        function quickAction(type) {
            document.getElementById('user-input').value = type;
            sendMessage();
        }

        function speak(text) {
            if (!window.speechSynthesis) return;
            window.speechSynthesis.cancel();
            const ut = new SpeechSynthesisUtterance(text);
            ut.lang = 'uz-UZ';
            window.speechSynthesis.speak(ut);
        }
        // Init Setup
        const urlParams = new URLSearchParams(window.location.search);
        const urlIp = urlParams.get('ip');
        if (urlIp) {
            localStorage.setItem('malika_pc_ip', urlIp);
        }
        document.getElementById('pc-ip').value = localStorage.getItem('malika_pc_ip') || '';
        document.getElementById('gemini-key').value = localStorage.getItem('malika_gemini_key') || '';
        initSocket();
    </script>
</body>
</html>"""


# ─── HIGH-PERFORMANCE ASYNC BACKEND (FASTAPI + SOCKET.IO CLASS) ───────────────
class MobilePanel:
    """Asinxron FastAPI + Python-SocketIO yordamida optimallashtirilgan Mobil Boshqaruv Panel Backend Serveri."""

    def __init__(self, jarvis_ref=None, port: int = PORT):
        self.port = port
        self.jarvis = jarvis_ref
        self.ip = _get_local_ip()
        self.app = None
        self.sio = None
        self._thread = None
        self._running = False
        self._loop = None

    def set_jarvis(self, jarvis):
        self.jarvis = jarvis

    # ─── THREAD-SAFE SYNCHRONOUS WRAPPERS FOR MAIN APP CALLS ──────────────────
    def broadcast_log(self, text: str, tag: str = "sys"):
        """Sync code inside main.py logs into async Socket.IO emit."""
        if self.sio and self._loop:
            coro = self.sio.emit("log", {"tag": tag, "text": text})
            asyncio.run_coroutine_threadsafe(coro, self._loop)

    def broadcast_status(self, text: str):
        """Sync status setter."""
        if self.sio and self._loop:
            coro = self.sio.emit("status", {"text": text})
            asyncio.run_coroutine_threadsafe(coro, self._loop)

    def broadcast_vision(self, items):
        """Sync vision emitter."""
        if self.sio and self._loop:
            coro = self.sio.emit("vision_update", {"items": items})
            asyncio.run_coroutine_threadsafe(coro, self._loop)

    def broadcast_device(self, device_id, status, data=None):
        """Sync MQTT device emitter."""
        if self.sio and self._loop:
            coro = self.sio.emit("device_update", {
                "device_id": device_id,
                "status": status,
                "data": data or {}
            })
            asyncio.run_coroutine_threadsafe(coro, self._loop)

    def broadcast_chat(self, text: str, type: str):
        """Sync final response chat emitter."""
        if self.sio and self._loop:
            coro = self.sio.emit("ai_response" if type == "ai" else "user_message", {"text": text})
            asyncio.run_coroutine_threadsafe(coro, self._loop)

    def broadcast_chat_chunk(self, text: str, type: str = "ai"):
        """Sync chunk/token stream emitter."""
        if self.sio and self._loop:
            coro = self.sio.emit("ai_chunk" if type == "ai" else "user_chunk", {"text": text})
            asyncio.run_coroutine_threadsafe(coro, self._loop)

    # ─── FASTAPI & ASYNC ENGINE BUILDER ───────────────────────────────────────
    def _build_app(self):
        fastapi_app = FastAPI(title="Malika AI Panel API", version="2.0.0")
        
        # CORS Setup
        fastapi_app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # Async Socket.IO setup
        sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
        combined_app = socketio.ASGIApp(sio, fastapi_app)
        self.sio = sio

        # ── FastAPI Async HTTP Endpoints ──
        @fastapi_app.get("/", response_class=HTMLResponse)
        async def index():
            # Redis cache optimization
            cached_html = cache.get("html_index")
            if cached_html:
                return cached_html
            cache.set("html_index", _HTML, ttl=600)
            return _HTML

        @fastapi_app.get("/manifest.json")
        async def manifest():
            return {
                "name": "Malika AI Panel",
                "short_name": "Malika",
                "start_url": "/",
                "display": "standalone",
                "background_color": "#020617",
                "theme_color": "#38bdf8",
                "icons": [
                    {
                        "src": "https://raw.githubusercontent.com/Malika-uz/malika-ai-uzbekcha/main/static/Avatar.png",
                        "sizes": "512x512",
                        "type": "image/png",
                        "purpose": "any maskable"
                    }
                ]
            }

        @fastapi_app.get("/api/status")
        async def system_status():
            """Tizim holati — portal sayt uchun."""
            import psutil, platform
            try:
                cpu = psutil.cpu_percent(interval=0)
                ram = psutil.virtual_memory()
                uptime = time.time() - psutil.boot_time()
            except Exception:
                cpu, ram, uptime = 0, None, 0
            return {
                "status": "online",
                "system": platform.node(),
                "os": f"{platform.system()} {platform.release()}",
                "cpu_percent": cpu,
                "ram_total_gb": round(ram.total / (1024**3), 1) if ram else 0,
                "ram_used_percent": ram.percent if ram else 0,
                "uptime_hours": round(uptime / 3600, 1),
                "jarvis_connected": self.jarvis is not None,
                "ip": self.ip,
                "port": self.port,
                "timestamp": int(time.time()),
            }

        @fastapi_app.get("/buy", response_class=HTMLResponse)
        async def buy_page():
            """Sotib olish sahifasini ko'rsatish."""
            buy_path = Path(__file__).resolve().parent / "html" / "buy_license.html"
            if buy_path.exists():
                return buy_path.read_text(encoding="utf-8")
            return "<h1>Sahifa topilmadi</h1>"

        @fastapi_app.get("/qr")
        async def get_qr_image():
            qr_bytes = self.generate_qr()
            if not qr_bytes:
                return Response(content=b"", media_type="image/png", status_code=500)
            return Response(content=qr_bytes, media_type="image/png")

        # Asynchronous Heavy Task Queue handling
        @fastapi_app.post("/run-heavy-task")
        async def trigger_heavy_task(request: Request, background_tasks: BackgroundTasks):
            body = await request.json()
            # Enqueue immediately
            background_tasks.add_task(self._process_heavy_task_job, body)
            return JSONResponse(status_code=202, content={"status": "enqueued", "message": "Heavy task offloaded successfully."})

        # ── Async Socket.IO Event Handlers ──
        @sio.event
        async def connect(sid, environ):
            scope = environ.get('asgi.scope', {})
            client_ip = scope.get('client', ["127.0.0.1"])[0] if scope.get('client') else "127.0.0.1"
            print(f"[MobilePanel] 📱 Telefon ulandi: {client_ip} (sid: {sid})")
            await sio.emit("status", {"text": "ONLINE"}, to=sid)

        @sio.event
        async def disconnect(sid):
            print(f"[MobilePanel] 📴 Telefon uzildi (sid: {sid})")

        @sio.on("ping_check")
        async def on_ping_check(sid, data):
            await sio.emit("pong_check", {"ts": data.get("ts", 0)}, to=sid)

        @sio.on("user_command")
        async def on_command(sid, data):
            text = str(data.get("text", "")).strip()
            if not text:
                return
            print(f"[MobilePanel] 📩 Buyruq: {text}")
            
            # Send dynamic typing feedback instantly
            await sio.emit("ai_chunk", {"text": ""}, to=sid) 
            
            if self.jarvis and self.jarvis.session and self.jarvis._loop:
                try:
                    asyncio.run_coroutine_threadsafe(
                        self.jarvis.session.send_client_content(
                            turns=[{"parts": [{"text": text}]}],
                            turn_complete=True,
                        ),
                        self.jarvis._loop,
                    )
                    await sio.emit("command_result", {"text": f"Yuborildi: {text}"}, to=sid)
                    await sio.emit("cmd_result", {"text": f"Yuborildi: {text}"}, to=sid)
                except Exception as e:
                    await sio.emit("command_result", {"text": f"Xatolik: {e}"}, to=sid)
                    await sio.emit("cmd_result", {"text": f"Xatolik: {e}"}, to=sid)
            elif self.jarvis:
                # Local Offline fallback execution in thread-executor to protect ASGI loop
                loop = asyncio.get_running_loop()
                result = await loop.run_in_executor(None, self.jarvis.handle_offline_command, text)
                await sio.emit("command_result", {"text": f"Offline: {result}"}, to=sid)
                await sio.emit("cmd_result", {"text": f"Offline: {result}"}, to=sid)
                await sio.emit("ai_response", {"text": result}, to=sid)
            else:
                await sio.emit("command_result", {"text": "Malika hali ulanmagan. Biroz kuting..."}, to=sid)
                await sio.emit("cmd_result", {"text": "Malika hali ulanmagan. Biroz kuting..."}, to=sid)

        # Fix/Implement separate send_message endpoint
        @sio.on("send_message")
        async def on_send_message(sid, data):
            receiver = str(data.get("receiver", "")).strip()
            platform = str(data.get("platform", "telegram")).strip().lower()
            message_text = str(data.get("message_text", "")).strip()
            if not receiver or not message_text:
                await sio.emit("message_result", {"text": "Xatolik: Iltimos, kimga va xabar matnini to‘liq kiriting."}, to=sid)
                return
            
            await sio.emit("message_result", {"text": "Xabar yuborish jarayoni boshlandi..."}, to=sid)
            print(f"[MobilePanel] 📩 Xabar yuborilmoqda: {receiver} via {platform}")
            
            # Execute in non-blocking thread executor
            try:
                from actions.send_message import send_message
                loop = asyncio.get_running_loop()
                result = await loop.run_in_executor(None, lambda: send_message({"receiver": receiver, "platform": platform, "message_text": message_text}))
                await sio.emit("message_result", {"text": result}, to=sid)
            except Exception as e:
                await sio.emit("message_result", {"text": f"Xatolik: {e}"}, to=sid)

        @sio.on("write_code")
        async def on_write_code(sid, data):
            code_text = str(data.get("text", "")).strip()
            if not code_text:
                return
            print(f"[MobilePanel] 💻 Kod yozilmoqda")
            try:
                import pyautogui
                import pyperclip
                pyperclip.copy(code_text)
                time.sleep(0.5)
                pyautogui.hotkey('ctrl', 'v')
                await sio.emit("code_result", {"text": "Kod muvaffaqiyatli yozildi!"}, to=sid)
            except Exception as e:
                await sio.emit("code_result", {"text": f"Xatolik: {e}"}, to=sid)

        @sio.on("open_app")
        async def on_open_app(sid, data):
            app_name = str(data.get("app_name", "")).strip()
            if not app_name:
                await sio.emit("app_result", {"text": "Xatolik: Iltimos, ilova nomini kiriting."}, to=sid)
                return
            await sio.emit("app_result", {"text": f"{app_name} ochilmoqda..."}, to=sid)
            print(f"[MobilePanel] 🔓 Ilova ochilmoqda: {app_name}")
            try:
                from actions.open_app import open_app
                loop = asyncio.get_running_loop()
                result = await loop.run_in_executor(None, lambda: open_app({"app_name": app_name}))
                await sio.emit("app_result", {"text": result}, to=sid)
            except Exception as e:
                await sio.emit("app_result", {"text": f"Xatolik: {e}"}, to=sid)

        @sio.on("smart_home_action")
        async def on_smart_home(sid, data):
            action = data.get("action")
            device_id = data.get("device_id")
            from actions.smart_home import smart_home
            
            loop = asyncio.get_running_loop()
            res_str = await loop.run_in_executor(
                None, 
                lambda: smart_home({"action": action, "device_id": device_id}, player=self.jarvis.ui if self.jarvis else None)
            )
            try:
                res_data = json.loads(res_str)
                await sio.emit("smart_home_result", res_data, to=sid)
            except Exception:
                await sio.emit("smart_home_result", {"error": res_str}, to=sid)

        return combined_app, sio

    def _process_heavy_task_job(self, task_data: dict):
        """Worker executing heavy/slow tasks asynchronously."""
        print(f"[Heavy Task Worker] ⚙️ Processing heavy job: {task_data}")
        # Add actual long running job tasks here
        time.sleep(3)
        print("[Heavy Task Worker] ✅ Done.")

    def start(self):
        self.app, self.sio = self._build_app()

        def _run():
            self._running = True
            print(f"[MobilePanel] 🌐 Asinxron FastAPI Server: http://{self.ip}:{self.port}")
            print(f"[MobilePanel] 📱 WebView ulanish manzili: http://{self.ip}:{self.port}")
            
            # Store FastAPI event loop reference
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            
            # Start Uvicorn programmatic runner
            config = uvicorn.Config(self.app, host="0.0.0.0", port=self.port, log_level="warning", loop="asyncio")
            server = uvicorn.Server(config)
            
            # Run within local loop
            self._loop.run_until_complete(server.serve())

        self._thread = threading.Thread(target=_run, daemon=True, name="MobilePanel")
        self._thread.start()

    def get_url(self) -> str:
        return f"http://{self.ip}:{self.port}"

    def generate_qr(self) -> bytes | None:
        """Generates real-time QR Code for mobile connection."""
        if not _QRCODE:
            return None
        try:
            import qrcode
            qr = qrcode.QRCode(box_size=6, border=2)
            qr.add_data(self.get_url())
            qr.make(fit=True)
            img = qr.make_image(fill_color="#38bdf8", back_color="#020617")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue()
        except Exception as e:
            print(f"[MobilePanel] QR Code generation error: {e}")
            return None


# ── Global Singleton ──────────────────────────────────────────────────────────
_panel_instance: MobilePanel | None = None

def get_panel() -> MobilePanel | None:
    return _panel_instance

def start_panel(jarvis_ref=None, port: int = PORT) -> MobilePanel:
    global _panel_instance
    if _panel_instance is None:
        _panel_instance = MobilePanel(jarvis_ref=jarvis_ref, port=port)
        _panel_instance.start()
    elif jarvis_ref is not None:
        _panel_instance.set_jarvis(jarvis_ref)
    return _panel_instance

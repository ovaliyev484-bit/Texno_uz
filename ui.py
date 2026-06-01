import os, json, time, math, random, threading
import tkinter as tk
from tkinter import messagebox, Toplevel, Label
import webbrowser
from collections import deque
from PIL import Image, ImageTk, ImageDraw
import sys, socket
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# Configuration & Styling
# ─────────────────────────────────────────────────────────────
def get_base_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent

BASE_DIR   = get_base_dir()
CONFIG_DIR = BASE_DIR / "config"
API_FILE   = CONFIG_DIR / "api_keys.json"

SYSTEM_NAME = "Malika AI"
MODEL_BADGE = "PROTOTYPE CORE v1.0"

C_BG      = "#02080a"
C_PRI     = "#00e5ff"
C_PRI_G   = "#0088aa"
C_MID     = "#003a4d"
C_DIM     = "#001a24"
C_DIMMER  = "#000d14"
C_ACC     = "#ff8c00"
C_ACC2    = "#00ffcc"
C_TEXT    = "#c2f9ff"
C_PANEL   = "#031117"
C_BORDER  = "#005a73"

MOOD_COLORS = {
    "neutral":   {"top": "#00e5ff", "bot": "#0088aa"},
    "happy":     {"top": "#4caf50", "bot": "#388e3c"},
    "surprised": {"top": "#ff9800", "bot": "#e65100"},
    "sad":       {"top": "#607d8b", "bot": "#455a64"},
    "angry":     {"top": "#d32f2f", "bot": "#b71c1c"},
    "excited":   {"top": "#ffb300", "bot": "#ff8f00"},
    "serious":   {"top": "#455a64", "bot": "#263238"},
    "bored":     {"top": "#795548", "bot": "#5d4037"},
    "joke":      {"top": "#8e24aa", "bot": "#6a1b9a"},
}

MOOD_LABELS = {
    "1": "neutral", "2": "happy", "3": "surprised",
    "4": "sad",     "5": "angry", "6": "excited",
}


# ─────────────────────────────────────────────────────────────
# Helper: smooth lerp
# ─────────────────────────────────────────────────────────────
def lerp(a, b, t):
    return a + (b - a) * t


class JarvisUI:
    def __init__(self, face_path="", size=None):
        self.root = tk.Tk()
        self.root.title(f"{SYSTEM_NAME}")
        self.root.resizable(False, False)

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        W  = min(sw, 1024)
        H  = min(sh, 860)
        self.root.geometry(f"{W}x{H}+{(sw - W) // 2}+{(sh - H) // 2}")
        self.root.configure(bg=C_BG)

        self.W, self.H = W, H
        self.FACE_SZ   = int(H * 0.68)
        self.FCX       = W // 2
        self.FCY       = int(H * 0.44)

        # ── Animation state ───────────────────────────────
        self.speaking     = False
        self.scale        = 1.0
        self.target_scale = 1.0
        self.halo_a       = 80.0
        self.target_halo  = 80.0
        self.mouth_h      = 0.0
        self.target_mouth = 0.0
        self.SPLIT_RATIO  = 0.51
        self.tick         = 0
        self.last_t       = time.time()

        # ── Organic motion ────────────────────────────────
        self.blink_state = 0
        self.floating_y  = 0.0
        self.float_phase = random.uniform(0, math.pi * 2)

        # Mouth noise for organic feel
        self._mouth_noise = 0.0

        self.mood = "neutral"

        self.rotations = [0.0] * 6
        self.particles = [
            {
                "x": random.randint(0, W),
                "y": random.randint(0, H),
                "s": random.uniform(0.6, 2.2),
                "v": random.uniform(0.15, 0.7),
                "a": random.uniform(0.3, 0.8),
            }
            for _ in range(50)
        ]

        self.status_text   = "ONLINE"
        self.net_status    = "CHECKING..."
        self.vision_status = "READY"
        self.last_net_chk  = 0
        self._ping_ms      = 0
        self._net_bytes_old = 0

        self.typing_queue = deque()
        self.is_typing    = False
        self._running     = True
        self._current_tag = "sys"

        # ── Asset cache ───────────────────────────────────
        self._face_pil       = None
        self._upper_face_pil = None
        self._jaw_l_pil      = None
        self._jaw_m_pil      = None
        self._jaw_r_pil      = None
        self._lip_mask_pil   = None
        self._has_face       = False
        self.MW_PX           = 0

        self._u_tk  = None
        self._jl_tk = None
        self._jm_tk = None
        self._jr_tk = None
        self._m_tk  = None

        self._last_scale_key = -1
        self._cached_uh   = 0
        self._cached_jh   = 0
        self._cached_mh   = 10
        self._cached_mwc  = 0
        self._cached_mx0c = 0

        self._geo_cache     = None
        self._geo_cache_key = None

        self._load_face(face_path)
        self._prepare_mouth()

        # ── Canvas ────────────────────────────────────────
        self.canvas = tk.Canvas(
            self.root, width=W, height=H,
            bg=C_BG, highlightthickness=0)
        self.canvas.place(x=0, y=0)

        # ── Stats panel ───────────────────────────────────
        PW = int(W * 0.92)
        PH = 116
        px = (W - PW) // 2
        py = H - PH - 8

        self.stats_container = tk.Frame(
            self.root, bg=C_PANEL,
            highlightbackground=C_BORDER, highlightthickness=1)
        self.stats_container.place(x=px, y=py, width=PW, height=PH)

        self._stat_vars = {}
        stat_defs = [
            ("NET",      "CHECKING...", C_ACC2),
            ("PING",     "--- ms",      C_PRI),
            ("TEZLIK",   "0 B/s",       C_PRI),
            ("KAYFIYAT", "NEUTRAL",     C_PRI),
            ("STATUS",   "ONLINE",      C_ACC2),
        ]
        for col, (label, init_val, color) in enumerate(stat_defs):
            cell = tk.Frame(self.stats_container, bg=C_PANEL)
            cell.grid(row=0, column=col, padx=14, pady=12, sticky="nsew")
            tk.Label(
                cell, text=label,
                fg=C_PRI_G, bg=C_PANEL,
                font=("Consolas", 8, "bold")).pack(anchor="w")
            var = tk.StringVar(value=init_val)
            tk.Label(
                cell, textvariable=var,
                fg=color, bg=C_PANEL,
                font=("Consolas", 14, "bold")).pack(anchor="w")
            self._stat_vars[label] = var

        self._create_nav_btn("📱 QR", self.show_qr_code).grid(
            row=0, column=5, padx=5, pady=5, sticky="ew")
        self._create_nav_btn("🔑 API", self.show_change_api_ui).grid(
            row=0, column=6, padx=5, pady=5, sticky="ew")
        self._create_nav_btn_accent("🛒 SOTIB OLISH", self.open_buy_page).grid(
            row=0, column=7, padx=5, pady=5, sticky="ew")

        for col in range(8):
            self.stats_container.columnconfigure(col, weight=1)

        # Hidden log text widget (used internally)
        self.log_text = tk.Text(self.root, borderwidth=0)
        self.log_text.place(x=-9999, y=-9999)
        self.log_text.configure(state="disabled")
        self.log_text.tag_config("you", foreground="#ffffff")
        self.log_text.tag_config("ai",  foreground=C_PRI)
        self.log_text.tag_config("sys", foreground=C_PRI_G)

        self._start_time = time.time()
        self._update_stats()

        # ── Keyboard bindings ─────────────────────────────
        self.root.bind("<space>", lambda e: self._toggle_speaking())
        for key, mood in MOOD_LABELS.items():
            self.root.bind(f"<Key-{key}>", lambda e, m=mood: self._set_mood(m))

        # ── Consent & API setup ───────────────────────────
        self.CONSENT_FILE        = CONFIG_DIR / "consent.json"
        self._consent_accepted   = self.CONSENT_FILE.exists()
        self._api_key_ready      = self._consent_accepted or self._api_keys_exist()

        if not self._consent_accepted and not self._api_key_ready:
            self._show_setup_ui()

        self._animate()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ─────────────────────────────────────────────────────
    # Face loading
    # ─────────────────────────────────────────────────────
    def _load_face(self, path):
        if not path:
            self._has_face = False
            return
        try:
            sz  = self.FACE_SZ
            img = Image.open(path).convert("RGBA").resize((sz, sz), Image.LANCZOS)
            mask = Image.new("L", (sz, sz), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, sz - 1, sz - 1), fill=255)
            img.putalpha(mask)
            self._face_pil = img
            self._has_face = True
        except Exception as e:
            print(f"[Face] Xato: {e}")
            self._has_face = False

    def _prepare_mouth(self):
        if not self._has_face:
            return
        sz      = self.FACE_SZ
        split_y = int(sz * self.SPLIT_RATIO)
        mask_h  = 12

        self.MW_PX = int(sz * 0.14)
        mx0 = sz // 2 - self.MW_PX // 2
        mx1 = sz // 2 + self.MW_PX // 2

        self._upper_face_pil = self._face_pil.crop((0, 0, sz, split_y))
        self._lip_mask_pil   = self._face_pil.crop(
            (mx0, split_y - mask_h, mx1, split_y + mask_h))

        self._jaw_l_pil = self._face_pil.crop((0,   split_y, mx0, sz))
        self._jaw_m_pil = self._face_pil.crop((mx0, split_y, mx1, sz))
        self._jaw_r_pil = self._face_pil.crop((mx1, split_y, sz,  sz))

    # ─────────────────────────────────────────────────────
    # PhotoImage cache
    # ─────────────────────────────────────────────────────
    def _rebuild_image_cache(self, cur_sz):
        if not self._has_face:
            return False
        try:
            split_ratio = self.SPLIT_RATIO
            u_h  = max(1, int(cur_sz * split_ratio))
            j_h  = max(1, cur_sz - u_h)
            mw_c = max(1, int(cur_sz * 0.14))
            mx0c = cur_sz // 2 - mw_c // 2
            jr_w = max(1, cur_sz - (mx0c + mw_c))

            self._u_tk  = ImageTk.PhotoImage(
                self._upper_face_pil.resize((cur_sz, u_h), Image.BILINEAR))
            self._m_tk  = ImageTk.PhotoImage(
                self._lip_mask_pil.resize((mw_c, 24), Image.BILINEAR))
            self._jl_tk = ImageTk.PhotoImage(
                self._jaw_l_pil.resize((max(1, mx0c), j_h), Image.BILINEAR))
            self._jm_tk = ImageTk.PhotoImage(
                self._jaw_m_pil.resize((mw_c, j_h), Image.BILINEAR))
            self._jr_tk = ImageTk.PhotoImage(
                self._jaw_r_pil.resize((jr_w, j_h), Image.BILINEAR))

            self._cached_uh   = u_h
            self._cached_jh   = j_h
            self._cached_mh   = 24
            self._cached_mwc  = mw_c
            self._cached_mx0c = mx0c
            self._last_scale_key = cur_sz
            return True
        except Exception as e:
            print(f"[Cache] Xato: {e}")
            self._has_face = False
            return False

    @staticmethod
    def _hex_alpha(hex_color, alpha):
        """hex_color + float alpha → '#rrggbb' dimmed."""
        h = hex_color.lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        f = max(0.0, min(1.0, alpha / 255.0))
        return f"#{int(r*f):02x}{int(g*f):02x}{int(b*f):02x}"

    # ─────────────────────────────────────────────────────
    # Animation loop
    # ─────────────────────────────────────────────────────
    def _animate(self):
        if not self._running:
            return
        try:
            self.tick += 1
            now = time.time()

            # Target updates
            interval = 0.045 if self.speaking else 0.38
            if now - self.last_t > interval:
                if self.speaking:
                    self.target_scale = random.uniform(1.03, 1.14)
                    self.target_halo  = random.uniform(170, 255)
                    self.target_mouth = random.uniform(6, 30)
                else:
                    self.target_scale = random.uniform(0.99, 1.015)
                    self.target_halo  = random.uniform(65, 105)
                    self.target_mouth = 0.0
                self.last_t = now

            # Mood boosts
            if self.mood == "happy":
                self.target_scale = max(self.target_scale, 1.06)
                self.target_halo  = max(self.target_halo, 150.0)
            elif self.mood == "surprised":
                self.target_scale = max(self.target_scale, 1.11)
                self.target_halo  = max(self.target_halo, 195.0)
            elif self.mood == "angry":
                self.target_halo  = max(self.target_halo, 130.0)

            # Smooth interpolation
            self.scale   = lerp(self.scale,   self.target_scale, 0.16)
            self.halo_a  = lerp(self.halo_a,  self.target_halo,  0.13)

            # Mouth: add slight organic noise
            self._mouth_noise = lerp(
                self._mouth_noise,
                random.uniform(-1.5, 1.5) if self.speaking else 0.0,
                0.25)
            raw_mouth = lerp(self.mouth_h, self.target_mouth, 0.28)
            self.mouth_h = max(0.0, raw_mouth + self._mouth_noise)

            # Ring rotations
            speeds = [0.7, -0.45, 1.1, -0.85, 0.28, -1.4]
            if self.speaking:
                speeds = [s * 2.8 for s in speeds]
            for i in range(len(self.rotations)):
                self.rotations[i] = (self.rotations[i] + speeds[i]) % 360

            # Blink (8-phase)
            if self.blink_state == 0:
                if random.random() < 0.011:
                    self.blink_state = 1
            else:
                self.blink_state += 1
                if self.blink_state > 8:
                    self.blink_state = 0

            # Floating (sine wave with personal phase offset)
            self.float_phase += 0.042
            self.floating_y   = 7.5 * math.sin(self.float_phase)

            # Particles drift upward
            for p in self.particles:
                p["y"] = (p["y"] - p["v"]) % self.H

            # Periodic internet check
            if now - self.last_net_chk > 12:
                self.last_net_chk = now
                threading.Thread(target=self._check_internet, daemon=True).start()

            self._draw()
            if self._running:
                self.root.after(16, self._animate)
        except (tk.TclError, KeyboardInterrupt):
            self._running = False

    # ─────────────────────────────────────────────────────
    # Draw
    # ─────────────────────────────────────────────────────
    def _draw(self):
        if not self._running:
            return
        try:
            c, W, H     = self.canvas, self.W, self.H
            cx, cy, sz  = self.FCX, self.FCY, self.FACE_SZ
            c.delete("all")

            # 1. Grid background
            step = 52
            for x in range(0, W, step):
                c.create_line(x, 0, x, H, fill="#001520", width=1)
            for y in range(0, H, step):
                c.create_line(0, y, W, y, fill="#001520", width=1)

            # 2. Floating particles
            for p in self.particles:
                a = int(p["a"] * 120)
                col = self._hex_alpha(C_MID, a)
                c.create_oval(
                    p["x"] - p["s"], p["y"] - p["s"],
                    p["x"] + p["s"], p["y"] + p["s"],
                    fill=col, outline="")

            # 3. Outer glow pulse behind face
            glow_r  = sz * 0.56 * self.scale
            glow_a  = int(self.halo_a * 0.30)
            glow_c  = self._hex_alpha(C_PRI, glow_a)
            fy_cy   = cy + int(self.floating_y)
            c.create_oval(
                cx - glow_r, fy_cy - glow_r,
                cx + glow_r, fy_cy + glow_r,
                fill=glow_c, outline="")

            # 4. Tech rings
            ring_cfgs = [
                (sz * 0.62, 3, [90, 45, 90, 45], 0, 1.00),
                (sz * 0.58, 1, [30] * 6,           1, 0.85),
                (sz * 0.53, 4, [180, 180],          2, 0.70),
                (sz * 0.49, 1, [10] * 12,           3, 0.55),
            ]
            for r, width, dashes, rot_idx, alpha_mult in ring_cfgs:
                angle = self.rotations[rot_idx]
                alpha = int(self.halo_a * alpha_mult)
                color = self._hex_alpha(C_PRI, alpha)
                span  = 360 / len(dashes)
                for i, d in enumerate(dashes):
                    start = (angle + i * span) % 360
                    c.create_arc(
                        cx - r, fy_cy - r, cx + r, fy_cy + r,
                        start=start, extent=d * 0.78,
                        outline=color, width=width, style="arc")

            # 5. Face
            if self._has_face:
                self._draw_real_face(c, cx, cy, sz)
            else:
                self._draw_geometric_face(c, cx, cy, sz)

            # 6. Scan line
            scan_y = (self.tick * 3) % H
            c.create_line(0, scan_y, W, scan_y,
                          fill=self._hex_alpha(C_PRI, 22), width=1)

            # 7. HUD overlay
            self._draw_hud(c, W, H)

            # 8. Status bar
            self._draw_status(c, cx, cy, sz)

        except (tk.TclError, KeyboardInterrupt):
            self._running = False

    def _draw_hud(self, c, W, H):
        c.create_text(28, 28, text=f"◈ {SYSTEM_NAME}",
                      fill=C_PRI, font=("Consolas", 11, "bold"), anchor="nw")
        c.create_text(28, 48, text=f"CORE: {MODEL_BADGE}",
                      fill=C_PRI_G, font=("Consolas", 8), anchor="nw")

        net_col = C_ACC2 if "ONLINE" in self.net_status else "#ff4444"
        c.create_text(28, 68, text=f"NET: {self.net_status}",
                      fill=net_col, font=("Consolas", 9, "bold"), anchor="nw")
        c.create_text(28, 86, text=f"VISION: {self.vision_status}",
                      fill=C_ACC, font=("Consolas", 9, "bold"), anchor="nw")

        mood_colors = {
            "neutral": C_PRI, "happy": "#4caf50", "surprised": "#ff9800",
            "sad": "#90a4ae", "angry": "#ff5252", "excited": "#ffeb3b",
            "serious": "#82b1ff", "bored": "#ff9800", "joke": "#ce93d8",
        }
        c.create_text(28, 104, text=f"MOOD: {self.mood.upper()}",
                      fill=mood_colors.get(self.mood, C_PRI),
                      font=("Consolas", 9, "bold"), anchor="nw")

        # Clock
        c.create_text(W - 28, 28, text=time.strftime("%H:%M:%S"),
                      fill=C_PRI, font=("Consolas", 15, "bold"), anchor="ne")
        c.create_text(W - 28, 48, text=time.strftime("%d.%m.%Y"),
                      fill=C_PRI_G, font=("Consolas", 9), anchor="ne")

        # Key hints
        c.create_text(W - 28, H - 16,
                      text="SPACE: gapirish  ·  1-6: kayfiyat",
                      fill=C_MID, font=("Consolas", 8), anchor="se")

    def _draw_status(self, c, cx, cy, sz):
        stat_y   = cy + int(sz * self.scale) // 2 + 55
        speak_c  = C_ACC if self.speaking else C_PRI
        blink    = "●" if self.tick % 36 < 18 else "○"
        label    = "● ANALYZING..." if self.speaking else f"{blink} {self.status_text}"
        c.create_text(cx, stat_y, text=label,
                      fill=speak_c, font=("Consolas", 11, "bold"))

        # Audio visualizer bars
        vy, vh = stat_y + 26, 22
        vw, vn = 9, 28
        vx0 = cx - (vn * vw) // 2
        for i in range(vn):
            if self.speaking:
                bar_h = random.randint(3, vh)
            else:
                bar_h = int(3 + 4 * abs(math.sin(self.tick * 0.09 + i * 0.5)))
            bright = bar_h > vh * 0.65
            col = C_PRI if bright else C_MID
            x0 = vx0 + i * vw
            c.create_rectangle(
                x0, vy + vh - bar_h, x0 + vw - 2, vy + vh,
                fill=col, outline="")

    # ─────────────────────────────────────────────────────
    # Real-face puppetry
    # ─────────────────────────────────────────────────────
    def _draw_real_face(self, c, cx, cy, sz):
        cur_sz = max(4, int(sz * self.scale))

        if cur_sz != self._last_scale_key:
            if not self._rebuild_image_cache(cur_sz):
                self._draw_geometric_face(c, cx, cy, sz)
                return

        if self._u_tk is None:
            self._draw_geometric_face(c, cx, cy, sz)
            return

        top_y = cy - cur_sz // 2 + self.floating_y

        # Micro jitter while speaking
        jx = random.uniform(-0.9, 0.9) if self.speaking else 0.0
        jy = random.uniform(-0.4, 0.4) if self.speaking else 0.0

        # Mouth open amount
        open_amt = int(self.mouth_h * 0.26 * self.scale)
        open_amt = max(0, min(open_amt, self._cached_jh // 3))

        # Dark oval inside open mouth
        if open_amt > 2:
            mw      = int(self._cached_mwc * 0.52)
            mouth_y = top_y + self._cached_uh + jy
            c.create_oval(
                cx - mw + jx, mouth_y - 2,
                cx + mw + jx, mouth_y + open_amt + 5,
                fill="#0d0000", outline="")

        # Upper face
        c.create_image(
            cx + jx,
            top_y + self._cached_uh // 2 + jy,
            image=self._u_tk)

        # Blink overlay
        if self.blink_state > 0:
            blink_ratios = {1: 0.30, 2: 0.60, 3: 0.88, 4: 1.0,
                            5: 1.0,  6: 0.88, 7: 0.60, 8: 0.30}
            ratio  = blink_ratios.get(self.blink_state, 0.0)
            eye_w  = max(2, int(cur_sz * 0.046))
            eye_h  = max(1, int(cur_sz * 0.026 * ratio))
            eye_y  = top_y + int(cur_sz * 0.364) + jy
            lid_c  = "#090909"

            for dx in (-0.100, 0.100):
                ex = cx + int(cur_sz * dx) + jx
                c.create_oval(
                    ex - eye_w, eye_y - eye_h,
                    ex + eye_w, eye_y + eye_h,
                    fill=lid_c, outline=C_PRI, width=1)

        # Jaw panels
        jaw_y = top_y + self._cached_uh + jy

        if self._jl_tk is not None:
            c.create_image(
                cx - cur_sz // 2 + self._cached_mx0c // 2 + jx,
                jaw_y + self._cached_jh // 2,
                image=self._jl_tk)

        if self._jr_tk is not None:
            jr_w = cur_sz - (self._cached_mx0c + self._cached_mwc)
            c.create_image(
                cx + cur_sz // 2 - jr_w // 2 + jx,
                jaw_y + self._cached_jh // 2,
                image=self._jr_tk)

        if self._jm_tk is not None:
            c.create_image(
                cx + jx,
                jaw_y + self._cached_jh // 2 + open_amt,
                image=self._jm_tk)

        # Lip seam mask
        if self._m_tk is not None:
            c.create_image(
                cx + jx,
                jaw_y + self._cached_mh // 2,
                image=self._m_tk)

    # ─────────────────────────────────────────────────────
    # Geometric face (fallback)
    # ─────────────────────────────────────────────────────
    def _draw_geometric_face(self, c, cx, cy, sz):
        cur_sz = max(4, int(sz * self.scale))
        R      = cur_sz // 2
        mood   = MOOD_COLORS.get(self.mood, MOOD_COLORS["neutral"])
        fy     = int(self.floating_y)

        key = (cur_sz, self.mood)
        if self._geo_cache_key != key:
            self._geo_cache_key = key
            face_img = Image.new("RGBA", (cur_sz, cur_sz), (0, 0, 0, 0))
            d        = ImageDraw.Draw(face_img)
            sl       = int(cur_sz * self.SPLIT_RATIO)

            def h2rgb(h):
                h = h.lstrip("#")
                return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

            d.rectangle([0, 0, cur_sz, sl],       fill=h2rgb(mood["top"]) + (215,))
            d.rectangle([0, sl, cur_sz, cur_sz],  fill=h2rgb(mood["bot"]) + (215,))

            mask = Image.new("L", (cur_sz, cur_sz), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, cur_sz - 1, cur_sz - 1), fill=255)
            face_img.putalpha(mask)
            self._geo_cache = ImageTk.PhotoImage(face_img)

        jx = int(random.uniform(-1, 1)) if self.speaking else 0
        c.create_image(cx + jx, cy + fy, image=self._geo_cache)

        # Eyes
        for dx in (-0.30, 0.30):
            ex  = int(cx + R * dx + jx)
            ey  = int(cy - R * 0.20 + fy)
            er  = max(int(R * 0.10), 4)
            blink_sq = 0 if self.blink_state in (0,) else max(1, int(er * 0.5))

            c.create_oval(ex - er - 2, ey - er - 2, ex + er + 2, ey + er + 2,
                          fill="#c8dcff", outline="")
            c.create_oval(ex - er, ey - er, ex + er, ey + er,
                          fill="white", outline="")
            if self.blink_state == 0:
                c.create_oval(ex - er // 2 + 2, ey - er // 2 + 2,
                              ex + er // 2 + 2, ey + er // 2 + 2,
                              fill="#1a3a6e", outline="")
            else:
                c.create_rectangle(ex - er, ey - blink_sq, ex + er, ey + blink_sq,
                                   fill="#111", outline="")

        # Mouth
        mh  = max(self.mouth_h * 0.75, 1.2)
        mw  = max(7, int(R * 0.14))
        moy = int(cy + R * 0.30 + fy)
        col = "#1a3a6e" if mh > 5 else "#b4d2ff"
        c.create_oval(cx - mw + jx, moy - int(mh),
                      cx + mw + jx, moy + int(mh),
                      fill=col, outline="")

    # ─────────────────────────────────────────────────────
    # Helpers & Controls
    # ─────────────────────────────────────────────────────
    def _toggle_speaking(self):
        if self.speaking:
            self.stop_speaking()
            self.write_log("SYS: Jim.")
        else:
            self.start_speaking()
            self.write_log("AI: Gapirmoqdaman...")

    def _set_mood(self, mood: str):
        self.mood = mood
        self.write_log(f"SYS: Kayfiyat → {mood.upper()}")

    def start_speaking(self):
        if self._running:
            self.speaking = True

    def stop_speaking(self):
        self.speaking = False

    def _api_keys_exist(self):
        return API_FILE.exists()

    def wait_for_api_key(self):
        while not self._api_key_ready:
            time.sleep(0.1)

    # ─────────────────────────────────────────────────────
    # Log / typing animation
    # ─────────────────────────────────────────────────────
    def write_log(self, text: str):
        if not self._running:
            return
        try:
            self.typing_queue.append(text)
            tl = text.lower()
            if "you:" in tl:
                self.status_text = "PROCESSING"
            elif "ai:" in tl:
                self.status_text = "GENERATING"
                self.start_speaking()
            if not self.is_typing:
                self._start_typing()

            try:
                from mobile_panel import get_panel
                panel = get_panel()
                if panel:
                    tag = "you" if "you:" in tl else "ai" if "ai:" in tl else "sys"
                    panel.broadcast_log(text, tag=tag)
            except Exception:
                pass
        except Exception:
            pass

    def _start_typing(self):
        if not self._running:
            return
        if not self.typing_queue:
            self.is_typing   = False
            self.status_text = "SYSTEM READY"
            if self.speaking:
                self.stop_speaking()
            return
        self.is_typing = True
        self._type_char(self.typing_queue.popleft(), 0)

    def _type_char(self, text, i):
        if not self._running:
            return
        if i == 0:
            self.log_text.configure(state="normal")
            tl = text.lower()
            self._current_tag = (
                "you" if "you:" in tl else
                "ai"  if "ai:"  in tl else "sys")
        if i < len(text):
            self.log_text.insert(tk.END, text[i], self._current_tag)
            self.log_text.see(tk.END)
            self.root.after(9, self._type_char, text, i + 1)
        else:
            self.log_text.insert(tk.END, "\n")
            self.log_text.configure(state="disabled")
            self.root.after(25, self._start_typing)

    # ─────────────────────────────────────────────────────
    # UI Buttons
    # ─────────────────────────────────────────────────────
    def _create_nav_btn(self, text, cmd):
        return tk.Button(
            self.stats_container, text=text, command=cmd,
            bg=C_MID, fg=C_PRI,
            font=("Consolas", 8, "bold"),
            relief="flat", borderwidth=0, highlightthickness=0,
            activebackground=C_DIM, activeforeground=C_PRI,
            cursor="hand2")

    def _create_nav_btn_accent(self, text, cmd):
        return tk.Button(
            self.stats_container, text=text, command=cmd,
            bg="#b85c00", fg="#ffffff",
            font=("Consolas", 8, "bold"),
            relief="flat", borderwidth=0, highlightthickness=0,
            activebackground="#8a4400", activeforeground="#fff",
            cursor="hand2")

    def open_buy_page(self):
        html_page = BASE_DIR / "html" / "buy_license.html"
        if html_page.exists():
            webbrowser.open(html_page.as_uri())
        else:
            webbrowser.open("https://t.me/teacher_texno")
        self.write_log("SYS: Litsenziya sahifasi ochildi.")

    def show_qr_code(self):
        try:
            from mobile_panel import get_panel
            panel = get_panel()
            if not panel:
                messagebox.showerror("Xato", "Mobil panel ishga tushmagan!")
                return
            qr_data = panel.generate_qr()
            if not qr_data:
                messagebox.showerror("Xato", "QR kod yaratib bo'lmadi")
                return
            qr_win = Toplevel(self.root)
            qr_win.title("Malika Mobile Connect")
            qr_win.geometry("350x450")
            qr_win.configure(bg="#081520")
            import io
            img   = Image.open(io.BytesIO(qr_data)).resize((300, 300), Image.NEAREST)
            photo = ImageTk.PhotoImage(img)
            lbl   = Label(qr_win, image=photo, bg="#081520")
            lbl.image = photo
            lbl.pack(pady=20)
            Label(qr_win, text="Telefoningizda skaner qiling",
                  fg="#00d4ff", bg="#081520", font=("Inter", 12, "bold")).pack()
            Label(qr_win, text=panel.get_url(),
                  fg="white", bg="#081520", font=("Consolas", 10)).pack(pady=5)
        except Exception as e:
            messagebox.showerror("Xato", str(e))

    def show_change_api_ui(self):
        win = Toplevel(self.root)
        win.title("API Kalitini O'zgartirish")
        win.geometry("480x300")
        win.configure(bg=C_DIMMER)
        win.resizable(False, False)
        win.grab_set()

        tk.Label(win, text="🔑  API KALITINI O'ZGARTIRISH",
                 fg=C_PRI, bg=C_DIMMER,
                 font=("Consolas", 12, "bold")).pack(pady=16)
        tk.Label(win, text="Yangi Gemini API yoki Litsenziya kalitini kiriting:",
                 fg=C_TEXT, bg=C_DIMMER, font=("Consolas", 9)).pack(anchor="w", padx=28)

        entry = tk.Entry(
            win, width=52, fg=C_TEXT, bg=C_DIM,
            insertbackground=C_PRI,
            relief="flat", highlightthickness=1,
            highlightbackground=C_BORDER, highlightcolor=C_PRI,
            font=("Consolas", 10))
        entry.pack(fill="x", padx=28, pady=8)

        if API_FILE.exists():
            try:
                current = json.load(open(API_FILE)).get("gemini_api_key", "")
                entry.insert(0, current)
            except Exception:
                pass

        bf = tk.Frame(win, bg=C_DIMMER)
        bf.pack(fill="x", padx=28, pady=14)

        def save_new():
            new_key = entry.get().strip()
            if not new_key:
                messagebox.showwarning("Ogohlantirish",
                                       "Kalit bo'sh bo'lishi mumkin emas!", parent=win)
                return
            os.makedirs(CONFIG_DIR, exist_ok=True)
            with open(API_FILE, "w") as f:
                json.dump({"gemini_api_key": new_key}, f)
            self.write_log("SYS: API kalit yangilandi!")
            messagebox.showinfo("Muvaffaqiyat",
                                "API kalit saqlandi!\nQayta ishga tushiring.", parent=win)
            win.destroy()

        def delete_key():
            if not messagebox.askyesno("Tasdiqlash",
                                       "API kalitni o'chirasizmi?", parent=win):
                return
            for f in (API_FILE, self.CONSENT_FILE):
                if f.exists():
                    f.unlink()
            self._api_key_ready    = False
            self._consent_accepted = False
            self.write_log("SYS: API kalit o'chirildi.")
            messagebox.showinfo("Bajarildi", "Kalit o'chirildi.", parent=win)
            win.destroy()

        for text, cmd, bg in [
            ("💾 Saqlash",     save_new,   C_MID),
            ("🗑 O'chirish",   delete_key, "#8b0000"),
        ]:
            tk.Button(bf, text=text, command=cmd, bg=bg, fg="#fff",
                      font=("Consolas", 9, "bold"), relief="flat",
                      borderwidth=0, padx=12, pady=6,
                      cursor="hand2").pack(side="left", padx=(0, 8))

        tk.Button(bf, text="🛒 Sotib Olish",
                  command=lambda: (win.destroy(), self.open_buy_page()),
                  bg="#b85c00", fg="#fff", font=("Consolas", 9, "bold"),
                  relief="flat", borderwidth=0, padx=12, pady=6,
                  cursor="hand2").pack(side="right")

    # ─────────────────────────────────────────────────────
    # Setup UI (consent + first API key)
    # ─────────────────────────────────────────────────────
    def _show_setup_ui(self):
        self.setup = tk.Frame(
            self.root, bg=C_DIMMER,
            highlightbackground=C_PRI, highlightthickness=2)
        self.setup.place(relx=0.5, rely=0.5, anchor="center",
                         width=640, height=520)

        tk.Label(self.setup, text="◈  NEURAL CORE SETUP & CONSENT  ◈",
                 fg=C_PRI, bg=C_DIMMER,
                 font=("Consolas", 13, "bold")).pack(pady=12)
        tk.Label(self.setup, text="Maxsus Shartlar va Litsenziya Kelishuvi:",
                 fg=C_PRI_G, bg=C_DIMMER,
                 font=("Consolas", 10, "bold")).pack(anchor="w", padx=26, pady=(4, 2))

        terms_frame = tk.Frame(self.setup, bg=C_DIM)
        terms_frame.pack(fill="both", expand=True, padx=26, pady=2)
        sb = tk.Scrollbar(terms_frame)
        sb.pack(side="right", fill="y")

        TERMS = (
            "MALIKA AI — MAXSUR FOYDALANISH VA LITSENZIYA SHARTNOMASI\n\n"
            "1. INTELLEKTUAL MULK: Ushbu dastur Teacher_texno intellektual mulki.\n\n"
            "2. LITSENZIYA: To'liq ishlash uchun API Key yoki litsenziya talab etiladi.\n\n"
            "3. STARTUP: Rozilik bildirsangiz, dastur Windows Startup-ga qo'shiladi.\n\n"
            "4. MAXFIYLIK: Shaxsiy ma'lumotlaringiz uchinchi shaxslarga berilmaydi.\n\n"
            "Kompaniya: 'Teacher_texno' | Rahbar: Valiyev Omadbek"
        )
        self.t_box = tk.Text(
            terms_frame, wrap="word", height=8, bg=C_DIM, fg=C_TEXT,
            font=("Consolas", 9), yscrollcommand=sb.set,
            highlightthickness=0, borderwidth=0)
        self.t_box.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        self.t_box.insert("1.0", TERMS)
        self.t_box.configure(state="disabled")
        sb.config(command=self.t_box.yview)

        self.consent_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            self.setup,
            text="Maxsus shartlar va litsenziya kelishuviga roziman",
            variable=self.consent_var, fg=C_PRI, bg=C_DIMMER,
            activebackground=C_DIMMER, activeforeground=C_PRI,
            selectcolor=C_DIM,
            font=("Consolas", 9, "bold")).pack(anchor="w", padx=26, pady=8)

        tk.Label(self.setup, text="Litsenziya kaliti / Gemini API kaliti:",
                 fg=C_PRI_G, bg=C_DIMMER,
                 font=("Consolas", 10, "bold")).pack(anchor="w", padx=26, pady=(4, 2))
        self.entry = tk.Entry(
            self.setup, width=52, fg=C_TEXT, bg=C_DIM,
            insertbackground=C_PRI, relief="flat",
            highlightthickness=1, highlightbackground=C_BORDER,
            highlightcolor=C_PRI, font=("Consolas", 10))
        self.entry.pack(fill="x", padx=26, pady=2)

        bf = tk.Frame(self.setup, bg=C_DIMMER)
        bf.pack(fill="x", padx=26, pady=(14, 10))

        tk.Button(
            bf, text="🛒 SOTIB OLISH",
            command=lambda: webbrowser.open("https://t.me/teacher_texno"),
            bg="#b85c00", fg="#fff", relief="flat", borderwidth=0,
            font=("Consolas", 10, "bold"), padx=14, pady=8,
            cursor="hand2").pack(side="left", padx=(0, 10))
        tk.Button(
            bf, text="🚀 O'RNATISH & YOQISH",
            command=self._save_api,
            bg=C_MID, fg="#fff", relief="flat", borderwidth=0,
            font=("Consolas", 10, "bold"), padx=14, pady=8,
            cursor="hand2").pack(side="left", fill="x", expand=True)
        tk.Button(
            bf, text="🚪 CHIQISH",
            command=self.on_close,
            bg="#455a64", fg="#fff", relief="flat", borderwidth=0,
            font=("Consolas", 10, "bold"), padx=14, pady=8,
            cursor="hand2").pack(side="right", padx=(10, 0))

    def _save_api(self):
        if not self.consent_var.get():
            messagebox.showwarning("Ogohlantirish",
                                   "Avval shartlarni qabul qiling!")
            return
        key = self.entry.get().strip()
        os.makedirs(CONFIG_DIR, exist_ok=True)

        with open(self.CONSENT_FILE, "w") as f:
            json.dump({"consent_accepted": True, "timestamp": time.time()}, f)

        if not key:
            try:
                sp = BASE_DIR / "config" / "settings.json"
                settings = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
                settings["offline_mode"] = True
                sp.write_text(json.dumps(settings, indent=2, ensure_ascii=False),
                              encoding="utf-8")
                self.write_log("SYS: Offline rejimga o'tdi.")
            except Exception:
                pass
        else:
            with open(API_FILE, "w") as f:
                json.dump({"gemini_api_key": key}, f)

        startup_ok = self._add_to_startup_internal()
        self.setup.destroy()
        self._consent_accepted = True
        self._api_key_ready    = True
        note = "va Startup-ga qo'shildi" if startup_ok else "(startup xatolik)"
        self.write_log(f"SYS: O'rnatildi {note}!")
        self.write_log("SYS: Malika Neural Core Online.")

    def _add_to_startup_internal(self) -> bool:
        try:
            startup_dir = (
                Path(os.environ["APPDATA"])
                / "Microsoft" / "Windows" / "Start Menu"
                / "Programs" / "Startup")
            startup_dir.mkdir(parents=True, exist_ok=True)

            run_bat       = BASE_DIR / "RUN_APP.bat"
            shortcut_path = startup_dir / "Malika_AI.lnk"
            target        = sys.executable if getattr(sys, "frozen", False) else str(run_bat)
            working       = str(BASE_DIR)

            if os.name == "nt":
                try:
                    import win32com.client
                    shell = win32com.client.Dispatch("WScript.Shell")
                    sc    = shell.CreateShortcut(str(shortcut_path))
                    sc.TargetPath      = target
                    sc.WorkingDirectory = working
                    sc.IconLocation    = target
                    sc.Save()
                    return True
                except Exception:
                    pass

                import subprocess
                cmd = (
                    f'$s=(New-Object -ComObject WScript.Shell).CreateShortcut("{shortcut_path}");'
                    f'$s.TargetPath="{target}";$s.WorkingDirectory="{working}";$s.Save()')
                subprocess.run(["powershell", "-Command", cmd],
                               capture_output=True, check=True)
                return True
        except Exception as e:
            print(f"[Startup] {e}")
        return False

    # ─────────────────────────────────────────────────────
    # Network
    # ─────────────────────────────────────────────────────
    def _check_internet(self):
        try:
            t0 = time.time()
            with socket.create_connection(("8.8.8.8", 53), timeout=3):
                self._ping_ms   = int((time.time() - t0) * 1000)
                self.net_status = "ONLINE"
        except Exception:
            self._ping_ms   = -1
            self.net_status = "OFFLINE"

    def _update_stats(self):
        if not self._running:
            return
        try:
            self._stat_vars["NET"].set(self.net_status)
            self._stat_vars["PING"].set(
                "TIMEOUT" if self._ping_ms < 0 else f"{self._ping_ms} ms")

            try:
                import psutil
                counters = psutil.net_io_counters()
                cur   = counters.bytes_sent + counters.bytes_recv
                diff  = cur - self._net_bytes_old
                self._net_bytes_old = cur
                if diff < 1024:
                    spd = f"{diff} B/s"
                elif diff < 1024 * 1024:
                    spd = f"{diff // 1024} KB/s"
                else:
                    spd = f"{diff // (1024 * 1024)} MB/s"
            except ImportError:
                sim = int(50 + 80 * abs(math.sin(time.time() * 0.3)))
                if self.speaking:
                    sim += random.randint(80, 380)
                spd = f"{sim} KB/s"

            self._stat_vars["TEZLIK"].set(spd)
            self._stat_vars["KAYFIYAT"].set(self.mood.upper())
            self._stat_vars["STATUS"].set(
                "ANALYZING" if self.speaking else self.status_text)
        except Exception:
            pass
        if self._running:
            self.root.after(1000, self._update_stats)

    # ─────────────────────────────────────────────────────
    # Close
    # ─────────────────────────────────────────────────────
    def on_close(self):
        self._running = False
        print("[UI] Closing...")
        try:
            self.root.quit()
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)


# ─────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    face = sys.argv[1] if len(sys.argv) > 1 else ""
    ui   = JarvisUI(face_path=face)
    ui.root.mainloop()
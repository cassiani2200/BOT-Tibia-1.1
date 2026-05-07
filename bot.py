"""
TibiaBot 7.4/7.6 - OT Server Bot
Requiere: pip install pymem pywin32 keyboard
"""

import time
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext
import keyboard
from datetime import datetime

# ─────────────────────────────────────────────
#  OFFSETS para Tibia 7.4 / 7.6
#  ⚠ Ajusta según tu cliente OT específico
# ─────────────────────────────────────────────
OFFSETS = {
    "hp":       0x00664B20,
    "hp_max":   0x00664B24,
    "mp":       0x00664B28,
    "mp_max":   0x00664B2C,
    "level":    0x00664B18,
    "pos_x":    0x00664B00,
    "pos_y":    0x00664B04,
    "pos_z":    0x00664B08,
}

PROCESS_NAME = "Tibia.exe"


# ─────────────────────────────────────────────
#  Lectura de memoria
# ─────────────────────────────────────────────
class TibiaMemory:
    def __init__(self):
        self.pm = None
        self.connected = False

    def connect(self):
        try:
            import pymem
            self.pm = pymem.Pymem(PROCESS_NAME)
            self.connected = True
            return True
        except Exception:
            self.connected = False
            return False

    def read_int(self, offset):
        if not self.connected:
            return 0
        try:
            return self.pm.read_int(offset)
        except Exception:
            return 0

    def get_stats(self):
        return {
            "hp":     self.read_int(OFFSETS["hp"]),
            "hp_max": self.read_int(OFFSETS["hp_max"]),
            "mp":     self.read_int(OFFSETS["mp"]),
            "mp_max": self.read_int(OFFSETS["mp_max"]),
            "level":  self.read_int(OFFSETS["level"]),
            "pos_x":  self.read_int(OFFSETS["pos_x"]),
            "pos_y":  self.read_int(OFFSETS["pos_y"]),
        }


# ─────────────────────────────────────────────
#  Input al cliente Tibia
# ─────────────────────────────────────────────
class TibiaInput:
    def __init__(self):
        self.hwnd = None

    def find_window(self):
        try:
            import win32gui
            self.hwnd = win32gui.FindWindow(None, "Tibia")
            if not self.hwnd:
                def cb(hwnd, _):
                    if "tibia" in win32gui.GetWindowText(hwnd).lower():
                        self.hwnd = hwnd
                win32gui.EnumWindows(cb, None)
            return bool(self.hwnd)
        except Exception:
            return False

    def send_key(self, vk):
        if not self.hwnd:
            return
        try:
            import win32api, win32con
            win32api.PostMessage(self.hwnd, win32con.WM_KEYDOWN, vk, 0)
            time.sleep(0.05)
            win32api.PostMessage(self.hwnd, win32con.WM_KEYUP, vk, 0)
        except Exception:
            pass

    def send_hotkey(self, key_str):
        try:
            import win32con
            MAP = {
                "f1": win32con.VK_F1,  "f2": win32con.VK_F2,
                "f3": win32con.VK_F3,  "f4": win32con.VK_F4,
                "f5": win32con.VK_F5,  "f6": win32con.VK_F6,
                "f7": win32con.VK_F7,  "f8": win32con.VK_F8,
                "f9": win32con.VK_F9,  "f10": win32con.VK_F10,
                "f11": win32con.VK_F11,"f12": win32con.VK_F12,
            }
            vk = MAP.get(key_str.lower())
            if vk:
                self.send_key(vk)
        except Exception:
            pass


# ─────────────────────────────────────────────
#  Motor del bot
# ─────────────────────────────────────────────
class BotEngine:
    def __init__(self, mem, inp, log_fn):
        self.mem = mem
        self.inp = inp
        self.log = log_fn
        self.running = False
        self._last_attack = 0
        self.config = {
            "use_heal":        True,
            "heal_hp_pct":     50,
            "heal_key":        "f1",
            "use_mana":        True,
            "mana_pct":        30,
            "mana_key":        "f2",
            "auto_attack":     True,
            "attack_key":      "f3",
            "attack_interval": 2.0,
        }

    def start(self):
        if self.running:
            return
        if not self.mem.connected:
            self.log("❌ Conecta primero a Tibia.exe")
            return
        self.running = True
        threading.Thread(target=self._loop, daemon=True).start()
        self.log("▶️  Bot iniciado.")

    def stop(self):
        self.running = False
        self.log("⏹️  Bot detenido.")

    def _loop(self):
        while self.running:
            try:
                s = self.mem.get_stats()
                hp_max = s["hp_max"] or 1
                mp_max = s["mp_max"] or 1
                hp_pct = s["hp"] / hp_max * 100
                mp_pct = s["mp"] / mp_max * 100

                if self.config["use_heal"] and hp_pct < self.config["heal_hp_pct"]:
                    self.inp.send_hotkey(self.config["heal_key"])
                    self.log(f"💊 HP {hp_pct:.0f}% → {self.config['heal_key'].upper()}")
                    time.sleep(0.3)

                if self.config["use_mana"] and mp_pct < self.config["mana_pct"]:
                    self.inp.send_hotkey(self.config["mana_key"])
                    self.log(f"🔵 MP {mp_pct:.0f}% → {self.config['mana_key'].upper()}")
                    time.sleep(0.3)

                now = time.time()
                if self.config["auto_attack"] and (now - self._last_attack) >= self.config["attack_interval"]:
                    self.inp.send_hotkey(self.config["attack_key"])
                    self._last_attack = now

                time.sleep(0.2)
            except Exception as e:
                self.log(f"⚠️  {e}")
                time.sleep(1)


# ─────────────────────────────────────────────
#  Interfaz gráfica
# ─────────────────────────────────────────────
class BotGUI:
    BG     = "#1a1a2e"
    PANEL  = "#16213e"
    DARK   = "#0f3460"
    ACCENT = "#e94560"
    BLUE   = "#4287f5"
    GREEN  = "#0f9b58"
    TEXT   = "#eaeaea"
    MUTED  = "#7a7a9a"

    def __init__(self):
        self.mem = TibiaMemory()
        self.inp = TibiaInput()
        self.bot = BotEngine(self.mem, self.inp, self.log)

        self.root = tk.Tk()
        self.root.title("⚔ TibiaBot OT v1.0")
        self.root.geometry("530x700")
        self.root.resizable(False, False)
        self.root.configure(bg=self.BG)

        self._vars()
        self._styles()
        self._build()
        self._refresh()

        keyboard.add_hotkey("ctrl+f12", self._toggle)

    def _vars(self):
        self.heal_enabled  = tk.BooleanVar(value=True)
        self.heal_pct      = tk.IntVar(value=50)
        self.heal_key      = tk.StringVar(value="f1")
        self.mana_enabled  = tk.BooleanVar(value=True)
        self.mana_pct      = tk.IntVar(value=30)
        self.mana_key      = tk.StringVar(value="f2")
        self.atk_enabled   = tk.BooleanVar(value=True)
        self.atk_key       = tk.StringVar(value="f3")
        self.atk_interval  = tk.DoubleVar(value=2.0)

    def _styles(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TNotebook",     background=self.BG, borderwidth=0)
        s.configure("TNotebook.Tab", background=self.PANEL, foreground=self.TEXT,
                    padding=[14, 5], font=("Consolas", 10))
        s.map("TNotebook.Tab",       background=[("selected", self.ACCENT)])
        s.configure("TFrame",        background=self.PANEL)
        s.configure("TLabel",        background=self.PANEL, foreground=self.TEXT,
                    font=("Consolas", 10))
        s.configure("TCheckbutton",  background=self.PANEL, foreground=self.TEXT,
                    font=("Consolas", 10))
        s.map("TCheckbutton",        background=[("active", self.PANEL)])
        s.configure("TEntry",        fieldbackground=self.DARK, foreground=self.TEXT,
                    font=("Consolas", 10), insertcolor=self.TEXT)
        s.configure("HP.Horizontal.TProgressbar",
                    troughcolor=self.DARK, background=self.ACCENT, thickness=16)
        s.configure("MP.Horizontal.TProgressbar",
                    troughcolor=self.DARK, background=self.BLUE, thickness=16)

    def _build(self):
        # Header
        hdr = tk.Frame(self.root, bg=self.ACCENT, height=52)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr, text="⚔  TIBIABOT OT  ⚔", bg=self.ACCENT, fg="white",
                 font=("Consolas", 16, "bold")).pack(expand=True)

        # Connection
        cbar = tk.Frame(self.root, bg=self.PANEL, pady=7)
        cbar.pack(fill="x", padx=10, pady=(8, 0))
        self.conn_dot   = tk.Label(cbar, text="●", bg=self.PANEL, fg=self.ACCENT, font=("Consolas", 14))
        self.conn_dot.pack(side="left", padx=(12, 4))
        self.conn_lbl   = tk.Label(cbar, text="Desconectado", bg=self.PANEL, fg=self.ACCENT,
                                   font=("Consolas", 10, "bold"))
        self.conn_lbl.pack(side="left")
        tk.Button(cbar, text="  Conectar  ", command=self._connect,
                  bg=self.GREEN, fg="white", font=("Consolas", 10, "bold"),
                  relief="flat", cursor="hand2", pady=3).pack(side="right", padx=12)

        # Stats strip
        sbar = tk.Frame(self.root, bg=self.DARK, pady=10)
        sbar.pack(fill="x", padx=10, pady=6)
        self._slabels = {}
        for i, (k, t) in enumerate([("hp","HP"),("mp","MP"),("level","LVL"),("pos_x","X"),("pos_y","Y")]):
            col = tk.Frame(sbar, bg=self.DARK)
            col.grid(row=0, column=i, padx=18)
            tk.Label(col, text=t, bg=self.DARK, fg=self.MUTED, font=("Consolas", 8)).pack()
            v = tk.Label(col, text="—", bg=self.DARK, fg=self.ACCENT, font=("Consolas", 14, "bold"))
            v.pack()
            self._slabels[k] = v

        # Bars
        bf = tk.Frame(self.root, bg=self.BG)
        bf.pack(fill="x", padx=14, pady=2)
        for i, (lbl, fg, sty, attr) in enumerate([
            ("HP", self.ACCENT, "HP.Horizontal.TProgressbar", "hp_bar"),
            ("MP", self.BLUE,   "MP.Horizontal.TProgressbar", "mp_bar"),
        ]):
            tk.Label(bf, text=lbl, bg=self.BG, fg=fg, font=("Consolas", 9, "bold"), width=3
                     ).grid(row=i, column=0, pady=3)
            bar = ttk.Progressbar(bf, length=430, mode="determinate", style=sty)
            bar.grid(row=i, column=1, padx=6, pady=3)
            setattr(self, attr, bar)

        # Tabs
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=10, pady=6)
        self._tab_heal(nb)
        self._tab_atk(nb)
        self._tab_log(nb)

        # Controls
        ctrl = tk.Frame(self.root, bg=self.BG, pady=8)
        ctrl.pack(fill="x", padx=10)
        self.start_btn = tk.Button(ctrl, text="▶   INICIAR   (Ctrl+F12)",
                                   command=self._toggle,
                                   bg=self.GREEN, fg="white",
                                   font=("Consolas", 12, "bold"),
                                   relief="flat", cursor="hand2",
                                   pady=9, width=26)
        self.start_btn.pack(side="left", padx=4)
        tk.Button(ctrl, text="Aplicar", command=self._apply,
                  bg=self.DARK, fg=self.TEXT, font=("Consolas", 10),
                  relief="flat", cursor="hand2", pady=9, padx=14
                  ).pack(side="right", padx=4)

    def _tab_heal(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="  💊 Healing  ")
        P = self.PANEL

        def lbl(row, text):
            tk.Label(f, text=text, background=P, foreground=self.TEXT,
                     font=("Consolas", 10)).grid(row=row, column=0, padx=12, pady=7, sticky="w")

        def sep(row, text):
            tk.Label(f, text=text, background=P, foreground=self.MUTED,
                     font=("Consolas", 9)).grid(row=row, column=0, columnspan=4,
                                                padx=12, pady=(12,4), sticky="w")

        def slider(row, var, lo, hi, color, unit="%"):
            tk.Scale(f, from_=lo, to=hi, orient="horizontal", variable=var,
                     bg=P, fg=self.TEXT, highlightthickness=0,
                     troughcolor=self.DARK, activebackground=color, length=180
                     ).grid(row=row, column=1, padx=8, pady=4)
            tk.Label(f, textvariable=var, background=P, foreground=color,
                     font=("Consolas", 11, "bold")).grid(row=row, column=2)
            tk.Label(f, text=unit, background=P, foreground=self.MUTED,
                     font=("Consolas", 10)).grid(row=row, column=3, sticky="w")

        lbl(0, "Auto-heal activado:")
        ttk.Checkbutton(f, variable=self.heal_enabled).grid(row=0, column=1, sticky="w", padx=8)
        tk.Label(f, text="Curar cuando HP < (%):", background=P, foreground=self.MUTED,
                 font=("Consolas", 9)).grid(row=1, column=0, padx=12, pady=5, sticky="w")
        slider(1, self.heal_pct, 10, 90, self.ACCENT)
        lbl(2, "Hotkey curar HP:")
        ttk.Entry(f, textvariable=self.heal_key, width=8).grid(row=2, column=1, sticky="w", padx=8)

        sep(3, "─── Mana ─────────────────────────────")
        lbl(4, "Auto-mana activado:")
        ttk.Checkbutton(f, variable=self.mana_enabled).grid(row=4, column=1, sticky="w", padx=8)
        tk.Label(f, text="Reponer cuando MP < (%):", background=P, foreground=self.MUTED,
                 font=("Consolas", 9)).grid(row=5, column=0, padx=12, pady=5, sticky="w")
        slider(5, self.mana_pct, 10, 90, self.BLUE)
        lbl(6, "Hotkey mana:")
        ttk.Entry(f, textvariable=self.mana_key, width=8).grid(row=6, column=1, sticky="w", padx=8)

    def _tab_atk(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="  ⚔️ Ataque  ")
        P = self.PANEL

        tk.Label(f, text="Auto-ataque activado:", background=P, foreground=self.TEXT,
                 font=("Consolas", 10)).grid(row=0, column=0, padx=12, pady=7, sticky="w")
        ttk.Checkbutton(f, variable=self.atk_enabled).grid(row=0, column=1, sticky="w", padx=8)

        tk.Label(f, text="Hotkey ataque/spell:", background=P, foreground=self.TEXT,
                 font=("Consolas", 10)).grid(row=1, column=0, padx=12, pady=7, sticky="w")
        ttk.Entry(f, textvariable=self.atk_key, width=8).grid(row=1, column=1, sticky="w", padx=8)

        tk.Label(f, text="Intervalo (seg):", background=P, foreground=self.MUTED,
                 font=("Consolas", 9)).grid(row=2, column=0, padx=12, pady=5, sticky="w")
        tk.Scale(f, from_=0.5, to=10.0, resolution=0.5, orient="horizontal",
                 variable=self.atk_interval, bg=P, fg=self.TEXT, highlightthickness=0,
                 troughcolor=self.DARK, activebackground=self.ACCENT, length=180
                 ).grid(row=2, column=1, padx=8, pady=4)
        tk.Label(f, textvariable=self.atk_interval, background=P, foreground=self.ACCENT,
                 font=("Consolas", 11, "bold")).grid(row=2, column=2)
        tk.Label(f, text="s", background=P, foreground=self.MUTED,
                 font=("Consolas", 10)).grid(row=2, column=3, sticky="w")

        tk.Label(f,
            text=("ℹ  Asigna tus spells en el cliente Tibia\n"
                  "   y escribe aquí las mismas teclas (f1–f12).\n\n"
                  "   El bot envía las teclas aunque Tibia\n"
                  "   no esté en primer plano."),
            background=P, foreground=self.MUTED,
            font=("Consolas", 9), justify="left"
        ).grid(row=4, column=0, columnspan=4, padx=14, pady=20, sticky="w")

    def _tab_log(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="  📋 Log  ")
        self.log_area = scrolledtext.ScrolledText(
            f, bg="#0a0a1a", fg="#00ff88",
            font=("Consolas", 9), state="disabled",
            relief="flat", height=10)
        self.log_area.pack(padx=8, pady=8, fill="both", expand=True)
        tk.Button(f, text="Limpiar", command=self._clear_log,
                  bg=self.DARK, fg=self.TEXT, font=("Consolas", 9),
                  relief="flat", cursor="hand2", pady=4).pack(pady=4)

    # ── Actions ────────────────────────────────
    def _connect(self):
        ok  = self.mem.connect()
        win = self.inp.find_window()
        if ok:
            self.conn_dot.config(fg=self.GREEN)
            self.conn_lbl.config(text="Conectado", fg=self.GREEN)
            self.log("✅ Conectado a Tibia.exe")
            if not win:
                self.log("⚠️  Ventana no encontrada — inputs pueden fallar.")
        else:
            self.conn_dot.config(fg=self.ACCENT)
            self.conn_lbl.config(text="Desconectado", fg=self.ACCENT)
            self.log("❌ No se encontró Tibia.exe — ¿está abierto el cliente?")

    def _apply(self):
        self.bot.config.update({
            "use_heal":        self.heal_enabled.get(),
            "heal_hp_pct":     self.heal_pct.get(),
            "heal_key":        self.heal_key.get(),
            "use_mana":        self.mana_enabled.get(),
            "mana_pct":        self.mana_pct.get(),
            "mana_key":        self.mana_key.get(),
            "auto_attack":     self.atk_enabled.get(),
            "attack_key":      self.atk_key.get(),
            "attack_interval": self.atk_interval.get(),
        })
        self.log("⚙️  Configuración aplicada.")

    def _toggle(self):
        if self.bot.running:
            self.bot.stop()
            self.start_btn.config(text="▶   INICIAR   (Ctrl+F12)", bg=self.GREEN)
        else:
            self._apply()
            self.bot.start()
            self.start_btn.config(text="⏹   DETENER   (Ctrl+F12)", bg=self.ACCENT)

    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_area.config(state="normal")
        self.log_area.insert("end", f"[{ts}] {msg}\n")
        self.log_area.see("end")
        self.log_area.config(state="disabled")

    def _clear_log(self):
        self.log_area.config(state="normal")
        self.log_area.delete("1.0", "end")
        self.log_area.config(state="disabled")

    def _refresh(self):
        if self.mem.connected:
            s = self.mem.get_stats()
            for k in ("hp", "mp", "level", "pos_x", "pos_y"):
                self._slabels[k].config(text=str(s[k]))
            if s["hp_max"]: self.hp_bar["value"] = s["hp"] / s["hp_max"] * 100
            if s["mp_max"]: self.mp_bar["value"] = s["mp"] / s["mp_max"] * 100
        self.root.after(500, self._refresh)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = BotGUI()
    app.run()

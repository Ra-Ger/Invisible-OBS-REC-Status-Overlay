import ctypes
from ctypes import wintypes
import json
import os
import threading
import time
import tkinter as tk
import obsws_python as obsws

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "overlay_config.json")

DEFAULT_CONFIG = {
    "obs_host": "localhost",
    "obs_port": 4455,
    "obs_password": "your_password",
    "poll_ms": 250,
    "grace_seconds": 2.0,
    "top_margin": 12,
    "capture_overlay": False,
    "save_position": False,
    "window_x": None,
    "window_y": None,
    "opacity_levels": [1.0, 0.5, 0.25, 0.01],
    "recording_color": "#FF3B30",
    "not_recording_color": "#FFD60A",
    "status_color": "#FFFF00",
    "bg_color": "#141414",
    "font_family": "Consolas",
    "font_size": 14,
    "hotkey_modifiers": ["ctrl", "alt"],
    "hotkey_key": "F10",
}

WDA_NONE = 0x00000000
WDA_EXCLUDEFROMCAPTURE = 0x00000011
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
HOTKEY_ID = 1

KEY_CODES = {
    "F1": 0x70, "F2": 0x71, "F3": 0x72, "F4": 0x73,
    "F5": 0x74, "F6": 0x75, "F7": 0x76, "F8": 0x77,
    "F9": 0x78, "F10": 0x79, "F11": 0x7A, "F12": 0x7B,
    "INSERT": 0x2D, "DELETE": 0x2E, "HOME": 0x24, "END": 0x23,
    "PAGEUP": 0x21, "PAGEDOWN": 0x22, "PAUSE": 0x13,
}


def _is_hex_color(value) -> bool:
    if not isinstance(value, str) or not value.startswith("#"):
        return False
    hex_part = value[1:]
    return len(hex_part) in (3, 6, 8) and all(c in "0123456789abcdefABCDEF" for c in hex_part)


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def load_config() -> dict:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if not os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
        except Exception:
            pass
        return cfg

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            raw = json.load(f)
        if not isinstance(raw, dict):
            return cfg
    except Exception:
        return cfg

    if isinstance(raw.get("obs_host"), str) and raw["obs_host"].strip():
        cfg["obs_host"] = raw["obs_host"].strip()

    if _is_int(raw.get("obs_port")) and 1 <= raw["obs_port"] <= 65535:
        cfg["obs_port"] = raw["obs_port"]

    if isinstance(raw.get("obs_password"), str):
        cfg["obs_password"] = raw["obs_password"]

    if isinstance(raw.get("poll_ms"), (int, float)) and not isinstance(raw.get("poll_ms"), bool):
        if 50 <= raw["poll_ms"] <= 5000:
            cfg["poll_ms"] = int(raw["poll_ms"])

    if isinstance(raw.get("grace_seconds"), (int, float)) and not isinstance(raw.get("grace_seconds"), bool):
        if 0.0 <= raw["grace_seconds"] <= 60.0:
            cfg["grace_seconds"] = float(raw["grace_seconds"])

    if _is_int(raw.get("top_margin")) and 0 <= raw["top_margin"] <= 2000:
        cfg["top_margin"] = raw["top_margin"]

    if isinstance(raw.get("capture_overlay"), bool):
        cfg["capture_overlay"] = raw["capture_overlay"]

    if isinstance(raw.get("save_position"), bool):
        cfg["save_position"] = raw["save_position"]

    if raw.get("window_x") is None or _is_int(raw.get("window_x")):
        cfg["window_x"] = raw.get("window_x")

    if raw.get("window_y") is None or _is_int(raw.get("window_y")):
        cfg["window_y"] = raw.get("window_y")

    levels = raw.get("opacity_levels")
    if isinstance(levels, list) and len(levels) > 0:
        cleaned = []
        for item in levels:
            if isinstance(item, (int, float)) and not isinstance(item, bool):
                val = max(0.0, min(1.0, float(item)))
                cleaned.append(val)
        if cleaned:
            cfg["opacity_levels"] = cleaned

    for color_key in ("recording_color", "not_recording_color", "status_color", "bg_color"):
        if _is_hex_color(raw.get(color_key)):
            cfg[color_key] = raw[color_key]

    if isinstance(raw.get("font_family"), str) and raw["font_family"].strip():
        cfg["font_family"] = raw["font_family"].strip()

    if _is_int(raw.get("font_size")) and 6 <= raw["font_size"] <= 96:
        cfg["font_size"] = raw["font_size"]

    mods = raw.get("hotkey_modifiers")
    if isinstance(mods, list):
        valid_mods = [
            m.lower().strip()
            for m in mods
            if isinstance(m, str) and m.lower().strip() in ("ctrl", "control", "alt", "shift", "win")
        ]
        if valid_mods:
            cfg["hotkey_modifiers"] = valid_mods

    hkey = raw.get("hotkey_key")
    if isinstance(hkey, str) and hkey.strip():
        key_up = hkey.strip().upper()
        if key_up in KEY_CODES or (len(key_up) == 1 and key_up.isalnum()):
            cfg["hotkey_key"] = key_up

    return cfg


def save_window_position(x: int, y: int) -> None:
    try:
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                data = json.loads(json.dumps(DEFAULT_CONFIG))
        else:
            data = json.loads(json.dumps(DEFAULT_CONFIG))

        data["window_x"] = int(x)
        data["window_y"] = int(y)

        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def _parse_hotkey(modifiers: list, key_name: str):
    mod_mask = MOD_NOREPEAT
    for m in modifiers:
        if m in ("ctrl", "control"):
            mod_mask |= MOD_CONTROL
        elif m == "alt":
            mod_mask |= MOD_ALT
        elif m == "shift":
            mod_mask |= MOD_SHIFT
        elif m == "win":
            mod_mask |= MOD_WIN

    key_up = key_name.upper()
    if key_up in KEY_CODES:
        vk = KEY_CODES[key_up]
    elif len(key_up) == 1 and key_up.isalnum():
        vk = ord(key_up)
    else:
        vk = KEY_CODES["F10"]
        mod_mask = MOD_CONTROL | MOD_ALT | MOD_NOREPEAT

    return mod_mask, vk


def _apply_capture_affinity(tk_root, capture_overlay: bool):
    try:
        tk_root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(tk_root.winfo_id()) or tk_root.winfo_id()
        affinity = WDA_NONE if capture_overlay else WDA_EXCLUDEFROMCAPTURE
        ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, affinity)
    except Exception:
        pass


def _place_initial_window(tk_root, cfg: dict):
    tk_root.update_idletasks()
    screen_w = tk_root.winfo_screenwidth()
    screen_h = tk_root.winfo_screenheight()
    win_w = tk_root.winfo_reqwidth()
    win_h = tk_root.winfo_reqheight()

    wx = cfg.get("window_x")
    wy = cfg.get("window_y")

    if cfg.get("save_position") and _is_int(wx) and _is_int(wy):
        # Prosty bezpiecznik, żeby okno nie wyleciało całkiem poza widoczny obszar
        if -win_w + 20 <= wx <= screen_w - 20 and 0 <= wy <= screen_h - 20:
            tk_root.geometry(f"+{wx}+{wy}")
            return

    x = max(0, (screen_w - win_w) // 2)
    y = max(0, cfg["top_margin"])
    tk_root.geometry(f"+{x}+{y}")


class RecOverlay:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.root = tk.Tk()
        self.root.title("OBS REC Status")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        self.opacity_levels = cfg["opacity_levels"]
        self.opacity_index = 0
        self.root.attributes("-alpha", self.opacity_levels[self.opacity_index])

        self.label = tk.Label(
            self.root,
            text="CONNECTING...",
            font=(cfg["font_family"], cfg["font_size"], "bold"),
            fg=cfg["status_color"],
            bg=cfg["bg_color"],
            padx=10,
            pady=4,
        )
        self.label.pack()

        _place_initial_window(self.root, cfg)
        _apply_capture_affinity(self.root, cfg["capture_overlay"])

        self.label.bind("<ButtonPress-1>", self._start_move)
        self.label.bind("<B1-Motion>", self._on_move)
        self.label.bind("<ButtonRelease-1>", self._end_move)
        self.label.bind("<Button-3>", self._cycle_opacity)

        self._stop_event = threading.Event()
        self._hotkey_thread = threading.Thread(target=self._hotkey_listener, daemon=True)
        self._hotkey_thread.start()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.cl = None
        self.last_seen_obs = time.monotonic()
        self._connect()
        self._update_status()

    def _hotkey_listener(self):
        user32 = ctypes.windll.user32
        mod_mask, vk = _parse_hotkey(self.cfg["hotkey_modifiers"], self.cfg["hotkey_key"])
        registered = bool(user32.RegisterHotKey(None, HOTKEY_ID, mod_mask, vk))
        if not registered:
            return

        msg = wintypes.MSG()
        try:
            while not self._stop_event.is_set():
                res = user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1)
                if res > 0:
                    if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                        try:
                            self.root.after(0, self._cycle_opacity)
                        except Exception:
                            break
                else:
                    time.sleep(0.05)
        finally:
            user32.UnregisterHotKey(None, HOTKEY_ID)

    def _cycle_opacity(self, event=None):
        self.opacity_index = (self.opacity_index + 1) % len(self.opacity_levels)
        self.root.attributes("-alpha", self.opacity_levels[self.opacity_index])
        _apply_capture_affinity(self.root, self.cfg["capture_overlay"])

    def _start_move(self, event):
        self._dx = event.x
        self._dy = event.y

    def _on_move(self, event):
        x = self.root.winfo_x() + event.x - self._dx
        y = self.root.winfo_y() + event.y - self._dy
        self.root.geometry(f"+{x}+{y}")

    def _end_move(self, event):
        if self.cfg.get("save_position"):
            save_window_position(self.root.winfo_x(), self.root.winfo_y())

    def _connect(self):
        try:
            self.cl = obsws.ReqClient(
                host=self.cfg["obs_host"],
                port=self.cfg["obs_port"],
                password=self.cfg["obs_password"],
                timeout=0.5,
            )
            self.last_seen_obs = time.monotonic()
        except Exception:
            self.cl = None

    def _update_status(self):
        if self._stop_event.is_set():
            return

        connected_now = False

        if self.cl is None:
            self._connect()
            if self.cl is not None:
                connected_now = True
        else:
            try:
                status = self.cl.get_record_status()
                self.last_seen_obs = time.monotonic()
                connected_now = True

                is_rec = bool(getattr(status, "output_active", False))
                if is_rec:
                    self.label.config(text="RECORDING", fg=self.cfg["recording_color"])
                else:
                    self.label.config(text="NOT RECORDING", fg=self.cfg["not_recording_color"])
            except Exception:
                self.cl = None

        if not connected_now:
            if (time.monotonic() - self.last_seen_obs) >= self.cfg["grace_seconds"]:
                self._on_close()
                return
            self.label.config(text="NO OBS", fg=self.cfg["status_color"])

        self.root.after(self.cfg["poll_ms"], self._update_status)

    def _on_close(self):
        if self.cfg.get("save_position"):
            try:
                save_window_position(self.root.winfo_x(), self.root.winfo_y())
            except Exception:
                pass
        self._stop_event.set()
        try:
            self.root.destroy()
        except Exception:
            pass

    def run(self):
        try:
            self.root.mainloop()
        finally:
            self._stop_event.set()


if __name__ == "__main__":
    config = load_config()
    RecOverlay(config).run()
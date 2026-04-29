"""通用 UI 组件、样式与音效。
颜色从 theme 模块动态读取；主题切换在应用重启后生效。"""
import tkinter as tk
from tkinter import ttk

from app import theme, storage

# 应用初始主题（从设置中读取）
_settings = storage.get_settings()
theme.set_theme(_settings.get("theme", "light"))
_T = theme.current()
_FS = float(_settings.get("font_scale", 1.0))

# 颜色常量（按当前主题）
COLOR_BG = _T["BG"]
COLOR_PRIMARY = _T["PRIMARY"]
COLOR_PRIMARY_DARK = _T["PRIMARY_DARK"]
COLOR_TEXT = _T["TEXT"]
COLOR_MUTED = _T["MUTED"]
COLOR_CARD = _T["CARD"]
COLOR_CARD_ALT = _T["CARD_ALT"]
COLOR_BORDER = _T["BORDER"]
COLOR_SUCCESS = _T["SUCCESS"]
COLOR_PINK = _T["PINK"]


def _scaled(size: int):
    return max(8, int(size * _FS))

FONT_TITLE = ("Microsoft YaHei UI", _scaled(22), "bold")
FONT_SUB = ("Microsoft YaHei UI", _scaled(12))
FONT_BODY = ("Microsoft YaHei UI", _scaled(11))
FONT_BUTTON = ("Microsoft YaHei UI", _scaled(11), "bold")


def setup_styles(root: tk.Tk):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TFrame", background=COLOR_BG)
    style.configure("Card.TFrame", background=COLOR_CARD, relief="flat")
    style.configure("TLabel", background=COLOR_BG, foreground=COLOR_TEXT, font=FONT_BODY)
    style.configure("Title.TLabel", background=COLOR_BG, foreground=COLOR_PRIMARY_DARK, font=FONT_TITLE)
    style.configure("Sub.TLabel", background=COLOR_BG, foreground=COLOR_MUTED, font=FONT_SUB)
    style.configure("Card.TLabel", background=COLOR_CARD, foreground=COLOR_TEXT, font=FONT_BODY)
    style.configure("CardTitle.TLabel", background=COLOR_CARD, foreground=COLOR_TEXT,
                    font=("Microsoft YaHei UI", 14, "bold"))
    style.configure("Status.TLabel", background=COLOR_CARD, foreground=COLOR_MUTED, font=("Microsoft YaHei UI", 10))
    style.configure("Done.TLabel", background=COLOR_CARD, foreground=COLOR_SUCCESS,
                    font=("Microsoft YaHei UI", 10, "bold"))
    style.configure("Primary.TButton", background=COLOR_PRIMARY, foreground="white",
                    font=FONT_BUTTON, borderwidth=0, padding=(16, 8))
    style.map("Primary.TButton",
              background=[("active", COLOR_PRIMARY_DARK), ("pressed", COLOR_PRIMARY_DARK)])
    style.configure("Ghost.TButton", background=COLOR_BG, foreground=COLOR_PRIMARY,
                    font=FONT_BUTTON, borderwidth=1, padding=(12, 6))


class TestWindow(tk.Toplevel):
    """测试窗口基类：提供统一标题、进度条、容器。"""
    def __init__(self, parent, title: str, total_steps: int = 0):
        super().__init__(parent)
        self.title(title)
        self.geometry("780x560")
        self.minsize(640, 480)
        self.configure(bg=COLOR_BG)
        self.resizable(True, True)
        self.transient(parent)
        self.grab_set()
        self._total = total_steps

        header = ttk.Frame(self, style="TFrame")
        header.pack(fill="x", padx=24, pady=(20, 8))
        ttk.Label(header, text=title, style="Title.TLabel").pack(anchor="w")

        if total_steps > 0:
            self.progress_var = tk.DoubleVar(value=0)
            self.progress = ttk.Progressbar(self, variable=self.progress_var, maximum=total_steps, length=720)
            self.progress.pack(padx=24, pady=(4, 8))
            self.progress_label = ttk.Label(self, text=f"0 / {total_steps}", style="Sub.TLabel")
            self.progress_label.pack()

        self.body = ttk.Frame(self, style="TFrame")
        self.body.pack(fill="both", expand=True, padx=24, pady=12)

    def update_progress(self, step: int):
        if hasattr(self, "progress_var"):
            self.progress_var.set(step)
            self.progress_label.config(text=f"{step} / {self._total}")

    def clear_body(self):
        for w in self.body.winfo_children():
            w.destroy()


# ===== 音效 =====
def play_click():
    if not storage.get_settings().get("sound", True):
        return
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_OK)
    except Exception:
        pass


def play_success():
    if not storage.get_settings().get("sound", True):
        return
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_ICONASTERISK)
    except Exception:
        pass


def make_button(parent, text, command, style="Primary.TButton"):
    def wrapped():
        play_click()
        command()
    return ttk.Button(parent, text=text, command=wrapped, style=style)

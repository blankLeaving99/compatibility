"""历史成长档案：显示历次测试结果时间线。"""
import tkinter as tk
from tkinter import ttk

from app import storage
from app.ui_common import (
    TestWindow, COLOR_CARD, COLOR_BG, COLOR_PRIMARY_DARK, COLOR_PRIMARY,
    COLOR_MUTED, COLOR_TEXT,
)

LABELS = {
    "mbti": ("🔬", "MBTI"),
    "love": ("💕", "恋爱默契"),
    "zodiac": ("⭐", "星座"),
    "taste": ("🍜", "口味"),
}


def _summary(test, data):
    if test == "mbti":
        return f"{data.get('type','')} {data.get('nick','')}"
    if test == "love":
        return f"{data.get('a','')} ❤ {data.get('b','')} · {data.get('score',0)}%"
    if test == "zodiac":
        return f"{data.get('z1','')} × {data.get('z2','')} · {data.get('score',0)}分"
    if test == "taste":
        return data.get("name", "")
    return ""


class HistoryWindow(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "📈 成长档案", total_steps=0)
        self.geometry("780x600")
        self.on_done = on_done
        self.show()

    def show(self):
        self.clear_body()
        hist = storage.get_history()
        if not hist:
            ttk.Label(self.body,
                      text="还没有任何历史记录。\n完成测试后会自动记录在这里。",
                      style="Sub.TLabel").pack(pady=40)
            return

        # 统计
        stats = ttk.Frame(self.body, style="Card.TFrame")
        stats.pack(fill="x", pady=(0, 10))
        stats.configure(padding=16)
        counts = {}
        for h in hist:
            counts[h["test"]] = counts.get(h["test"], 0) + 1
        tk.Label(stats, text="📊 总览",
                 font=("Microsoft YaHei UI", 13, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        line = tk.Frame(stats, bg=COLOR_CARD)
        line.pack(fill="x", pady=(8, 0))
        tk.Label(line, text=f"总测试次数：{len(hist)}",
                 font=("Microsoft YaHei UI", 11),
                 bg=COLOR_CARD, fg=COLOR_TEXT).pack(side="left", padx=(0, 16))
        for k, (icon, name) in LABELS.items():
            if k in counts:
                tk.Label(line, text=f"{icon} {name} ×{counts[k]}",
                         font=("Microsoft YaHei UI", 11),
                         bg=COLOR_CARD, fg=COLOR_PRIMARY).pack(side="left", padx=8)

        # 时间线
        outer = tk.Frame(self.body, bg=COLOR_BG)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=COLOR_BG, highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COLOR_BG)
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw", width=700)
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        for h in reversed(hist):
            self._render_item(inner, h)

    def _render_item(self, parent, h):
        icon, name = LABELS.get(h["test"], ("📌", h["test"]))
        ts = h["ts"].replace("T", " ")
        card = tk.Frame(parent, bg=COLOR_CARD, highlightthickness=1,
                        highlightbackground="#e5e7eb")
        card.pack(fill="x", padx=4, pady=4)
        inner = tk.Frame(card, bg=COLOR_CARD)
        inner.pack(fill="x", padx=14, pady=10)
        tk.Label(inner, text=icon, font=("Segoe UI Emoji", 18),
                 bg=COLOR_CARD).pack(side="left")
        info = tk.Frame(inner, bg=COLOR_CARD)
        info.pack(side="left", fill="x", expand=True, padx=10)
        tk.Label(info, text=f"{name}  ·  {_summary(h['test'], h.get('data', {}))}",
                 font=("Microsoft YaHei UI", 11, "bold"),
                 bg=COLOR_CARD, fg=COLOR_TEXT).pack(anchor="w")
        tk.Label(info, text=ts, font=("Microsoft YaHei UI", 9),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w")

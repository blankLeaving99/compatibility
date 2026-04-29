"""性格测试套件 - 主入口
启动一个桌面 GUI，包含 5 个测试模块。
依赖与数据都放在项目同级目录下：
  - vendor/   第三方库（pip --target 安装到此处）
  - data/     用户数据（results.json 等）
删除整个项目文件夹即可彻底卸载，不会留下任何残留。
"""
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

# 把同级 vendor 目录加入模块搜索路径（用于运行时按需安装的依赖）
_VENDOR = os.path.join(
    os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False)
                                    else __file__)),
    "vendor",
)
if os.path.isdir(_VENDOR) and _VENDOR not in sys.path:
    sys.path.insert(0, _VENDOR)

from app import storage
from app.ui_common import (
    setup_styles, make_button,
    COLOR_BG, COLOR_CARD, COLOR_PRIMARY, COLOR_PRIMARY_DARK,
    COLOR_MUTED, COLOR_SUCCESS, COLOR_PINK,
)
from app.modules.mbti import MBTITest
from app.modules.love import LoveTest
from app.modules.zodiac import ZodiacTest
from app.modules.taste import TasteTest
from app.modules.personality import PersonalityMatch
from app.modules.friends import FriendsManager
from app.modules.achievements import AchievementsWindow
from app.modules.history import HistoryWindow
from app.modules.daily import DailyWindow
from app.modules.share_card import ShareCardWindow
from app.modules.qr_share import QRShareWindow
from app.modules.ai_insight import AIInsightWindow
from app.modules.guess_mode import GuessMode
from app.modules.settings_panel import SettingsWindow


def resource_path(rel: str) -> str:
    """兼容 PyInstaller 打包后的资源路径。"""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


TESTS = [
    {"key": "personality", "icon": "🧠", "title": "性格匹配测试",
     "desc": "查看所有测试完成状态并生成综合性格分析",
     "color": "#7c3aed", "cls": PersonalityMatch, "is_overview": True},
    {"key": "mbti", "icon": "🔬", "title": "MBTI 职业性格测试",
     "desc": "48 题专业版，测出你的 16 型人格与职业方向",
     "color": "#2563eb", "cls": MBTITest},
    {"key": "love", "icon": "💕", "title": "恋爱默契大挑战",
     "desc": "12 题异步双人答题，测算情侣默契度",
     "color": "#ec4899", "cls": LoveTest},
    {"key": "zodiac", "icon": "⭐", "title": "星座配对测试",
     "desc": "12 星座元素匹配，输入生日即可分析",
     "color": "#f59e0b", "cls": ZodiacTest},
    {"key": "taste", "icon": "🍜", "title": "口味匹配测试",
     "desc": "10 题美食人格，发现你的味觉性格",
     "color": "#10b981", "cls": TasteTest},
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("✨ 性格测试套件")
        self.geometry("960x680")
        self.configure(bg=COLOR_BG)
        self.minsize(900, 640)
        try:
            ico = resource_path("static/image.ico")
            if os.path.exists(ico):
                self.iconbitmap(ico)
        except Exception:
            pass
        setup_styles(self)
        self._build_ui()

    def _build_ui(self):
        # 顶部
        header = tk.Frame(self, bg=COLOR_BG)
        header.pack(fill="x", padx=32, pady=(20, 4))
        title_row = tk.Frame(header, bg=COLOR_BG)
        title_row.pack(fill="x")
        tk.Label(title_row, text="✨ 性格测试套件",
                 font=("Microsoft YaHei UI", 24, "bold"),
                 fg=COLOR_PRIMARY_DARK, bg=COLOR_BG).pack(side="left", anchor="w")
        # 顶部右上角设置按钮
        ttk.Button(title_row, text="⚙️ 设置",
                   style="Ghost.TButton",
                   command=self.open_settings).pack(side="right")
        tk.Label(header, text="5 大模块 × 好友匹配 × AI 解读 × 成就墙",
                 font=("Microsoft YaHei UI", 11),
                 fg=COLOR_MUTED, bg=COLOR_BG).pack(anchor="w", pady=(4, 0))

        # 功能工具栏（多个快捷入口）
        toolbar = tk.Frame(self, bg=COLOR_BG)
        toolbar.pack(fill="x", padx=24, pady=(8, 0))
        for icon, label, fn in [
            ("👥", "好友管理", self.open_friends),
            ("🏆", "成就墙", self.open_achievements),
            ("📈", "成长档案", self.open_history),
            ("📅", "每日一题", self.open_daily),
            ("🎴", "分享卡", self.open_share),
            ("📱", "二维码", self.open_qr),
            ("💬", "AI 解读", self.open_ai),
            ("🤝", "猜 TA", self.open_guess),
        ]:
            ttk.Button(toolbar, text=f"{icon} {label}",
                       style="Ghost.TButton",
                       command=fn).pack(side="left", padx=4)

        # 主体卡片网格
        self.grid_frame = tk.Frame(self, bg=COLOR_BG)
        self.grid_frame.pack(fill="both", expand=True, padx=24, pady=12)

        # 底部
        bottom = tk.Frame(self, bg=COLOR_BG)
        bottom.pack(fill="x", padx=32, pady=(4, 18))
        ttk.Button(bottom, text="清除所有结果",
                   style="Ghost.TButton",
                   command=self.clear_data).pack(side="right")
        self.status_lbl = tk.Label(bottom, text="", font=("Microsoft YaHei UI", 10),
                                   fg=COLOR_MUTED, bg=COLOR_BG)
        self.status_lbl.pack(side="left")

        self.refresh()

    def refresh(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        data = storage.load()
        cols = 2
        for i, t in enumerate(TESTS):
            r, c = divmod(i, cols)
            self._build_card(self.grid_frame, t, data.get(t["key"]),
                             row=r, col=c)
        for c in range(cols):
            self.grid_frame.columnconfigure(c, weight=1, uniform="card")
        for r in range((len(TESTS) + cols - 1) // cols):
            self.grid_frame.rowconfigure(r, weight=1)

        done = sum(1 for t in TESTS if not t.get("is_overview") and t["key"] in data)
        total = sum(1 for t in TESTS if not t.get("is_overview"))
        self.status_lbl.config(text=f"已完成 {done} / {total} 项测试  ·  数据保存于本地")

    def _build_card(self, parent, t, result, row, col):
        card = tk.Frame(parent, bg=COLOR_CARD, highlightthickness=1,
                        highlightbackground="#e5e7eb")
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        inner = tk.Frame(card, bg=COLOR_CARD)
        inner.pack(fill="both", expand=True, padx=20, pady=18)

        top = tk.Frame(inner, bg=COLOR_CARD)
        top.pack(fill="x")
        tk.Label(top, text=t["icon"], font=("Segoe UI Emoji", 26),
                 bg=COLOR_CARD).pack(side="left")
        title_box = tk.Frame(top, bg=COLOR_CARD)
        title_box.pack(side="left", padx=12, fill="x", expand=True)
        tk.Label(title_box, text=t["title"],
                 font=("Microsoft YaHei UI", 14, "bold"),
                 fg=t["color"], bg=COLOR_CARD).pack(anchor="w")

        # 状态标签
        if t.get("is_overview"):
            done_count = sum(1 for x in TESTS if not x.get("is_overview")
                             and storage.get_result(x["key"]))
            total = sum(1 for x in TESTS if not x.get("is_overview"))
            status = f"📊 已完成 {done_count}/{total}"
            sc = COLOR_PRIMARY
        elif result:
            status = "✅ 已完成"
            sc = COLOR_SUCCESS
        else:
            status = "⭕ 未完成"
            sc = COLOR_MUTED
        tk.Label(title_box, text=status, font=("Microsoft YaHei UI", 10, "bold"),
                 fg=sc, bg=COLOR_CARD).pack(anchor="w", pady=(2, 0))

        tk.Label(inner, text=t["desc"], font=("Microsoft YaHei UI", 10),
                 fg=COLOR_MUTED, bg=COLOR_CARD,
                 wraplength=380, justify="left").pack(anchor="w", pady=(10, 8))

        # 上次结果摘要
        if result and not t.get("is_overview"):
            summary = self._summary(t["key"], result)
            tk.Label(inner, text=summary, font=("Microsoft YaHei UI", 10),
                     fg="#1f2937", bg="#f3f4f6",
                     padx=10, pady=6, wraplength=380,
                     justify="left").pack(anchor="w", fill="x", pady=4)

        btn_text = "查看 / 重新测试" if result and not t.get("is_overview") else (
            "查看分析" if t.get("is_overview") else "开始测试")
        btn = tk.Button(inner, text=btn_text,
                        font=("Microsoft YaHei UI", 11, "bold"),
                        bg=t["color"], fg="white",
                        activebackground=t["color"], activeforeground="white",
                        bd=0, padx=18, pady=8, cursor="hand2",
                        command=lambda c=t["cls"]: self.open_test(c))
        btn.pack(anchor="w", pady=(8, 0))

    def _summary(self, k, v):
        if k == "mbti":
            return f"类型：{v.get('type')}  {v.get('nick')}"
        if k == "love":
            return f"{v.get('a')} ❤ {v.get('b')}  ·  默契 {v.get('score')}%"
        if k == "zodiac":
            return f"{v.get('z1')} × {v.get('z2')}  ·  {v.get('score')} 分"
        if k == "taste":
            return f"美食人格：{v.get('name')}"
        return ""

    def open_test(self, cls):
        cls(self, on_done=self.refresh)

    def open_friends(self):
        FriendsManager(self, on_done=self.refresh)

    def open_achievements(self):
        AchievementsWindow(self, on_done=self.refresh)

    def open_history(self):
        HistoryWindow(self, on_done=self.refresh)

    def open_daily(self):
        DailyWindow(self, on_done=self.refresh)

    def open_share(self):
        ShareCardWindow(self, on_done=self.refresh)

    def open_qr(self):
        QRShareWindow(self, on_done=self.refresh)

    def open_ai(self):
        AIInsightWindow(self, on_done=self.refresh)

    def open_guess(self):
        GuessMode(self, on_done=self.refresh)

    def open_settings(self):
        SettingsWindow(self, on_done=self.refresh)

    def clear_data(self):
        if messagebox.askyesno("确认", "确定要清除所有测试结果吗？\n（个人档案和好友列表会保留）"):
            storage.clear_results()
            self.refresh()


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()

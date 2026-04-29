"""成就系统：定义所有徽章、检测条件、解锁通知。"""
import tkinter as tk
from tkinter import ttk

from app import storage
from app.ui_common import (
    TestWindow, make_button,
    COLOR_CARD, COLOR_PRIMARY_DARK, COLOR_MUTED, COLOR_SUCCESS, COLOR_BG, play_success,
)

# (id, icon, title, desc, check_fn(state) -> bool)
ACHIEVEMENTS = [
    ("first_test", "🎯", "初次起航", "完成第一个测试"),
    ("all_done", "🏆", "全能测试者", "完成全部 4 项测试"),
    ("mbti_done", "🔬", "MBTI 达人", "完成 MBTI 测试"),
    ("love_done", "💕", "情感达人", "完成恋爱默契测试"),
    ("zodiac_done", "⭐", "星象学家", "完成星座配对"),
    ("taste_done", "🍜", "美食家", "完成口味人格测试"),
    ("love_high", "💝", "灵魂伴侣", "恋爱默契得分 ≥ 80"),
    ("first_friend", "🤝", "破冰者", "添加第一个好友"),
    ("social_butterfly", "🦋", "社交达人", "添加 5 个或以上好友"),
    ("network_master", "🌐", "人脉之王", "添加 10 个或以上好友"),
    ("dark_mode", "🌙", "夜行者", "切换到深色主题"),
    ("perfect_match", "💯", "完美匹配", "与某位好友综合契合度 ≥ 90"),
    ("daily_3", "📅", "三日打卡", "每日一题连续 3 天"),
    ("daily_7", "📆", "周更不停", "每日一题连续 7 天"),
    ("introvert", "🌌", "内向天才", "MBTI 类型为 INTJ 或 INTP"),
    ("rare_type", "💎", "稀有类型", "MBTI 类型为 INFJ"),
]


def check_after_test(test_key: str, result: dict) -> list:
    """每次完成测试后调用，返回新解锁成就列表 [(id,icon,title,desc), ...]"""
    unlocked = []
    my = storage.get_my_results()
    friends = storage.get_friends()

    def unlock(aid):
        if storage.unlock_achievement(aid):
            for a in ACHIEVEMENTS:
                if a[0] == aid:
                    unlocked.append(a)
                    break

    if my:
        unlock("first_test")
    if test_key == "mbti":
        unlock("mbti_done")
        t = result.get("type", "")
        if t in ("INTJ", "INTP"):
            unlock("introvert")
        if t == "INFJ":
            unlock("rare_type")
    if test_key == "love":
        unlock("love_done")
        if result.get("score", 0) >= 80:
            unlock("love_high")
    if test_key == "zodiac":
        unlock("zodiac_done")
    if test_key == "taste":
        unlock("taste_done")
    if all(k in my for k in ("mbti", "love", "zodiac", "taste")):
        unlock("all_done")
    return unlocked


def check_friend_added():
    unlocked = []
    n = len(storage.get_friends())
    if n >= 1 and storage.unlock_achievement("first_friend"):
        unlocked.append(_get("first_friend"))
    if n >= 5 and storage.unlock_achievement("social_butterfly"):
        unlocked.append(_get("social_butterfly"))
    if n >= 10 and storage.unlock_achievement("network_master"):
        unlocked.append(_get("network_master"))
    return unlocked


def _get(aid):
    for a in ACHIEVEMENTS:
        if a[0] == aid:
            return a
    return None


def show_unlocked(parent, items):
    """弹窗展示新解锁的成就。"""
    if not items:
        return
    play_success()
    win = tk.Toplevel(parent)
    win.title("🎉 成就解锁")
    win.geometry("420x320")
    win.configure(bg=COLOR_BG)
    win.transient(parent)
    win.grab_set()
    tk.Label(win, text="🎉 恭喜解锁新成就！", font=("Microsoft YaHei UI", 16, "bold"),
             bg=COLOR_BG, fg=COLOR_PRIMARY_DARK).pack(pady=(20, 10))
    for aid, icon, title, desc in items:
        card = tk.Frame(win, bg=COLOR_CARD, highlightthickness=1,
                        highlightbackground="#e5e7eb")
        card.pack(fill="x", padx=20, pady=6)
        inner = tk.Frame(card, bg=COLOR_CARD)
        inner.pack(fill="x", padx=12, pady=10)
        tk.Label(inner, text=icon, font=("Segoe UI Emoji", 22),
                 bg=COLOR_CARD).pack(side="left")
        tb = tk.Frame(inner, bg=COLOR_CARD)
        tb.pack(side="left", padx=10)
        tk.Label(tb, text=title, font=("Microsoft YaHei UI", 12, "bold"),
                 bg=COLOR_CARD, fg=COLOR_SUCCESS).pack(anchor="w")
        tk.Label(tb, text=desc, font=("Microsoft YaHei UI", 10),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w")
    ttk.Button(win, text="太棒了！", style="Primary.TButton",
               command=win.destroy).pack(pady=14)


class AchievementsWindow(TestWindow):
    """成就墙：显示已解锁与未解锁的所有成就。"""
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "🏆 成就墙", total_steps=0)
        self.on_done = on_done
        self.geometry("780x600")
        self.show()

    def show(self):
        self.clear_body()
        unlocked = storage.get_achievements()
        total = len(ACHIEVEMENTS)
        got = sum(1 for a in ACHIEVEMENTS if a[0] in unlocked)

        head = ttk.Frame(self.body, style="Card.TFrame")
        head.pack(fill="x", pady=(0, 10))
        head.configure(padding=18)
        tk.Label(head, text=f"🏆 已获得 {got} / {total}",
                 font=("Microsoft YaHei UI", 16, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        pct = round(got / total * 100)
        bar_bg = tk.Frame(head, bg="#e5e7eb", height=8)
        bar_bg.pack(fill="x", pady=(8, 0))
        bar = tk.Frame(bar_bg, bg=COLOR_SUCCESS, height=8)
        bar.place(relwidth=pct / 100, relheight=1)

        # 网格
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

        cols = 2
        for i, (aid, icon, title, desc) in enumerate(ACHIEVEMENTS):
            r, c = divmod(i, cols)
            self._render_badge(inner, aid, icon, title, desc,
                               aid in unlocked, unlocked.get(aid, ""), r, c)
        for c in range(cols):
            inner.columnconfigure(c, weight=1)

    def _render_badge(self, parent, aid, icon, title, desc, got, ts, r, c):
        bg = "#ffffff" if got else "#f3f4f6"
        opacity_color = "#1f2937" if got else "#9ca3af"
        card = tk.Frame(parent, bg=bg, highlightthickness=1,
                        highlightbackground="#e5e7eb")
        card.grid(row=r, column=c, padx=8, pady=6, sticky="nsew", ipadx=4, ipady=4)
        row = tk.Frame(card, bg=bg)
        row.pack(fill="x", padx=12, pady=10)
        tk.Label(row, text=icon if got else "🔒",
                 font=("Segoe UI Emoji", 22), bg=bg).pack(side="left", padx=(0, 10))
        info = tk.Frame(row, bg=bg)
        info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=title, font=("Microsoft YaHei UI", 11, "bold"),
                 bg=bg, fg=opacity_color).pack(anchor="w")
        tk.Label(info, text=desc, font=("Microsoft YaHei UI", 9),
                 bg=bg, fg=COLOR_MUTED, wraplength=260,
                 justify="left").pack(anchor="w")
        if got and ts:
            tk.Label(info, text=f"获得于 {ts.split('T')[0]}",
                     font=("Microsoft YaHei UI", 8),
                     bg=bg, fg=COLOR_SUCCESS).pack(anchor="w")

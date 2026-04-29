"""猜 TA 选什么：基于已导入好友的恋爱默契题，预测对方答案。"""
import tkinter as tk
from tkinter import ttk, messagebox

from app import storage
from app.ui_common import (
    TestWindow, COLOR_CARD, COLOR_BG, COLOR_PRIMARY_DARK,
    COLOR_MUTED, COLOR_PINK, make_button, play_success,
)
from app.modules.love import QUESTIONS as LOVE_Q


class GuessMode(TestWindow):
    """要求好友也做过 love 测试（在他们导入的 payload 中带 love 结果）。
    但 love 的答案是双人比对，单边导出可能没记录。这里换思路：
    使用 mbti 题目子集 / love 题目，让你预测好友的选择。"""

    def __init__(self, parent, on_done=None):
        super().__init__(parent, "🤝 猜 TA 选什么", total_steps=0)
        self.geometry("780x600")
        self.on_done = on_done
        self.friend_name = None
        self.friend_payload = None
        self.start()

    def start(self):
        self.clear_body()
        friends = storage.get_friends()
        # 仅显示有 love 答题历史的好友（暂未存储原始答案，所以这里改用 mbti）
        eligible = {n: p for n, p in friends.items()
                    if "mbti" in p.get("results", {})}
        if not eligible:
            ttk.Label(self.body,
                      text="还没有完成过 MBTI 的好友。\n"
                           "让朋友导出他们的 MBTI 结果给你后再来玩。",
                      style="Sub.TLabel").pack(pady=30)
            return

        head = ttk.Frame(self.body, style="Card.TFrame")
        head.pack(fill="x", pady=(0, 10))
        head.configure(padding=16)
        tk.Label(head, text="🤝 猜猜 TA 是什么类型的人",
                 font=("Microsoft YaHei UI", 13, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        tk.Label(head,
                 text="选一位好友，回答 8 道题预测 TA 的 MBTI 类型，"
                      "看你有多懂 TA！",
                 font=("Microsoft YaHei UI", 10),
                 bg=COLOR_CARD, fg=COLOR_MUTED,
                 wraplength=700, justify="left").pack(anchor="w", pady=4)

        for name, payload in eligible.items():
            row = tk.Frame(self.body, bg=COLOR_CARD,
                           highlightthickness=1, highlightbackground="#e5e7eb")
            row.pack(fill="x", pady=4)
            inner = tk.Frame(row, bg=COLOR_CARD)
            inner.pack(fill="x", padx=14, pady=10)
            tk.Label(inner, text=f"👤 {name}",
                     font=("Microsoft YaHei UI", 12, "bold"),
                     bg=COLOR_CARD).pack(side="left")
            ttk.Button(inner, text="开始猜测",
                       style="Primary.TButton",
                       command=lambda n=name, p=payload: self.start_guess(n, p)
                       ).pack(side="right")

    def start_guess(self, name, payload):
        self.friend_name = name
        self.friend_payload = payload
        # 简化：随机抽 8 道 MBTI 题（同 mbti 测试题库）
        from app.modules.mbti import QUESTIONS as MBTI_Q
        import random
        # 取每个维度 2 题
        chunks = [MBTI_Q[i:i + 12] for i in range(0, 48, 12)]
        sample = []
        for ch in chunks:
            sample.extend(random.sample(ch, 2))
        self.questions = sample
        self.idx = 0
        self.guesses = []  # 我猜对方选的
        self.show_q()

    def show_q(self):
        self.clear_body()
        q, a, b = self.questions[self.idx]
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10)
        card.configure(padding=20)
        tk.Label(card,
                 text=f"猜 {self.friend_name} · 第 {self.idx+1}/{len(self.questions)} 题",
                 font=("Microsoft YaHei UI", 11),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w")
        tk.Label(card, text=q,
                 font=("Microsoft YaHei UI", 14, "bold"),
                 bg=COLOR_CARD, wraplength=680,
                 justify="left").pack(anchor="w", pady=(8, 16))
        make_button(card, f"A. {a[0]}",
                    lambda: self.choose(a[1])).pack(fill="x", pady=4)
        make_button(card, f"B. {b[0]}",
                    lambda: self.choose(b[1])).pack(fill="x", pady=4)

    def choose(self, dim):
        self.guesses.append(dim)
        self.idx += 1
        if self.idx >= len(self.questions):
            self.show_result()
        else:
            self.show_q()

    def show_result(self):
        # 根据我猜的答案推一个 MBTI
        from collections import Counter
        c = Counter(self.guesses)
        guessed = ("E" if c["E"] >= c["I"] else "I") + \
                  ("S" if c["S"] >= c["N"] else "N") + \
                  ("T" if c["T"] >= c["F"] else "F") + \
                  ("J" if c["J"] >= c["P"] else "P")
        actual = self.friend_payload.get("results", {}) \
                                    .get("mbti", {}).get("type", "")
        same = sum(1 for i in range(4) if guessed[i] == actual[i])
        score = round(same / 4 * 100)

        self.clear_body()
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10)
        card.configure(padding=24)
        tk.Label(card, text="🎯 猜测结果",
                 font=("Microsoft YaHei UI", 16, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        tk.Label(card, text=f"\n你猜 {self.friend_name} 是：{guessed}",
                 font=("Microsoft YaHei UI", 13),
                 bg=COLOR_CARD).pack(anchor="w")
        tk.Label(card, text=f"实际 TA 的类型：{actual}",
                 font=("Microsoft YaHei UI", 13),
                 bg=COLOR_CARD).pack(anchor="w")
        tk.Label(card, text=f"\n命中维度：{same} / 4",
                 font=("Microsoft YaHei UI", 14, "bold"),
                 bg=COLOR_CARD).pack(anchor="w")
        tk.Label(card, text=f"懂 TA 程度：{score}%",
                 font=("Microsoft YaHei UI", 36, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PINK).pack(anchor="w", pady=8)
        comment = ("简直心有灵犀！" if score == 100 else
                   "非常了解 TA～" if score >= 75 else
                   "有点了解，但还能更深" if score >= 50 else
                   "看起来你们还不够熟哦")
        tk.Label(card, text=comment,
                 font=("Microsoft YaHei UI", 13),
                 bg=COLOR_CARD).pack(anchor="w")
        if score >= 75:
            play_success()
        ttk.Button(card, text="再玩一次", style="Primary.TButton",
                   command=self.start).pack(anchor="w", pady=10)

"""每日一题：每天一道短问题，连续打卡养成习惯。"""
import datetime
import random
import tkinter as tk
from tkinter import ttk

from app import storage
from app.ui_common import (
    TestWindow, COLOR_CARD, COLOR_BG, COLOR_PRIMARY_DARK,
    COLOR_MUTED, COLOR_TEXT, COLOR_PRIMARY, COLOR_SUCCESS, play_success,
)

QUESTIONS = [
    "今天最让你开心的一件小事是？",
    "如果今天可以重来，你想改变什么？",
    "用一个词形容今天的自己。",
    "今天遇到的最有趣的人是谁？",
    "今天你最感谢谁？",
    "如果明天放假，你想做什么？",
    "今天学到的最有价值的事？",
    "今天最让你失望的一刻？",
    "今天哪件事你做得很棒？",
    "如果今晚能见一个人，你最想见谁？",
    "今天的天气让你想起了什么？",
    "今天你对自己说的最暖的一句话是？",
    "今天最让你感到被爱的瞬间？",
    "如果时间停在某一刻，你会选今天哪个瞬间？",
    "今天最让你期待的是什么？",
]


def today_str():
    return datetime.date.today().isoformat()


def get_today_question():
    """根据日期种子选取今日问题（每天固定）。"""
    seed = sum(ord(c) for c in today_str())
    random.seed(seed)
    return random.choice(QUESTIONS)


class DailyWindow(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "📅 每日一题", total_steps=0)
        self.geometry("680x520")
        self.on_done = on_done
        self.show()

    def show(self):
        self.clear_body()
        state = storage.get_daily_state()
        today = today_str()
        done_today = state.get("last_date") == today

        # 头部：连续打卡
        head = ttk.Frame(self.body, style="Card.TFrame")
        head.pack(fill="x", pady=(0, 10))
        head.configure(padding=18)
        tk.Label(head, text=f"🔥 连续打卡：{state.get('streak', 0)} 天",
                 font=("Microsoft YaHei UI", 14, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        tk.Label(head, text=f"今天：{today}",
                 font=("Microsoft YaHei UI", 10),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w")

        # 今日题目
        q_card = ttk.Frame(self.body, style="Card.TFrame")
        q_card.pack(fill="both", expand=True, pady=4)
        q_card.configure(padding=20)
        tk.Label(q_card, text="📝 今日问题",
                 font=("Microsoft YaHei UI", 11),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w")
        question = get_today_question()
        tk.Label(q_card, text=question,
                 font=("Microsoft YaHei UI", 14, "bold"),
                 bg=COLOR_CARD, fg=COLOR_TEXT,
                 wraplength=600, justify="left").pack(anchor="w", pady=10)

        if done_today:
            ans = next((h["answer"] for h in state.get("history", [])
                        if h["date"] == today), "")
            tk.Label(q_card, text="✅ 今天已经打卡了",
                     font=("Microsoft YaHei UI", 12, "bold"),
                     bg=COLOR_CARD, fg=COLOR_SUCCESS).pack(anchor="w", pady=8)
            tk.Label(q_card, text=f"你的答案：{ans}",
                     font=("Microsoft YaHei UI", 11),
                     bg=COLOR_CARD, fg=COLOR_TEXT,
                     wraplength=600, justify="left").pack(anchor="w")
        else:
            self.entry = tk.Text(q_card, height=4, wrap="word",
                                 font=("Microsoft YaHei UI", 11))
            self.entry.pack(fill="x", pady=8)
            ttk.Button(q_card, text="🔥 完成打卡",
                       style="Primary.TButton",
                       command=self.checkin).pack(anchor="w")

    def checkin(self):
        ans = self.entry.get("1.0", "end").strip()
        if not ans:
            return
        state = storage.get_daily_state()
        today = today_str()
        last = state.get("last_date", "")
        # 计算连续天数
        if last:
            last_date = datetime.date.fromisoformat(last)
            delta = (datetime.date.today() - last_date).days
            if delta == 1:
                state["streak"] = state.get("streak", 0) + 1
            elif delta == 0:
                pass  # 已打过卡，不变
            else:
                state["streak"] = 1
        else:
            state["streak"] = 1
        state["last_date"] = today
        hist = state.get("history", [])
        hist.append({"date": today, "answer": ans,
                     "question": get_today_question()})
        state["history"] = hist[-365:]
        storage.set_daily_state(state)
        play_success()
        # 解锁连续打卡成就
        if state["streak"] >= 3:
            storage.unlock_achievement("daily_3")
        if state["streak"] >= 7:
            storage.unlock_achievement("daily_7")
        self.show()

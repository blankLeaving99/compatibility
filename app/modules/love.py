"""恋爱默契大挑战 - 12题异步双人答题。
两人轮流在同一台设备上作答，比对答案得出默契度。"""
import tkinter as tk
from tkinter import ttk, simpledialog

from app import storage
from app.ui_common import TestWindow, make_button, COLOR_PINK

QUESTIONS = [
    ("理想的约会方式是？", ["浪漫烛光晚餐", "户外冒险", "宅家看电影", "逛街购物"]),
    ("吵架后谁先低头？", ["我", "对方", "看情况", "都不会"]),
    ("最重要的爱情品质？", ["忠诚", "幽默", "上进", "温柔"]),
    ("理想居住地？", ["大城市", "小镇", "海边", "山里"]),
    ("周末喜欢做什么？", ["睡到自然醒", "出去玩", "学习提升", "陪家人"]),
    ("纪念日重要吗？", ["非常重要", "一般", "不太在意", "看心情"]),
    ("理想孩子数量？", ["0个", "1个", "2个", "3个及以上"]),
    ("更看重对方的？", ["颜值", "性格", "事业", "三观"]),
    ("分手后还能做朋友吗？", ["可以", "不可以", "看情况", "陌生人"]),
    ("旅行喜欢？", ["跟团省心", "自由行", "穷游", "豪华游"]),
    ("赚钱与陪伴？", ["努力赚钱", "多陪我", "平衡", "看阶段"]),
    ("理想的求婚？", ["浪漫公开", "私密惊喜", "简单仪式", "无所谓形式"]),
]


class LoveTest(TestWindow):
    def __init__(self, parent, on_done=None):
        # 我们不直接用顶部进度条，因为流程分两人
        super().__init__(parent, "💕 恋爱默契大挑战", total_steps=0)
        self.on_done = on_done
        self.player_a_name = ""
        self.player_b_name = ""
        self.player_a_ans = []
        self.player_b_ans = []
        self.current = "A"
        self.idx = 0
        self.start()

    def start(self):
        self.clear_body()
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=28)
        ttk.Label(card, text="💕 恋爱默契大挑战", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(card, text="规则：两位玩家依次作答 12 道题目，对方作答时请勿偷看哦~",
                  style="Card.TLabel", wraplength=680).pack(anchor="w", pady=(6, 18))
        ttk.Label(card, text="玩家 A 昵称：", style="Card.TLabel").pack(anchor="w")
        self.entry_a = ttk.Entry(card, width=30, font=("Microsoft YaHei UI", 11))
        self.entry_a.pack(anchor="w", pady=(2, 12))
        self.entry_a.insert(0, "小明")
        ttk.Label(card, text="玩家 B 昵称：", style="Card.TLabel").pack(anchor="w")
        self.entry_b = ttk.Entry(card, width=30, font=("Microsoft YaHei UI", 11))
        self.entry_b.pack(anchor="w", pady=(2, 18))
        self.entry_b.insert(0, "小红")
        make_button(card, "开始挑战", self.begin_a).pack(anchor="w")

    def begin_a(self):
        self.player_a_name = self.entry_a.get().strip() or "玩家A"
        self.player_b_name = self.entry_b.get().strip() or "玩家B"
        self.current = "A"
        self.idx = 0
        self.show_handoff(f"请把屏幕交给 {self.player_a_name}", self.show_question)

    def show_handoff(self, msg, then):
        self.clear_body()
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=28)
        ttk.Label(card, text="📱 切换玩家", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(card, text=msg, style="Card.TLabel", wraplength=680).pack(anchor="w", pady=18)
        ttk.Label(card, text="另一位玩家请暂时回避，准备好后再点击下方按钮。",
                  style="Status.TLabel").pack(anchor="w", pady=(0, 18))
        make_button(card, "我准备好了", then).pack(anchor="w")

    def show_question(self):
        self.clear_body()
        q, opts = QUESTIONS[self.idx]
        name = self.player_a_name if self.current == "A" else self.player_b_name
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=24)
        ttk.Label(card, text=f"{name}  ·  第 {self.idx+1} / 12 题",
                  style="Status.TLabel").pack(anchor="w")
        ttk.Label(card, text=q, style="CardTitle.TLabel",
                  wraplength=680, justify="left").pack(anchor="w", pady=(8, 16))
        for i, opt in enumerate(opts):
            make_button(card, f"{chr(65+i)}. {opt}",
                        lambda i=i: self.choose(i)).pack(fill="x", pady=4)

    def choose(self, i):
        if self.current == "A":
            self.player_a_ans.append(i)
        else:
            self.player_b_ans.append(i)
        self.idx += 1
        if self.idx >= len(QUESTIONS):
            if self.current == "A":
                self.current = "B"
                self.idx = 0
                self.show_handoff(f"玩家 A 完成！请交给 {self.player_b_name}", self.show_question)
            else:
                self.show_result()
        else:
            self.show_question()

    def show_result(self):
        match = sum(1 for a, b in zip(self.player_a_ans, self.player_b_ans) if a == b)
        score = round(match / len(QUESTIONS) * 100)
        if score >= 80:
            comment = "天生一对！默契度爆表 💞"
        elif score >= 60:
            comment = "高度合拍，继续培养感情 💖"
        elif score >= 40:
            comment = "有戏！多沟通会更好 💗"
        else:
            comment = "差异很大，但互补也是吸引力哦 💔"
        result = {
            "a": self.player_a_name, "b": self.player_b_name,
            "score": score, "match": match, "comment": comment,
        }
        storage.set_result("love", result)
        storage.add_history("love", result)
        from app.modules.achievements import check_after_test, show_unlocked
        new = check_after_test("love", result)
        if new:
            self.after(800, lambda: show_unlocked(self, new))
        self.clear_body()
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=28)
        ttk.Label(card, text="💕 默契度结果", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(card, text=f"\n{self.player_a_name} ❤ {self.player_b_name}",
                  style="Card.TLabel").pack(anchor="w")
        big = tk.Label(card, text=f"{score}%", font=("Microsoft YaHei UI", 48, "bold"),
                       fg=COLOR_PINK, bg="#ffffff")
        big.pack(pady=10)
        ttk.Label(card, text=f"匹配题数：{match} / {len(QUESTIONS)}",
                  style="Card.TLabel").pack(anchor="w")
        ttk.Label(card, text=comment, style="CardTitle.TLabel").pack(anchor="w", pady=12)
        make_button(card, "完成", self.finish).pack(anchor="w", pady=10)

    def finish(self):
        if self.on_done:
            self.on_done()
        self.destroy()

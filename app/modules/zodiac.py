"""星座配对测试 - 12星座匹配。"""
import tkinter as tk
from tkinter import ttk

from app import storage
from app.ui_common import TestWindow, make_button

ZODIACS = [
    ("白羊座", "♈", (3, 21), (4, 19), "火"),
    ("金牛座", "♉", (4, 20), (5, 20), "土"),
    ("双子座", "♊", (5, 21), (6, 21), "风"),
    ("巨蟹座", "♋", (6, 22), (7, 22), "水"),
    ("狮子座", "♌", (7, 23), (8, 22), "火"),
    ("处女座", "♍", (8, 23), (9, 22), "土"),
    ("天秤座", "♎", (9, 23), (10, 23), "风"),
    ("天蝎座", "♏", (10, 24), (11, 22), "水"),
    ("射手座", "♐", (11, 23), (12, 21), "火"),
    ("摩羯座", "♑", (12, 22), (1, 19), "土"),
    ("水瓶座", "♒", (1, 20), (2, 18), "风"),
    ("双鱼座", "♓", (2, 19), (3, 20), "水"),
]

ELEMENT_SCORES = {
    ("火", "火"): 85, ("火", "风"): 95, ("火", "土"): 60, ("火", "水"): 55,
    ("风", "风"): 88, ("风", "土"): 65, ("风", "水"): 70,
    ("土", "土"): 90, ("土", "水"): 92,
    ("水", "水"): 86,
}


def get_zodiac(month, day):
    for name, sym, start, end, elem in ZODIACS:
        sm, sd = start
        em, ed = end
        if sm == em:
            if month == sm and sd <= day <= ed:
                return name, sym, elem
        else:
            if (month == sm and day >= sd) or (month == em and day <= ed):
                return name, sym, elem
    return ZODIACS[0][0], ZODIACS[0][1], ZODIACS[0][4]


def element_score(e1, e2):
    return ELEMENT_SCORES.get((e1, e2)) or ELEMENT_SCORES.get((e2, e1)) or 70


class ZodiacTest(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "⭐ 星座配对测试", total_steps=0)
        self.on_done = on_done
        self.start()

    def start(self):
        self.clear_body()
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=28)
        ttk.Label(card, text="⭐ 输入两人生日", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(card, text="支持格式：月/日，例如  3/21",
                  style="Status.TLabel").pack(anchor="w", pady=(4, 14))

        frm = ttk.Frame(card, style="Card.TFrame")
        frm.pack(anchor="w", pady=6)
        ttk.Label(frm, text="你的生日：", style="Card.TLabel").grid(row=0, column=0, sticky="w", pady=6)
        self.e1 = ttk.Entry(frm, width=14, font=("Microsoft YaHei UI", 11))
        self.e1.grid(row=0, column=1, padx=10)
        self.e1.insert(0, "3/21")
        ttk.Label(frm, text="对方生日：", style="Card.TLabel").grid(row=1, column=0, sticky="w", pady=6)
        self.e2 = ttk.Entry(frm, width=14, font=("Microsoft YaHei UI", 11))
        self.e2.grid(row=1, column=1, padx=10)
        self.e2.insert(0, "8/15")

        self.msg = ttk.Label(card, text="", style="Status.TLabel")
        self.msg.pack(anchor="w", pady=(8, 0))
        make_button(card, "开始匹配", self.compute).pack(anchor="w", pady=18)

    def parse(self, s):
        try:
            m, d = s.replace("-", "/").split("/")
            return int(m), int(d)
        except Exception:
            return None

    def compute(self):
        p1 = self.parse(self.e1.get().strip())
        p2 = self.parse(self.e2.get().strip())
        if not p1 or not p2:
            self.msg.config(text="格式错误，请输入如 3/21")
            return
        z1 = get_zodiac(*p1)
        z2 = get_zodiac(*p2)
        score = element_score(z1[2], z2[2])
        # 同星座微调
        if z1[0] == z2[0]:
            score = min(99, score + 3)
        if score >= 90:
            comment = "天作之合，星象完美契合 ✨"
        elif score >= 80:
            comment = "非常契合，能彼此理解和欣赏 🌟"
        elif score >= 70:
            comment = "适合发展，需要用心经营 💫"
        elif score >= 60:
            comment = "存在差异，但有成长空间 🌙"
        else:
            comment = "性格差异较大，需要更多包容 ☄"
        result = {"z1": z1[0], "z2": z2[0], "score": score, "comment": comment}
        storage.set_result("zodiac", result)
        storage.add_history("zodiac", result)
        from app.modules.achievements import check_after_test, show_unlocked
        new = check_after_test("zodiac", result)
        if new:
            self.after(800, lambda: show_unlocked(self, new))
        self.show_result(z1, z2, score, comment)

    def show_result(self, z1, z2, score, comment):
        self.clear_body()
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=28)
        ttk.Label(card, text="⭐ 配对结果", style="CardTitle.TLabel").pack(anchor="w")
        row = tk.Frame(card, bg="#ffffff")
        row.pack(pady=14)
        tk.Label(row, text=f"{z1[1]}\n{z1[0]}", font=("Microsoft YaHei UI", 22, "bold"),
                 fg="#7c3aed", bg="#ffffff").pack(side="left", padx=20)
        tk.Label(row, text="❤", font=("Microsoft YaHei UI", 28),
                 fg="#ec4899", bg="#ffffff").pack(side="left", padx=14)
        tk.Label(row, text=f"{z2[1]}\n{z2[0]}", font=("Microsoft YaHei UI", 22, "bold"),
                 fg="#7c3aed", bg="#ffffff").pack(side="left", padx=20)
        tk.Label(card, text=f"{score} 分", font=("Microsoft YaHei UI", 36, "bold"),
                 fg="#7c3aed", bg="#ffffff").pack()
        ttk.Label(card, text=comment, style="CardTitle.TLabel",
                  wraplength=680).pack(anchor="w", pady=8)
        ttk.Label(card,
                  text=f"元素配对：{z1[2]}元素 × {z2[2]}元素",
                  style="Card.TLabel").pack(anchor="w", pady=4)
        make_button(card, "完成", self.finish).pack(anchor="w", pady=14)

    def finish(self):
        if self.on_done:
            self.on_done()
        self.destroy()

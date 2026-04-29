"""口味匹配测试 - 10题美食人格。"""
import tkinter as tk
from tkinter import ttk

from app import storage
from app.ui_common import TestWindow, make_button

# 每题：(题目, [(选项, 维度)])，维度：辣SP, 甜SW, 咸SA, 鲜UM, 油GR, 清LT
QUESTIONS = [
    ("一份外卖，你最先点的是？", [("麻辣火锅", "SP"), ("甜品蛋糕", "SW"), ("烤肉串", "SA"), ("日式刺身", "UM")]),
    ("夏天最爱的解暑饮品？", [("冰镇酸梅汤", "LT"), ("珍珠奶茶", "SW"), ("冰镇啤酒", "SA"), ("鲜榨果汁", "LT")]),
    ("早餐你倾向于？", [("白粥小菜", "LT"), ("豆浆油条", "GR"), ("三明治+咖啡", "SA"), ("肉包子", "GR")]),
    ("聚餐选餐厅你会选？", [("川湘菜", "SP"), ("日料寿司", "UM"), ("烧烤啤酒", "SA"), ("甜品下午茶", "SW")]),
    ("做菜你最常用的调料？", [("辣椒花椒", "SP"), ("酱油蚝油", "UM"), ("盐和味精", "SA"), ("糖和醋", "SW")]),
    ("零食柜里最多的是？", [("辣条魔芋爽", "SP"), ("巧克力糖果", "SW"), ("薯片饼干", "GR"), ("坚果果干", "LT")]),
    ("点奶茶你常选？", [("超甜全糖", "SW"), ("半糖刚好", "SW"), ("无糖去冰", "LT"), ("加芝士奶盖", "GR")]),
    ("吃面你喜欢？", [("重庆小面辣", "SP"), ("日式拉面油", "GR"), ("阳春面清淡", "LT"), ("海鲜面鲜美", "UM")]),
    ("甜品你喜欢？", [("浓郁芝士蛋糕", "GR"), ("水果冰沙", "LT"), ("双皮奶布丁", "SW"), ("不太爱甜品", "SA")]),
    ("理想的一顿饭是？", [("麻辣过瘾", "SP"), ("精致鲜美", "UM"), ("家常下饭", "SA"), ("健康轻食", "LT")]),
]

PERSONALITY = {
    "SP": ("热辣型", "你性格热情奔放，喜欢刺激和冒险，是朋友圈的开心果。", "适合搭配清淡型口味的人。"),
    "SW": ("甜蜜型", "你温柔体贴，浪漫细腻，享受生活中的小确幸。", "适合搭配鲜美型，互补又有共鸣。"),
    "SA": ("咸香型", "你务实稳重，有家的味道，让人感到踏实。", "适合搭配油润型或甜蜜型。"),
    "UM": ("鲜美型", "你品味讲究，注重细节，是生活的鉴赏家。", "适合搭配甜蜜型或清淡型。"),
    "GR": ("油润型", "你随和包容，享受丰盛的生活，热爱美食。", "适合搭配清淡型平衡口味。"),
    "LT": ("清淡型", "你追求自然健康，简单纯粹，内心安宁。", "适合搭配热辣型或油润型。"),
}


class TasteTest(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "🍜 口味匹配测试", total_steps=len(QUESTIONS))
        self.on_done = on_done
        self.idx = 0
        self.scores = {"SP": 0, "SW": 0, "SA": 0, "UM": 0, "GR": 0, "LT": 0}
        self.show_question()

    def show_question(self):
        self.clear_body()
        self.update_progress(self.idx)
        q, opts = QUESTIONS[self.idx]
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=24)
        ttk.Label(card, text=f"第 {self.idx+1} / {len(QUESTIONS)} 题",
                  style="Status.TLabel").pack(anchor="w")
        ttk.Label(card, text=q, style="CardTitle.TLabel",
                  wraplength=680, justify="left").pack(anchor="w", pady=(8, 16))
        for i, (opt, dim) in enumerate(opts):
            make_button(card, f"{chr(65+i)}. {opt}",
                        lambda d=dim: self.choose(d)).pack(fill="x", pady=4)

    def choose(self, dim):
        self.scores[dim] += 1
        self.idx += 1
        if self.idx >= len(QUESTIONS):
            self.show_result()
        else:
            self.show_question()

    def show_result(self):
        top = max(self.scores, key=self.scores.get)
        name, desc, match = PERSONALITY[top]
        result = {"type": top, "name": name, "scores": self.scores}
        storage.set_result("taste", result)
        storage.add_history("taste", result)
        from app.modules.achievements import check_after_test, show_unlocked
        new = check_after_test("taste", result)
        if new:
            self.after(800, lambda: show_unlocked(self, new))
        self.clear_body()
        self.update_progress(len(QUESTIONS))
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=28)
        ttk.Label(card, text="🍜 你的美食人格", style="Status.TLabel").pack(anchor="w")
        ttk.Label(card, text=f"{name}", style="Title.TLabel").pack(anchor="w", pady=(6, 8))
        ttk.Label(card, text=desc, style="Card.TLabel",
                  wraplength=680, justify="left").pack(anchor="w", pady=4)
        ttk.Label(card, text=f"💞 {match}", style="Card.TLabel",
                  wraplength=680).pack(anchor="w", pady=8)
        ttk.Label(card,
                  text="维度分布：" + "  ".join(f"{k}{v}" for k, v in self.scores.items()),
                  style="Status.TLabel").pack(anchor="w", pady=10)
        make_button(card, "完成", self.finish).pack(anchor="w", pady=10)

    def finish(self):
        if self.on_done:
            self.on_done()
        self.destroy()

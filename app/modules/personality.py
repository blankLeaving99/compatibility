"""性格匹配综合分析：基于其他 4 个测试结果生成综合画像。"""
import tkinter as tk
from tkinter import ttk

from app import storage
from app.ui_common import TestWindow, make_button


REQUIRED = ["mbti", "love", "zodiac", "taste"]
LABELS = {
    "mbti": "MBTI 职业性格",
    "love": "恋爱默契",
    "zodiac": "星座配对",
    "taste": "口味人格",
}


class PersonalityMatch(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "🧠 性格匹配综合分析", total_steps=0)
        self.on_done = on_done
        self.show()

    def show(self):
        self.clear_body()
        data = storage.load()
        done = [k for k in REQUIRED if k in data]
        missing = [k for k in REQUIRED if k not in data]

        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10, padx=4)
        card.configure(padding=24)
        ttk.Label(card, text="📋 完成情况", style="CardTitle.TLabel").pack(anchor="w")

        for k in REQUIRED:
            row = tk.Frame(card, bg="#ffffff")
            row.pack(fill="x", pady=4)
            mark = "✅" if k in data else "⭕"
            tk.Label(row, text=mark, font=("Microsoft YaHei UI", 13),
                     bg="#ffffff").pack(side="left", padx=(0, 8))
            tk.Label(row, text=LABELS[k], font=("Microsoft YaHei UI", 11),
                     bg="#ffffff", fg="#1f2937").pack(side="left")
            if k in data:
                summary = self._summary(k, data[k])
                tk.Label(row, text=f"  ·  {summary}",
                         font=("Microsoft YaHei UI", 10),
                         bg="#ffffff", fg="#6b7280").pack(side="left")

        if missing:
            ttk.Label(card, text=f"\n还有 {len(missing)} 项未完成，全部完成后可生成综合分析。",
                      style="Status.TLabel").pack(anchor="w", pady=(10, 4))
            make_button(card, "返回", self.finish).pack(anchor="w", pady=12)
        else:
            ttk.Label(card, text="", style="Card.TLabel").pack()
            ttk.Label(card, text="🎉 全部测试已完成！", style="CardTitle.TLabel").pack(anchor="w", pady=(10, 6))
            ttk.Label(card, text=self._overall(data),
                      style="Card.TLabel", wraplength=680, justify="left").pack(anchor="w", pady=4)
            make_button(card, "完成", self.finish).pack(anchor="w", pady=12)

    def _summary(self, k, v):
        if k == "mbti":
            return f"{v.get('type')} {v.get('nick')}"
        if k == "love":
            return f"{v.get('score')}% 默契"
        if k == "zodiac":
            return f"{v.get('z1')}×{v.get('z2')} {v.get('score')}分"
        if k == "taste":
            return f"{v.get('name')}"
        return ""

    def _overall(self, data):
        mbti = data["mbti"].get("type", "")
        love = data["love"].get("score", 0)
        zodiac = data["zodiac"].get("score", 0)
        taste = data["taste"].get("name", "")
        avg = round((love + zodiac) / 2)
        if avg >= 80:
            level = "顶级契合"
        elif avg >= 65:
            level = "高度契合"
        elif avg >= 50:
            level = "中等契合"
        else:
            level = "差异互补"
        return (f"综合契合度：{avg} 分（{level}）\n\n"
                f"· 你是 MBTI 类型 {mbti}\n"
                f"· 恋爱默契得分 {love}%\n"
                f"· 星座配对得分 {zodiac}\n"
                f"· 美食人格 {taste}\n\n"
                f"建议：在沟通和生活习惯上保持开放心态，扬长避短，会让关系更长久。")

    def finish(self):
        if self.on_done:
            self.on_done()
        self.destroy()

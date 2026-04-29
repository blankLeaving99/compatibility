"""分享卡：生成精美 PNG 图片用于社交分享。需要 Pillow。"""
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from app import storage
from app.ui_common import (
    TestWindow, make_button, COLOR_CARD, COLOR_BG, COLOR_PRIMARY_DARK,
    COLOR_MUTED, play_success,
)

CARD_TYPES = [
    ("mbti", "🔬", "MBTI 性格", "#7c3aed", "#a78bfa"),
    ("love", "💕", "恋爱默契", "#ec4899", "#f472b6"),
    ("zodiac", "⭐", "星座配对", "#f59e0b", "#fbbf24"),
    ("taste", "🍜", "口味人格", "#10b981", "#34d399"),
]


def _render_card(test_key: str, data: dict, profile_name: str, save_path: str):
    """生成 800x1200 的分享卡 PNG。"""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 800, 1200

    # 找配置
    cfg = next((c for c in CARD_TYPES if c[0] == test_key), CARD_TYPES[0])
    _, icon, title, c1, c2 = cfg

    img = Image.new("RGB", (W, H), c1)

    # 渐变背景
    top = tuple(int(c1[i:i+2], 16) for i in (1, 3, 5))
    bot = tuple(int(c2[i:i+2], 16) for i in (1, 3, 5))
    for y in range(H):
        t = y / H
        r = int(top[0] * (1 - t) + bot[0] * t)
        g = int(top[1] * (1 - t) + bot[1] * t)
        b = int(top[2] * (1 - t) + bot[2] * t)
        ImageDraw.Draw(img).line([(0, y), (W, y)], fill=(r, g, b))

    draw = ImageDraw.Draw(img, "RGBA")

    # 字体（尝试系统中文字体）
    def font(size, bold=False):
        candidates = [
            "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/simsun.ttc",
        ]
        for p in candidates:
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    pass
        return ImageFont.load_default()

    # 内容卡片（白色圆角矩形）
    pad = 60
    card_box = (pad, 200, W - pad, H - 200)
    draw.rounded_rectangle(card_box, radius=30, fill=(255, 255, 255, 240))

    # 顶部 icon
    draw.text((W // 2, 80), icon, font=font(120), fill="white", anchor="mm")
    draw.text((W // 2, 165), title, font=font(36, bold=True), fill="white", anchor="mm")

    # 主内容
    cx = W // 2
    y = 280

    if test_key == "mbti":
        draw.text((cx, y), data.get("type", ""), font=font(120, bold=True),
                  fill=c1, anchor="mm")
        y += 130
        draw.text((cx, y), data.get("nick", ""), font=font(40, bold=True),
                  fill="#1f2937", anchor="mm")
        y += 80
        draw.text((cx, y), "推荐职业方向", font=font(20),
                  fill="#6b7280", anchor="mm")
        y += 36
        # 截断职业建议
        careers = (data.get("careers", "") or "")[:80]
        for line in _wrap(careers, 18):
            draw.text((cx, y), line, font=font(22),
                      fill="#1f2937", anchor="mm")
            y += 32
    elif test_key == "love":
        names = f"{data.get('a','')}  ❤  {data.get('b','')}"
        draw.text((cx, y), names, font=font(34, bold=True),
                  fill="#1f2937", anchor="mm")
        y += 100
        draw.text((cx, y), f"{data.get('score', 0)}%", font=font(160, bold=True),
                  fill=c1, anchor="mm")
        y += 180
        for line in _wrap(data.get("comment", ""), 16):
            draw.text((cx, y), line, font=font(26),
                      fill="#1f2937", anchor="mm")
            y += 38
    elif test_key == "zodiac":
        line = f"{data.get('z1','')}  ×  {data.get('z2','')}"
        draw.text((cx, y), line, font=font(40, bold=True),
                  fill="#1f2937", anchor="mm")
        y += 100
        draw.text((cx, y), f"{data.get('score', 0)} 分", font=font(120, bold=True),
                  fill=c1, anchor="mm")
        y += 140
        for line in _wrap(data.get("comment", ""), 16):
            draw.text((cx, y), line, font=font(24),
                      fill="#1f2937", anchor="mm")
            y += 36
    elif test_key == "taste":
        draw.text((cx, y), data.get("name", ""), font=font(72, bold=True),
                  fill=c1, anchor="mm")
        y += 120
        # 维度条
        scores = data.get("scores", {})
        if scores:
            for k, v in scores.items():
                draw.text((pad + 60, y), f"{k}", font=font(20, bold=True),
                          fill="#374151", anchor="lm")
                # 条形
                bw = 400
                draw.rectangle((pad + 130, y - 8, pad + 130 + bw, y + 8),
                               fill="#e5e7eb")
                fill_w = int(bw * min(1, v / 5))
                draw.rectangle((pad + 130, y - 8, pad + 130 + fill_w, y + 8),
                               fill=c1)
                y += 36

    # 底部署名
    draw.text((cx, H - 130),
              f"— {profile_name or '我'} —",
              font=font(22), fill="white", anchor="mm")
    draw.text((cx, H - 90), "性格测试套件 · PersonalityTestSuite",
              font=font(16), fill=(255, 255, 255, 200), anchor="mm")

    img.save(save_path, "PNG", quality=95)


def _wrap(text, n):
    """简单按字符数换行。"""
    if not text:
        return [""]
    return [text[i:i + n] for i in range(0, len(text), n)]


class ShareCardWindow(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "🎴 生成分享卡", total_steps=0)
        self.geometry("680x500")
        self.on_done = on_done
        self.show()

    def show(self):
        self.clear_body()
        my = storage.get_my_results()
        profile = storage.get_profile()
        if not my:
            ttk.Label(self.body, text="请先完成至少一项测试。",
                      style="Sub.TLabel").pack(pady=40)
            return

        head = ttk.Frame(self.body, style="Card.TFrame")
        head.pack(fill="x", pady=(0, 10))
        head.configure(padding=16)
        tk.Label(head, text="🎴 选择要导出的测试结果",
                 font=("Microsoft YaHei UI", 13, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        tk.Label(head, text="生成 800×1200 的精美 PNG，可直接发朋友圈/微信。",
                 font=("Microsoft YaHei UI", 10),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w", pady=(4, 0))

        for tk_key, icon, title, _, _ in CARD_TYPES:
            if tk_key not in my:
                continue
            row = tk.Frame(self.body, bg=COLOR_CARD, highlightthickness=1,
                           highlightbackground="#e5e7eb")
            row.pack(fill="x", pady=4)
            inner = tk.Frame(row, bg=COLOR_CARD)
            inner.pack(fill="x", padx=14, pady=10)
            tk.Label(inner, text=icon, font=("Segoe UI Emoji", 22),
                     bg=COLOR_CARD).pack(side="left")
            tk.Label(inner, text=title, font=("Microsoft YaHei UI", 12, "bold"),
                     bg=COLOR_CARD).pack(side="left", padx=10)
            ttk.Button(inner, text="导出 PNG", style="Primary.TButton",
                       command=lambda k=tk_key, t=title: self.export(k, t,
                       my, profile)).pack(side="right")

    def export(self, key, title, my, profile):
        try:
            from PIL import Image  # noqa
        except ImportError:
            messagebox.showerror("缺少依赖",
                                 "请先安装 Pillow：\npip install Pillow")
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="保存分享卡",
            defaultextension=".png",
            initialfile=f"{profile.get('name','我')}_{title}.png",
            filetypes=[("PNG 图片", "*.png")],
        )
        if not path:
            return
        try:
            _render_card(key, my[key], profile.get("name", "我"), path)
            play_success()
            messagebox.showinfo("成功", f"已保存到：\n{path}")
        except Exception as e:
            messagebox.showerror("失败", f"生成失败：{e}")

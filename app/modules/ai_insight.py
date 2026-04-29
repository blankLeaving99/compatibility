"""Claude AI 解读：把测试结果发给 Claude 生成定制化解读。"""
import json
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from app import storage
from app.ui_common import (
    TestWindow, COLOR_CARD, COLOR_BG, COLOR_PRIMARY_DARK,
    COLOR_MUTED, COLOR_TEXT, COLOR_PRIMARY,
)


def call_claude(api_key: str, model: str, prompt: str) -> str:
    """调用 Claude Messages API 并返回文本。"""
    import urllib.request
    import urllib.error
    body = json.dumps({
        "model": model,
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        parts = payload.get("content", [])
        return "\n".join(p.get("text", "") for p in parts if p.get("type") == "text")
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {e.code}: {msg}")
    except Exception as e:
        raise RuntimeError(str(e))


def build_prompt(my_results: dict, profile_name: str) -> str:
    parts = [f"我的昵称：{profile_name or '匿名'}", "我的测试结果："]
    if "mbti" in my_results:
        m = my_results["mbti"]
        parts.append(f"- MBTI 类型：{m.get('type','')}（{m.get('nick','')}）")
    if "love" in my_results:
        l = my_results["love"]
        parts.append(f"- 恋爱默契：与 {l.get('b','')} 默契度 {l.get('score',0)}%")
    if "zodiac" in my_results:
        z = my_results["zodiac"]
        parts.append(f"- 星座配对：{z.get('z1','')} × {z.get('z2','')} 得 {z.get('score',0)}分")
    if "taste" in my_results:
        t = my_results["taste"]
        parts.append(f"- 美食人格：{t.get('name','')}")
    parts.append("")
    parts.append("请你以朋友的口吻，写一段 200-400 字的定制化性格解读，"
                 "包含我的优点、可能的盲区、以及一条具体的成长建议。"
                 "用温暖但不肉麻的语气，避免空话套话。")
    return "\n".join(parts)


class AIInsightWindow(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "💬 Claude AI 解读", total_steps=0)
        self.geometry("760x600")
        self.on_done = on_done
        self.show()

    def show(self):
        self.clear_body()
        my = storage.get_my_results()
        settings = storage.get_settings()
        if not my:
            ttk.Label(self.body, text="请先完成至少一项测试。",
                      style="Sub.TLabel").pack(pady=20)
            return
        if not settings.get("claude_api_key"):
            ttk.Label(self.body,
                      text="请先在「设置」中填入 Claude API Key。\n"
                           "获取地址：https://console.anthropic.com/",
                      style="Sub.TLabel").pack(pady=20)
            return

        head = ttk.Frame(self.body, style="Card.TFrame")
        head.pack(fill="x", pady=(0, 10))
        head.configure(padding=16)
        tk.Label(head, text="💬 让 AI 给你写一份专属解读",
                 font=("Microsoft YaHei UI", 13, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        tk.Label(head, text=f"使用模型：{settings.get('claude_model','')}",
                 font=("Microsoft YaHei UI", 9),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w")

        self.btn = ttk.Button(self.body, text="✨ 开始生成解读",
                              style="Primary.TButton", command=self.generate)
        self.btn.pack(pady=8)

        self.text = tk.Text(self.body, wrap="word",
                            font=("Microsoft YaHei UI", 11),
                            bg=COLOR_CARD, fg=COLOR_TEXT,
                            relief="flat", padx=14, pady=12)
        self.text.pack(fill="both", expand=True, pady=(8, 0))
        self.text.insert("1.0", "（点击上方按钮开始）")
        self.text.configure(state="disabled")

    def generate(self):
        my = storage.get_my_results()
        profile = storage.get_profile()
        settings = storage.get_settings()
        prompt = build_prompt(my, profile.get("name", ""))

        self.btn.configure(state="disabled", text="生成中…请稍候")
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", "🤔 AI 正在思考你的性格画像…\n")
        self.text.configure(state="disabled")

        def worker():
            try:
                result = call_claude(settings["claude_api_key"],
                                     settings["claude_model"], prompt)
            except Exception as e:
                result = f"⚠️ 调用失败：{e}"
            self.after(0, lambda: self._show_result(result))

        threading.Thread(target=worker, daemon=True).start()

    def _show_result(self, result):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", result)
        self.text.configure(state="disabled")
        self.btn.configure(state="normal", text="✨ 重新生成")

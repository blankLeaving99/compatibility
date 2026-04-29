"""设置面板：主题、音效、字号、Claude API、数据路径。"""
import json
import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from app import storage, theme
from app.ui_common import (
    TestWindow, COLOR_CARD, COLOR_BG, COLOR_PRIMARY_DARK,
    COLOR_MUTED, COLOR_TEXT, COLOR_BORDER,
)


class SettingsWindow(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "⚙️ 设置", total_steps=0)
        # 覆盖父类的不可调整设置
        self.resizable(True, True)
        self.geometry("720x680")
        self.minsize(680, 540)
        self.on_done = on_done
        self._build()

    def _build(self):
        self.clear_body()
        s = storage.get_settings()

        # ===== 底部固定按钮区（先 pack 以锁定位置） =====
        bottom = tk.Frame(self.body, bg=COLOR_BG)
        bottom.pack(side="bottom", fill="x", pady=(10, 4))
        ttk.Button(bottom, text="💾 保存设置",
                   style="Primary.TButton",
                   command=self.save).pack(side="right", padx=4)
        ttk.Button(bottom, text="🔄 保存并重启应用",
                   style="Primary.TButton",
                   command=self.save_and_restart).pack(side="right", padx=4)

        # ===== 可滚动主体 =====
        outer = tk.Frame(self.body, bg=COLOR_BG)
        outer.pack(side="top", fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=COLOR_BG, highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas, bg=COLOR_BG)
        body.bind("<Configure>",
                  lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=body, anchor="nw", width=660)
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        canvas.bind("<Enter>",
                    lambda e: canvas.bind_all("<MouseWheel>",
                        lambda ev: canvas.yview_scroll(int(-ev.delta / 120), "units")))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        self._scroll_body = body

        # 主题
        self._section("🎨 外观主题")
        self.theme_var = tk.StringVar(value=s.get("theme", "light"))
        themes = [(k, v["name"]) for k, v in theme.THEMES.items()]
        row = tk.Frame(body, bg=COLOR_BG)
        row.pack(fill="x", pady=4)
        for tid, tname in themes:
            ttk.Radiobutton(row, text=tname, variable=self.theme_var,
                            value=tid).pack(side="left", padx=8)
        tk.Label(body, text="（主题与字号需重启应用后生效，点击下方「保存并重启」即可）",
                 font=("Microsoft YaHei UI", 9),
                 bg=COLOR_BG, fg=COLOR_MUTED, wraplength=620,
                 justify="left").pack(anchor="w", padx=12)

        body = self._scroll_body

        # 音效
        self._section("🔊 音效")
        self.sound_var = tk.BooleanVar(value=s.get("sound", True))
        ttk.Checkbutton(body, text="按钮点击与解锁成就时播放系统提示音",
                        variable=self.sound_var).pack(anchor="w", padx=4, pady=4)

        # 字号缩放
        self._section("🔤 字体大小")
        self.font_var = tk.DoubleVar(value=float(s.get("font_scale", 1.0)))
        scale_row = tk.Frame(body, bg=COLOR_BG)
        scale_row.pack(fill="x", pady=4)
        tk.Label(scale_row, text="缩放：",
                 font=("Microsoft YaHei UI", 11),
                 bg=COLOR_BG).pack(side="left")
        ttk.Scale(scale_row, from_=0.8, to=1.5, orient="horizontal",
                  variable=self.font_var, length=300).pack(side="left", padx=10)
        self.scale_lbl = tk.Label(scale_row, text=f"{self.font_var.get():.2f}x",
                                  font=("Microsoft YaHei UI", 10),
                                  bg=COLOR_BG, fg=COLOR_MUTED)
        self.scale_lbl.pack(side="left")
        self.font_var.trace_add("write",
            lambda *_: self.scale_lbl.config(text=f"{self.font_var.get():.2f}x"))

        # Claude API
        self._section("💬 Claude AI")
        tk.Label(body, text="API Key：",
                 font=("Microsoft YaHei UI", 11),
                 bg=COLOR_BG).pack(anchor="w", padx=4)
        self.api_var = tk.StringVar(value=s.get("claude_api_key", ""))
        api_entry = ttk.Entry(body, textvariable=self.api_var,
                              show="•", width=60,
                              font=("Consolas", 10))
        api_entry.pack(fill="x", padx=4, pady=4)
        tk.Label(body, text="模型：",
                 font=("Microsoft YaHei UI", 11),
                 bg=COLOR_BG).pack(anchor="w", padx=4, pady=(6, 0))
        self.model_var = tk.StringVar(value=s.get("claude_model",
                                                   "claude-3-5-sonnet-20241022"))
        ttk.Combobox(body, textvariable=self.model_var,
                     values=["claude-3-5-sonnet-20241022",
                             "claude-3-5-haiku-20241022",
                             "claude-3-opus-20240229"],
                     state="readonly", width=40).pack(anchor="w", padx=4, pady=4)
        tk.Label(body,
                 text="API Key 仅保存在本地，从不上传。获取：console.anthropic.com",
                 font=("Microsoft YaHei UI", 9),
                 bg=COLOR_BG, fg=COLOR_MUTED).pack(anchor="w", padx=4)

        # 数据存储路径
        self._section("� 数据存储位置")
        path = str(storage.DATA_FILE)
        path_frame = tk.Frame(body, bg=COLOR_CARD,
                              highlightthickness=1, highlightbackground=COLOR_BORDER)
        path_frame.pack(fill="x", padx=4, pady=4)
        path_inner = tk.Frame(path_frame, bg=COLOR_CARD)
        path_inner.pack(fill="x", padx=12, pady=10)
        tk.Label(path_inner, text="📄 数据文件：",
                 font=("Microsoft YaHei UI", 10, "bold"),
                 bg=COLOR_CARD).pack(anchor="w")
        path_entry = tk.Entry(path_inner, font=("Consolas", 9),
                              relief="flat", bg="#f3f4f6")
        path_entry.insert(0, path)
        path_entry.configure(state="readonly")
        path_entry.pack(fill="x", pady=(4, 6))
        btn_row = tk.Frame(path_inner, bg=COLOR_CARD)
        btn_row.pack(fill="x")
        ttk.Button(btn_row, text="� 打开所在文件夹",
                   style="Ghost.TButton",
                   command=self.open_data_folder).pack(side="left", padx=2)
        ttk.Button(btn_row, text="� 复制路径",
                   style="Ghost.TButton",
                   command=lambda p=path: self._copy_to_clipboard(p)
                   ).pack(side="left", padx=2)

        # 数据备份
        self._section("💾 数据备份与恢复")
        bk_row = tk.Frame(body, bg=COLOR_BG)
        bk_row.pack(fill="x", pady=4)
        ttk.Button(bk_row, text="� 备份全部数据",
                   style="Ghost.TButton",
                   command=self.backup).pack(side="left", padx=4)
        ttk.Button(bk_row, text="📥 从备份恢复",
                   style="Ghost.TButton",
                   command=self.restore).pack(side="left", padx=4)

    def _section(self, title):
        tk.Label(self._scroll_body, text=title,
                 font=("Microsoft YaHei UI", 12, "bold"),
                 bg=COLOR_BG, fg=COLOR_PRIMARY_DARK).pack(anchor="w",
                                                          pady=(12, 4))

    def _copy_to_clipboard(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("已复制", "路径已复制到剪贴板")

    def open_data_folder(self):
        path = str(storage.APP_DIR)
        try:
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("失败", f"无法打开：{e}\n手动路径：{path}")

    def save_and_restart(self):
        self._save_only(silent=True)
        # 重启应用
        try:
            python = sys.executable
            args = [python] + sys.argv
            subprocess.Popen(args, close_fds=True)
            self.master.destroy()
        except Exception as e:
            messagebox.showerror("重启失败", str(e))

    def _save_only(self, silent=False):
        storage.update_setting("theme", self.theme_var.get())
        storage.update_setting("sound", self.sound_var.get())
        storage.update_setting("font_scale", round(self.font_var.get(), 2))
        storage.update_setting("claude_api_key", self.api_var.get().strip())
        storage.update_setting("claude_model", self.model_var.get())
        if self.theme_var.get() == "dark":
            storage.unlock_achievement("dark_mode")

    def save(self):
        old = storage.get_settings()
        self._save_only()
        msg = "设置已保存"
        theme_changed = self.theme_var.get() != old.get("theme", "light")
        font_changed = round(self.font_var.get(), 2) != round(
            float(old.get("font_scale", 1.0)), 2)
        if theme_changed or font_changed:
            msg += "\n\n主题或字号变化需重启应用后生效。\n"
            msg += "请点击「🔄 保存并重启应用」按钮。"
        messagebox.showinfo("提示", msg)
        if self.on_done:
            self.on_done()
        self.destroy()

    def backup(self):
        path = filedialog.asksaveasfilename(
            parent=self, title="备份完整数据",
            defaultextension=".json",
            initialfile="personality_suite_backup.json",
            filetypes=[("JSON 文件", "*.json")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(storage.full_backup(), f, ensure_ascii=False, indent=2)
            messagebox.showinfo("成功", f"已备份到：\n{path}")
        except Exception as e:
            messagebox.showerror("失败", str(e))

    def restore(self):
        path = filedialog.askopenfilename(
            parent=self, title="选择备份文件",
            filetypes=[("JSON 文件", "*.json")],
        )
        if not path:
            return
        if not messagebox.askyesno("确认",
                                    "恢复备份将覆盖当前所有数据，确定继续吗？"):
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            storage.full_restore(data)
            messagebox.showinfo("成功", "已恢复，请重启应用以确保完全生效。")
        except Exception as e:
            messagebox.showerror("失败", str(e))

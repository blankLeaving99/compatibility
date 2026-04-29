"""二维码分享：把测试结果编码成 QR，朋友扫码导入。"""
import json
import base64
import zlib
import os
import sys
import subprocess
import threading
import tempfile
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from app import storage
from app.ui_common import (
    TestWindow, COLOR_CARD, COLOR_BG, COLOR_PRIMARY_DARK,
    COLOR_MUTED, play_success,
)


def _encode(payload: dict) -> str:
    """压缩 + base64 编码以缩短二维码长度。"""
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    z = zlib.compress(raw, 9)
    return "PTS1:" + base64.urlsafe_b64encode(z).decode("ascii")


def _decode(text: str) -> dict:
    if not text.startswith("PTS1:"):
        raise ValueError("不是有效的分享码")
    z = base64.urlsafe_b64decode(text[5:].encode("ascii"))
    raw = zlib.decompress(z)
    return json.loads(raw.decode("utf-8"))


class QRShareWindow(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "📱 二维码分享", total_steps=0)
        self.geometry("680x600")
        self.on_done = on_done
        self._photo = None
        self.show()

    def show(self):
        self.clear_body()
        my = storage.get_my_results()
        profile = storage.get_profile()
        if not my:
            ttk.Label(self.body, text="请先完成至少一项测试。",
                      style="Sub.TLabel").pack(pady=20)
            return

        head = ttk.Frame(self.body, style="Card.TFrame")
        head.pack(fill="x", pady=(0, 10))
        head.configure(padding=16)
        tk.Label(head, text="📱 我的分享码",
                 font=("Microsoft YaHei UI", 13, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        tk.Label(head, text="朋友用本应用「扫码导入」即可添加你为好友。",
                 font=("Microsoft YaHei UI", 10),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w", pady=(4, 0))

        try:
            import qrcode  # noqa
        except ImportError:
            box = ttk.Frame(self.body, style="Card.TFrame")
            box.pack(fill="x", pady=20)
            box.configure(padding=18)
            tk.Label(box, text="📦 缺少依赖库",
                     font=("Microsoft YaHei UI", 13, "bold"),
                     bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
            tk.Label(box,
                     text="二维码功能需要 qrcode 和 Pillow 两个 Python 库。\n"
                          "你可以点击下方按钮自动安装，或在终端手动执行：\n"
                          "    pip install qrcode pillow",
                     font=("Microsoft YaHei UI", 10),
                     bg=COLOR_CARD, fg=COLOR_MUTED, justify="left",
                     wraplength=600).pack(anchor="w", pady=(8, 12))
            self.install_btn = ttk.Button(
                box, text="📦 一键安装依赖", style="Primary.TButton",
                command=self._install_deps)
            self.install_btn.pack(anchor="w")
            self.install_log = tk.Label(box, text="",
                                        font=("Consolas", 9),
                                        bg=COLOR_CARD, fg=COLOR_MUTED,
                                        wraplength=600, justify="left")
            self.install_log.pack(anchor="w", pady=(8, 0))
            return

        payload = storage.export_payload()
        code = _encode(payload)

        try:
            qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L,
                               box_size=8, border=2)
            qr.add_data(code)
            qr.make(fit=True)
            img = qr.make_image(fill_color="#1f2937", back_color="white")
            tmp = os.path.join(tempfile.gettempdir(), "_pts_qr.png")
            img.save(tmp)

            try:
                from PIL import Image, ImageTk
                pil = Image.open(tmp)
                pil.thumbnail((360, 360))
                self._photo = ImageTk.PhotoImage(pil)
                tk.Label(self.body, image=self._photo,
                         bg=COLOR_BG).pack(pady=8)
            except Exception:
                tk.Label(self.body, text=f"二维码已保存到：{tmp}",
                         bg=COLOR_BG).pack(pady=8)
        except Exception as e:
            ttk.Label(self.body, text=f"生成失败：{e}",
                      style="Sub.TLabel").pack(pady=20)
            return

        # 操作区
        row = tk.Frame(self.body, bg=COLOR_BG)
        row.pack(pady=8)
        ttk.Button(row, text="📥 扫码导入（粘贴文本）",
                   style="Primary.TButton",
                   command=self.import_text).pack(side="left", padx=6)
        ttk.Button(row, text="💾 保存二维码图片",
                   style="Ghost.TButton",
                   command=lambda: self.save_qr(tmp)).pack(side="left", padx=6)

        # 显示分享文本
        tk.Label(self.body, text="分享码（可直接复制给朋友）：",
                 font=("Microsoft YaHei UI", 10),
                 bg=COLOR_BG, fg=COLOR_MUTED).pack(anchor="w", padx=12, pady=(8, 2))
        text_box = tk.Text(self.body, height=4, wrap="char",
                           font=("Consolas", 9))
        text_box.pack(fill="x", padx=12)
        text_box.insert("1.0", code)
        text_box.configure(state="disabled")

    def _vendor_dir(self):
        """返回项目同级 vendor 目录路径。"""
        if getattr(sys, "frozen", False):
            base = os.path.dirname(os.path.abspath(sys.executable))
        else:
            # main.py 所在目录 = 项目根
            base = os.path.dirname(os.path.abspath(sys.argv[0]))
            if not base:
                base = os.getcwd()
        return os.path.join(base, "vendor")

    def _install_deps(self):
        self.install_btn.configure(state="disabled", text="⏳ 安装中…请稍候")
        vendor = self._vendor_dir()
        self.install_log.config(
            text=f"正在 pip install --target={vendor} qrcode pillow …\n"
                 "（库会装到本项目目录，不会污染系统 Python）")

        def worker():
            try:
                os.makedirs(vendor, exist_ok=True)
                proc = subprocess.run(
                    [sys.executable, "-m", "pip", "install",
                     "--target", vendor,
                     "--upgrade",
                     "qrcode", "pillow"],
                    capture_output=True, text=True, timeout=300,
                )
                ok = proc.returncode == 0
                output = (proc.stdout or "") + (proc.stderr or "")
                self.after(0, lambda: self._install_done(ok, output, vendor))
            except Exception as e:
                self.after(0, lambda err=e: self._install_done(False, str(err), vendor))

        threading.Thread(target=worker, daemon=True).start()

    def _install_done(self, ok, output, vendor):
        if ok:
            # 把 vendor 加入 sys.path 后立即可用，无需重启
            if vendor not in sys.path:
                sys.path.insert(0, vendor)
            self.install_log.config(
                text=f"✅ 安装成功！已装到：{vendor}\n正在重新加载页面…",
                fg="#10b981")
            self.after(800, self.show)
        else:
            self.install_btn.configure(state="normal",
                                       text="📦 重试安装")
            tail = output[-500:] if len(output) > 500 else output
            self.install_log.config(text=f"❌ 安装失败：\n{tail}",
                                     fg="#ef4444")

    def import_text(self):
        win = tk.Toplevel(self)
        win.title("📥 导入分享码")
        win.geometry("520x300")
        win.configure(bg=COLOR_BG)
        win.transient(self)
        win.grab_set()
        tk.Label(win, text="把朋友的分享码（PTS1:...）粘贴到这里：",
                 font=("Microsoft YaHei UI", 11),
                 bg=COLOR_BG).pack(anchor="w", padx=16, pady=(16, 6))
        text = tk.Text(win, height=10, wrap="char",
                       font=("Consolas", 10))
        text.pack(fill="both", expand=True, padx=16)

        def do_import():
            code = text.get("1.0", "end").strip()
            try:
                payload = _decode(code)
                if payload.get("app") != "PersonalityTestSuite":
                    raise ValueError("不是本应用的数据")
                name = payload.get("profile", {}).get("name", "").strip() or "好友"
                friends = storage.get_friends()
                if name in friends and not messagebox.askyesno(
                        "已存在", f"已有「{name}」，是否覆盖？", parent=win):
                    return
                storage.add_friend(name, payload)
                play_success()
                messagebox.showinfo("成功", f"已添加好友：{name}", parent=win)
                win.destroy()
            except Exception as e:
                messagebox.showerror("失败", f"解析失败：{e}", parent=win)

        ttk.Button(win, text="确认导入", style="Primary.TButton",
                   command=do_import).pack(pady=10)

    def save_qr(self, src):
        path = filedialog.asksaveasfilename(
            parent=self,
            title="保存二维码",
            defaultextension=".png",
            filetypes=[("PNG 图片", "*.png")],
        )
        if not path:
            return
        try:
            import shutil
            shutil.copy(src, path)
            messagebox.showinfo("成功", f"已保存：\n{path}")
        except Exception as e:
            messagebox.showerror("失败", str(e))

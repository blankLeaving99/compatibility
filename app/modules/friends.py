"""好友管理：导出/导入结果 + 与好友对比。"""
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

from app import storage
from app.ui_common import (
    TestWindow, make_button,
    COLOR_CARD, COLOR_PRIMARY, COLOR_PRIMARY_DARK,
    COLOR_MUTED, COLOR_SUCCESS, COLOR_PINK, COLOR_BG,
)
from app.modules.zodiac import ELEMENT_SCORES, element_score


# ====== MBTI 兼容度（简化矩阵：基于经典配对理论）======
MBTI_PAIRS = {
    # 双方互为「天作之合」
    "INFJ-ENTP": 95, "INFJ-ENFP": 92,
    "INTJ-ENFP": 95, "INTJ-ENTP": 90,
    "INFP-ENFJ": 95, "INFP-ENTJ": 88,
    "INTP-ENTJ": 92, "INTP-ENFJ": 85,
    "ISFJ-ESFP": 88, "ISFJ-ESTP": 85,
    "ISTJ-ESFP": 82, "ISTJ-ESTP": 85,
    "ISFP-ESFJ": 88, "ISFP-ESTJ": 82,
    "ISTP-ESFJ": 80, "ISTP-ESTJ": 85,
}


def mbti_compat(t1: str, t2: str) -> int:
    if not t1 or not t2:
        return 0
    if t1 == t2:
        return 78
    a, b = sorted([t1, t2])
    score = MBTI_PAIRS.get(f"{a}-{b}")
    if score:
        return score
    # 共享维度数评估
    same = sum(1 for i in range(4) if t1[i] == t2[i])
    return 50 + same * 8  # 50~82


# ====== 口味兼容（基于互补/相似维度）======
TASTE_COMPAT = {
    "SP-LT": 90, "SW-UM": 88, "SA-GR": 80, "GR-LT": 85,
    "SP-SW": 70, "UM-LT": 82, "SA-UM": 78, "SP-GR": 75,
    "SW-LT": 80, "SP-UM": 72, "SP-SA": 76, "SW-GR": 82,
    "SW-SA": 68, "UM-GR": 78, "SA-LT": 70,
}


def taste_compat(t1: str, t2: str) -> int:
    if not t1 or not t2:
        return 0
    if t1 == t2:
        return 80
    a, b = sorted([t1, t2])
    return TASTE_COMPAT.get(f"{a}-{b}", 70)


class FriendsManager(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "👥 好友管理", total_steps=0)
        self.on_done = on_done
        self.geometry("820x620")
        self.show_main()

    def show_main(self):
        self.clear_body()
        profile = storage.get_profile()
        my_name = profile.get("name", "")

        # 个人档案区
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="x", pady=(4, 10))
        card.configure(padding=18)
        tk.Label(card, text="🪪 我的档案", font=("Microsoft YaHei UI", 13, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK).pack(anchor="w")
        row = tk.Frame(card, bg=COLOR_CARD)
        row.pack(fill="x", pady=(8, 0))
        tk.Label(row, text="昵称：", font=("Microsoft YaHei UI", 11),
                 bg=COLOR_CARD).pack(side="left")
        self.name_entry = ttk.Entry(row, width=20, font=("Microsoft YaHei UI", 11))
        self.name_entry.pack(side="left", padx=8)
        self.name_entry.insert(0, my_name)
        ttk.Button(row, text="保存昵称", style="Ghost.TButton",
                   command=self.save_profile).pack(side="left", padx=4)
        ttk.Button(row, text="📤 导出我的结果", style="Primary.TButton",
                   command=self.export_results).pack(side="right")

        # 好友列表
        card2 = ttk.Frame(self.body, style="Card.TFrame")
        card2.pack(fill="both", expand=True, pady=4)
        card2.configure(padding=18)
        head = tk.Frame(card2, bg=COLOR_CARD)
        head.pack(fill="x")
        friends = storage.get_friends()
        self.friends_title = tk.Label(head,
                 text=f"👥 我的好友（{len(friends)}）",
                 font=("Microsoft YaHei UI", 13, "bold"),
                 bg=COLOR_CARD, fg=COLOR_PRIMARY_DARK)
        self.friends_title.pack(side="left")
        ttk.Button(head, text="📥 添加好友（导入文件）",
                   style="Primary.TButton",
                   command=self.import_friend).pack(side="right")
        ttk.Button(head, text="🏆 契合度排行榜",
                   style="Ghost.TButton",
                   command=self.show_ranking).pack(side="right", padx=6)

        # 搜索 + 排序
        toolbar = tk.Frame(card2, bg=COLOR_CARD)
        toolbar.pack(fill="x", pady=(10, 4))
        tk.Label(toolbar, text="🔍", font=("Segoe UI Emoji", 12),
                 bg=COLOR_CARD).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_list())
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var,
                                 width=30, font=("Microsoft YaHei UI", 11))
        search_entry.pack(side="left", padx=6)
        # 占位符提示
        tk.Label(toolbar, text="按昵称 / MBTI / 星座 / 口味搜索",
                 font=("Microsoft YaHei UI", 9),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(side="left", padx=4)

        tk.Label(toolbar, text="排序：", font=("Microsoft YaHei UI", 10),
                 bg=COLOR_CARD, fg=COLOR_MUTED).pack(side="left", padx=(16, 2))
        self.sort_var = tk.StringVar(value="添加顺序")
        sort_box = ttk.Combobox(toolbar, textvariable=self.sort_var,
                                values=["添加顺序", "昵称 A→Z", "昵称 Z→A"],
                                state="readonly", width=12,
                                font=("Microsoft YaHei UI", 10))
        sort_box.pack(side="left")
        sort_box.bind("<<ComboboxSelected>>", lambda *_: self._refresh_list())

        # 滚动列表容器
        list_outer = tk.Frame(card2, bg=COLOR_CARD)
        list_outer.pack(fill="both", expand=True, pady=(8, 0))
        self.list_canvas = tk.Canvas(list_outer, bg=COLOR_CARD,
                                     highlightthickness=0, height=300)
        sb = ttk.Scrollbar(list_outer, orient="vertical",
                           command=self.list_canvas.yview)
        self.list_frame = tk.Frame(self.list_canvas, bg=COLOR_CARD)
        self.list_frame.bind("<Configure>",
                             lambda e: self.list_canvas.configure(
                                 scrollregion=self.list_canvas.bbox("all")))
        self.list_canvas.create_window((0, 0), window=self.list_frame,
                                       anchor="nw", width=680)
        self.list_canvas.configure(yscrollcommand=sb.set)
        self.list_canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        # 鼠标进入时绑定滚轮，离开时解绑（避免影响其他窗口）
        def _on_wheel(e):
            self.list_canvas.yview_scroll(int(-e.delta / 120), "units")
        self.list_canvas.bind("<Enter>",
                              lambda e: self.list_canvas.bind_all("<MouseWheel>", _on_wheel))
        self.list_canvas.bind("<Leave>",
                              lambda e: self.list_canvas.unbind_all("<MouseWheel>"))

        self._refresh_list()

    def _refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        friends = storage.get_friends()
        self.friends_title.config(text=f"👥 我的好友（{len(friends)}）")

        kw = (self.search_var.get() if hasattr(self, "search_var") else "").strip().lower()
        items = list(friends.items())
        # 过滤
        if kw:
            def matches(name, payload):
                if kw in name.lower():
                    return True
                r = payload.get("results", {})
                hay = " ".join([
                    str(r.get("mbti", {}).get("type", "")),
                    str(r.get("mbti", {}).get("nick", "")),
                    str(r.get("zodiac", {}).get("z1", "")),
                    str(r.get("zodiac", {}).get("z2", "")),
                    str(r.get("taste", {}).get("name", "")),
                ]).lower()
                return kw in hay
            items = [(n, p) for n, p in items if matches(n, p)]
        # 排序
        sort = getattr(self, "sort_var", None)
        if sort:
            mode = sort.get()
            if mode == "昵称 A→Z":
                items.sort(key=lambda x: x[0].lower())
            elif mode == "昵称 Z→A":
                items.sort(key=lambda x: x[0].lower(), reverse=True)

        if not friends:
            tk.Label(self.list_frame,
                     text="还没有好友数据。\n让朋友完成测试后导出 .json 文件，"
                          "你再点「添加好友」导入即可。",
                     font=("Microsoft YaHei UI", 10),
                     bg=COLOR_CARD, fg=COLOR_MUTED,
                     wraplength=640, justify="left").pack(anchor="w", pady=10)
        elif not items:
            tk.Label(self.list_frame,
                     text=f"未找到匹配「{kw}」的好友",
                     font=("Microsoft YaHei UI", 10),
                     bg=COLOR_CARD, fg=COLOR_MUTED).pack(anchor="w", pady=10)
        else:
            for fname, payload in items:
                self._render_friend_row(self.list_frame, fname, payload)

    def _render_friend_row(self, parent, name, payload):
        row = tk.Frame(parent, bg="#f9fafb", highlightthickness=1,
                       highlightbackground="#e5e7eb")
        row.pack(fill="x", pady=4)
        inner = tk.Frame(row, bg="#f9fafb")
        inner.pack(fill="x", padx=12, pady=10)
        tk.Label(inner, text=f"👤 {name}",
                 font=("Microsoft YaHei UI", 12, "bold"),
                 bg="#f9fafb", fg="#1f2937").pack(side="left")
        results = payload.get("results", {})
        summary = []
        if "mbti" in results:
            summary.append(f"MBTI {results['mbti'].get('type', '')}")
        if "taste" in results:
            summary.append(results["taste"].get("name", ""))
        if "zodiac" in results:
            summary.append(f"{results['zodiac'].get('z1','')}")
        if summary:
            tk.Label(inner, text="  ·  " + "  ·  ".join(summary),
                     font=("Microsoft YaHei UI", 10),
                     bg="#f9fafb", fg=COLOR_MUTED).pack(side="left", padx=4)

        ttk.Button(inner, text="🗑 删除", style="Ghost.TButton",
                   command=lambda n=name: self.remove_friend(n)).pack(side="right", padx=4)
        ttk.Button(inner, text="� 备注", style="Ghost.TButton",
                   command=lambda n=name: self.edit_note(n)).pack(side="right", padx=4)
        ttk.Button(inner, text="� 与我对比",
                   style="Primary.TButton",
                   command=lambda n=name: self.compare(n)).pack(side="right", padx=4)
        # 显示备注（如有）
        note = storage.get_friend_note(name)
        if note:
            tk.Label(row, text=f"📝 {note}",
                     font=("Microsoft YaHei UI", 9),
                     bg="#f9fafb", fg=COLOR_MUTED,
                     wraplength=680, justify="left").pack(anchor="w",
                                                         padx=14, pady=(0, 8))

    def save_profile(self):
        name = self.name_entry.get().strip() or "我"
        storage.set_profile({"name": name})
        messagebox.showinfo("提示", f"昵称已保存：{name}")

    def export_results(self):
        profile = storage.get_profile()
        if not profile.get("name"):
            messagebox.showwarning("提示", "请先填写昵称并保存")
            return
        my = storage.get_my_results()
        if not my:
            messagebox.showwarning("提示", "你还没有完成任何测试")
            return
        payload = storage.export_payload()
        default = f"{profile['name']}_results.json"
        path = filedialog.asksaveasfilename(
            parent=self,
            title="导出我的测试结果",
            defaultextension=".json",
            initialfile=default,
            filetypes=[("JSON 文件", "*.json")],
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("成功", f"已导出到：\n{path}\n\n把这个文件发给朋友吧！")
        except Exception as e:
            messagebox.showerror("失败", f"导出失败：{e}")

    def import_friend(self):
        path = filedialog.askopenfilename(
            parent=self,
            title="选择朋友的结果文件",
            filetypes=[("JSON 文件", "*.json")],
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                payload = json.load(f)
        except Exception as e:
            messagebox.showerror("失败", f"读取失败：{e}")
            return
        if payload.get("app") != "PersonalityTestSuite":
            messagebox.showerror("失败", "不是有效的测试结果文件")
            return
        name = payload.get("profile", {}).get("name", "").strip()
        if not name:
            name = simpledialog.askstring("命名好友", "给这位好友起个昵称：", parent=self)
            if not name:
                return
        # 重名处理
        friends = storage.get_friends()
        if name in friends:
            if not messagebox.askyesno("已存在", f"已有名为「{name}」的好友，是否覆盖？"):
                return
        storage.add_friend(name, payload)
        from app.modules.achievements import check_friend_added, show_unlocked
        new = check_friend_added()
        messagebox.showinfo("成功", f"已添加好友：{name}")
        if new:
            self.after(300, lambda: show_unlocked(self, new))
        self.show_main()

    def remove_friend(self, name):
        if messagebox.askyesno("确认", f"确定删除好友「{name}」吗？"):
            storage.remove_friend(name)
            self.show_main()

    def compare(self, name):
        friend = storage.get_friends().get(name)
        if not friend:
            return
        CompareWindow(self, name, friend)

    def edit_note(self, name):
        current = storage.get_friend_note(name)
        new = simpledialog.askstring("编辑备注",
                                     f"为「{name}」写一段备注：",
                                     initialvalue=current, parent=self)
        if new is not None:
            storage.set_friend_note(name, new.strip())
            self._refresh_list()

    def show_ranking(self):
        RankingWindow(self)


def _overall_score(my_results, friend_results):
    """计算我与某好友的综合契合度（0~100）。"""
    parts = []
    my_mbti = my_results.get("mbti", {}).get("type", "")
    f_mbti = friend_results.get("mbti", {}).get("type", "")
    if my_mbti and f_mbti:
        parts.append(mbti_compat(my_mbti, f_mbti))
    my_t = my_results.get("taste", {}).get("type", "")
    f_t = friend_results.get("taste", {}).get("type", "")
    if my_t and f_t:
        parts.append(taste_compat(my_t, f_t))
    my_z = my_results.get("zodiac", {}).get("z1", "")
    f_z = friend_results.get("zodiac", {}).get("z1", "")
    if my_z and f_z:
        from app.modules.zodiac import ZODIACS
        elem = {z[0]: z[4] for z in ZODIACS}
        e1 = elem.get(my_z, "")
        e2 = elem.get(f_z, "")
        if e1 and e2:
            s = element_score(e1, e2)
            if my_z == f_z:
                s = min(99, s + 3)
            parts.append(s)
    return round(sum(parts) / len(parts)) if parts else None


class RankingWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("🏆 契合度排行榜")
        self.geometry("680x600")
        self.configure(bg=COLOR_BG)
        self.transient(parent)
        self.grab_set()

        my = storage.get_my_results()
        friends = storage.get_friends()
        ranking = []
        for name, payload in friends.items():
            score = _overall_score(my, payload.get("results", {}))
            ranking.append((name, score, payload))
        ranking.sort(key=lambda x: (-1 if x[1] is None else x[1]), reverse=True)

        tk.Label(self, text="🏆 与我最契合的朋友们",
                 font=("Microsoft YaHei UI", 18, "bold"),
                 bg=COLOR_BG, fg=COLOR_PRIMARY_DARK).pack(pady=(20, 10))
        tk.Label(self, text=f"共 {len(ranking)} 位好友",
                 font=("Microsoft YaHei UI", 10),
                 bg=COLOR_BG, fg=COLOR_MUTED).pack()

        outer = tk.Frame(self, bg=COLOR_BG)
        outer.pack(fill="both", expand=True, padx=20, pady=10)
        canvas = tk.Canvas(outer, bg=COLOR_BG, highlightthickness=0)
        sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=COLOR_BG)
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw", width=620)
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # 检查完美匹配成就
        triggered_perfect = False

        for i, (name, score, _) in enumerate(ranking):
            row = tk.Frame(inner, bg=COLOR_CARD,
                           highlightthickness=1, highlightbackground="#e5e7eb")
            row.pack(fill="x", pady=4)
            r = tk.Frame(row, bg=COLOR_CARD)
            r.pack(fill="x", padx=14, pady=10)
            medal = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else f"#{i+1}"
            tk.Label(r, text=medal, font=("Segoe UI Emoji", 18),
                     bg=COLOR_CARD).pack(side="left", padx=(0, 12))
            tk.Label(r, text=name, font=("Microsoft YaHei UI", 12, "bold"),
                     bg=COLOR_CARD).pack(side="left")
            if score is not None:
                color = (COLOR_SUCCESS if score >= 80 else
                         COLOR_PRIMARY if score >= 60 else COLOR_MUTED)
                tk.Label(r, text=f"{score} 分",
                         font=("Microsoft YaHei UI", 16, "bold"),
                         bg=COLOR_CARD, fg=color).pack(side="right")
                if score >= 90 and not triggered_perfect:
                    triggered_perfect = True
                    if storage.unlock_achievement("perfect_match"):
                        from app.modules.achievements import _get, show_unlocked
                        self.after(400, lambda: show_unlocked(
                            self, [_get("perfect_match")]))
            else:
                tk.Label(r, text="数据不足",
                         font=("Microsoft YaHei UI", 10),
                         bg=COLOR_CARD, fg=COLOR_MUTED).pack(side="right")


class CompareWindow(tk.Toplevel):
    def __init__(self, parent, friend_name, friend_payload):
        super().__init__(parent)
        self.title(f"🔍 与 {friend_name} 的匹配分析")
        self.geometry("780x640")
        self.configure(bg=COLOR_BG)
        self.transient(parent)
        self.grab_set()

        my_profile = storage.get_profile()
        my_name = my_profile.get("name", "我")
        my_results = storage.get_my_results()
        f_results = friend_payload.get("results", {})

        # 顶部
        header = tk.Frame(self, bg=COLOR_BG)
        header.pack(fill="x", padx=24, pady=(20, 8))
        tk.Label(header, text=f"{my_name}  ❤  {friend_name}",
                 font=("Microsoft YaHei UI", 22, "bold"),
                 fg=COLOR_PRIMARY_DARK, bg=COLOR_BG).pack(anchor="w")

        # 主体滚动容器
        body_outer = tk.Frame(self, bg=COLOR_BG)
        body_outer.pack(fill="both", expand=True, padx=20, pady=10)
        canvas = tk.Canvas(body_outer, bg=COLOR_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(body_outer, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas, bg=COLOR_BG)
        body.bind("<Configure>",
                  lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=body, anchor="nw", width=720)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scores = []

        # MBTI 对比
        my_mbti = my_results.get("mbti", {}).get("type", "")
        f_mbti = f_results.get("mbti", {}).get("type", "")
        if my_mbti and f_mbti:
            s = mbti_compat(my_mbti, f_mbti)
            scores.append(s)
            self._add_card(body, "🔬 MBTI 兼容度", s,
                           f"你：{my_mbti}（{my_results['mbti'].get('nick','')}）\n"
                           f"TA：{f_mbti}（{f_results['mbti'].get('nick','')}）")
        else:
            self._add_card(body, "🔬 MBTI 兼容度", None,
                           "需要双方都完成 MBTI 测试")

        # 星座对比
        my_z = my_results.get("zodiac", {})
        f_z = f_results.get("zodiac", {})
        # zodiac 测试本身是输入两人生日，这里我们取双方各自记录的 z1（自己的星座）
        my_zsign = my_z.get("z1")
        f_zsign = f_z.get("z1")
        if my_zsign and f_zsign:
            from app.modules.zodiac import ZODIACS
            elem_map = {z[0]: z[4] for z in ZODIACS}
            e1 = elem_map.get(my_zsign, "")
            e2 = elem_map.get(f_zsign, "")
            s = element_score(e1, e2) if e1 and e2 else 70
            if my_zsign == f_zsign:
                s = min(99, s + 3)
            scores.append(s)
            self._add_card(body, "⭐ 星座配对", s,
                           f"你：{my_zsign}（{e1}元素）\n"
                           f"TA：{f_zsign}（{e2}元素）")
        else:
            self._add_card(body, "⭐ 星座配对", None,
                           "需要双方都完成星座测试")

        # 口味对比
        my_t = my_results.get("taste", {}).get("type", "")
        f_t = f_results.get("taste", {}).get("type", "")
        if my_t and f_t:
            s = taste_compat(my_t, f_t)
            scores.append(s)
            self._add_card(body, "🍜 口味兼容度", s,
                           f"你：{my_results['taste'].get('name','')}\n"
                           f"TA：{f_results['taste'].get('name','')}")
        else:
            self._add_card(body, "🍜 口味兼容度", None,
                           "需要双方都完成口味测试")

        # 综合得分
        if scores:
            avg = round(sum(scores) / len(scores))
            comment = ("天造地设的一对！" if avg >= 85 else
                       "非常合拍，相处会很愉快～" if avg >= 70 else
                       "有一定差异，多沟通会更好" if avg >= 55 else
                       "差异较大，但互补也是吸引")
            tk.Label(body, text=f"\n💝 综合契合度",
                     font=("Microsoft YaHei UI", 14, "bold"),
                     bg=COLOR_BG, fg=COLOR_PRIMARY_DARK).pack(anchor="w", pady=(14, 6))
            big = tk.Frame(body, bg=COLOR_CARD, highlightthickness=1,
                           highlightbackground="#e5e7eb")
            big.pack(fill="x", pady=4)
            inner = tk.Frame(big, bg=COLOR_CARD)
            inner.pack(pady=18)
            tk.Label(inner, text=f"{avg}",
                     font=("Microsoft YaHei UI", 56, "bold"),
                     bg=COLOR_CARD, fg=COLOR_PINK).pack()
            tk.Label(inner, text=comment,
                     font=("Microsoft YaHei UI", 12, "bold"),
                     bg=COLOR_CARD, fg="#1f2937").pack(pady=(4, 0))

        ttk.Button(self, text="关闭", style="Primary.TButton",
                   command=self.destroy).pack(pady=12)

    def _add_card(self, parent, title, score, detail):
        card = tk.Frame(parent, bg=COLOR_CARD, highlightthickness=1,
                        highlightbackground="#e5e7eb")
        card.pack(fill="x", pady=6)
        inner = tk.Frame(card, bg=COLOR_CARD)
        inner.pack(fill="x", padx=18, pady=14)
        top = tk.Frame(inner, bg=COLOR_CARD)
        top.pack(fill="x")
        tk.Label(top, text=title, font=("Microsoft YaHei UI", 12, "bold"),
                 bg=COLOR_CARD, fg="#1f2937").pack(side="left")
        if score is not None:
            color = (COLOR_SUCCESS if score >= 80 else
                     COLOR_PRIMARY if score >= 60 else COLOR_MUTED)
            tk.Label(top, text=f"{score} 分",
                     font=("Microsoft YaHei UI", 16, "bold"),
                     bg=COLOR_CARD, fg=color).pack(side="right")
        tk.Label(inner, text=detail, font=("Microsoft YaHei UI", 10),
                 bg=COLOR_CARD, fg=COLOR_MUTED, justify="left",
                 wraplength=680).pack(anchor="w", pady=(6, 0))

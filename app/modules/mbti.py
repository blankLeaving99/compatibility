"""MBTI 职业性格测试 - 48题专业版。"""
import tkinter as tk
from tkinter import ttk, messagebox

from app import storage
from app.ui_common import TestWindow, make_button, COLOR_CARD

# 每题：(题目, 选A加分维度, 选B加分维度)，4维度共48题，每维12题
# E/I, S/N, T/F, J/P
QUESTIONS = [
    # E/I 12题
    ("在聚会上，你更倾向于：", ("和很多人交谈", "E"), ("和少数熟人深入聊天", "I")),
    ("放松休息时你更喜欢：", ("外出社交", "E"), ("独自待在家", "I")),
    ("处理问题时你倾向于：", ("说出来讨论", "E"), ("先思考再表达", "I")),
    ("你被怎样的环境激励：", ("热闹忙碌", "E"), ("安静专注", "I")),
    ("陌生场合你通常：", ("主动认识新朋友", "E"), ("等人来打招呼", "I")),
    ("一天工作后：", ("再约朋友吃饭充电", "E"), ("回家独处充电", "I")),
    ("课堂讨论你常：", ("踊跃发言", "E"), ("倾听后再说", "I")),
    ("你更喜欢：", ("广泛社交圈", "E"), ("少数挚友", "I")),
    ("决策时你：", ("边说边想", "E"), ("想清楚再说", "I")),
    ("团队工作你：", ("能量被点燃", "E"), ("会消耗能量", "I")),
    ("你的能量来源是：", ("外部世界", "E"), ("内在世界", "I")),
    ("被打断时你：", ("无所谓继续聊", "E"), ("会感到不适", "I")),
    # S/N 12题
    ("你更关注：", ("具体事实细节", "S"), ("整体趋势含义", "N")),
    ("学习新知识喜欢：", ("循序渐进", "S"), ("跳跃联想", "N")),
    ("你更信任：", ("亲身经验", "S"), ("直觉灵感", "N")),
    ("描述事物你倾向于：", ("准确具体", "S"), ("比喻象征", "N")),
    ("解决问题你：", ("用过往方法", "S"), ("尝试新思路", "N")),
    ("更感兴趣的话题：", ("现实可行的", "S"), ("理论可能的", "N")),
    ("阅读时你喜欢：", ("写实纪实", "S"), ("奇幻科幻", "N")),
    ("做计划你：", ("详细到步骤", "S"), ("大方向就好", "N")),
    ("你认为自己：", ("脚踏实地", "S"), ("天马行空", "N")),
    ("看电影你关注：", ("情节细节", "S"), ("主题隐喻", "N")),
    ("处理信息你：", ("逐字逐句", "S"), ("一目十行", "N")),
    ("你更欣赏：", ("务实的人", "S"), ("有想法的人", "N")),
    # T/F 12题
    ("做决定你优先考虑：", ("逻辑客观", "T"), ("情感和谐", "F")),
    ("朋友倾诉烦恼你：", ("分析给建议", "T"), ("共情陪伴", "F")),
    ("批评别人时你：", ("直接指出", "T"), ("委婉照顾感受", "F")),
    ("你认为公平比和谐：", ("更重要", "T"), ("不一定", "F")),
    ("被批评你更在意：", ("是否有道理", "T"), ("说话方式", "F")),
    ("你更看重：", ("能力", "T"), ("人品温度", "F")),
    ("辩论中你：", ("追求真理", "T"), ("避免伤人", "F")),
    ("评价他人你：", ("客观分析", "T"), ("理解共情", "F")),
    ("做选择你常：", ("权衡利弊", "T"), ("跟随心意", "F")),
    ("你被赞美：", ("能力出众", "T"), ("善良贴心", "F")),
    ("处理冲突你：", ("摆事实", "T"), ("顾及情绪", "F")),
    ("你的强项是：", ("逻辑分析", "T"), ("人际共情", "F")),
    # J/P 12题
    ("生活你更喜欢：", ("有计划", "J"), ("随性自由", "P")),
    ("出行你倾向于：", ("详细攻略", "J"), ("说走就走", "P")),
    ("待办事项你：", ("提前完成", "J"), ("最后冲刺", "P")),
    ("你的桌面：", ("整洁有序", "J"), ("略微凌乱", "P")),
    ("决定后你：", ("不轻易改变", "J"), ("可以再调整", "P")),
    ("Deadline 你：", ("提前几天搞定", "J"), ("最后一天交", "P")),
    ("你更享受：", ("结束完成感", "J"), ("过程探索", "P")),
    ("规则你：", ("严格遵守", "J"), ("灵活变通", "P")),
    ("约会迟到你：", ("非常不安", "J"), ("没什么大不了", "P")),
    ("做项目你喜欢：", ("先定计划", "J"), ("边做边调整", "P")),
    ("你的待办清单：", ("写下并打勾", "J"), ("脑子里就行", "P")),
    ("面对变化你：", ("需要时间适应", "J"), ("乐于接受", "P")),
]

CAREER_MAP = {
    "INTJ": ("建筑师", "战略规划师、科研人员、系统架构师、投资分析师"),
    "INTP": ("逻辑学家", "程序员、研究员、哲学家、数据科学家"),
    "ENTJ": ("指挥官", "企业高管、律师、咨询顾问、项目总监"),
    "ENTP": ("辩论家", "创业者、营销策划、记者、产品经理"),
    "INFJ": ("提倡者", "心理咨询师、作家、教育工作者、HR"),
    "INFP": ("调停者", "作家、艺术家、社工、UX设计师"),
    "ENFJ": ("主人公", "教师、培训师、公关、组织领导"),
    "ENFP": ("竞选者", "演员、记者、创意总监、自由职业者"),
    "ISTJ": ("物流师", "会计师、审计、公务员、工程师"),
    "ISFJ": ("守卫者", "护士、教师、行政、客户服务"),
    "ESTJ": ("总经理", "经理、军官、银行家、行政总监"),
    "ESFJ": ("执政官", "护士长、销售、活动策划、HR"),
    "ISTP": ("鉴赏家", "工程师、机械师、飞行员、运动员"),
    "ISFP": ("探险家", "设计师、音乐家、摄影师、兽医"),
    "ESTP": ("企业家", "销售、运动员、警官、企业家"),
    "ESFP": ("表演者", "演员、主持人、活动主持、销售"),
}


class MBTITest(TestWindow):
    def __init__(self, parent, on_done=None):
        super().__init__(parent, "🔬 MBTI 职业性格测试", total_steps=len(QUESTIONS))
        self.on_done = on_done
        self.answers = []
        self.idx = 0
        self.show_question()

    def show_question(self):
        self.clear_body()
        self.update_progress(self.idx)
        q, a, b = QUESTIONS[self.idx]
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10)
        card.configure(padding=24)
        ttk.Label(card, text=f"第 {self.idx+1} 题", style="Status.TLabel").pack(anchor="w")
        ttk.Label(card, text=q, style="CardTitle.TLabel", wraplength=680, justify="left").pack(anchor="w", pady=(8, 20))
        make_button(card, "A. " + a[0], lambda: self.choose(a[1])).pack(fill="x", pady=6)
        make_button(card, "B. " + b[0], lambda: self.choose(b[1])).pack(fill="x", pady=6)

    def choose(self, dim):
        self.answers.append(dim)
        self.idx += 1
        if self.idx >= len(QUESTIONS):
            self.show_result()
        else:
            self.show_question()

    def show_result(self):
        counts = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}
        for d in self.answers:
            counts[d] += 1
        mbti = ("E" if counts["E"] >= counts["I"] else "I") + \
               ("S" if counts["S"] >= counts["N"] else "N") + \
               ("T" if counts["T"] >= counts["F"] else "F") + \
               ("J" if counts["J"] >= counts["P"] else "P")
        nick, careers = CAREER_MAP[mbti]
        result = {"type": mbti, "nick": nick, "careers": careers}
        storage.set_result("mbti", result)
        storage.add_history("mbti", result)
        from app.modules.achievements import check_after_test, show_unlocked
        new = check_after_test("mbti", result)
        if new:
            self.after(800, lambda: show_unlocked(self, new))
        self.clear_body()
        self.update_progress(len(QUESTIONS))
        card = ttk.Frame(self.body, style="Card.TFrame")
        card.pack(fill="both", expand=True, pady=10)
        card.configure(padding=24)
        ttk.Label(card, text="测试完成 ✨", style="Status.TLabel").pack(anchor="w")
        ttk.Label(card, text=f"你的类型：{mbti}  ·  {nick}",
                  style="CardTitle.TLabel").pack(anchor="w", pady=(6, 12))
        ttk.Label(card, text=f"推荐职业方向：\n{careers}",
                  style="Card.TLabel", wraplength=680, justify="left").pack(anchor="w")
        ttk.Label(card, text=f"\n四维度统计：E{counts['E']}/I{counts['I']}  "
                              f"S{counts['S']}/N{counts['N']}  "
                              f"T{counts['T']}/F{counts['F']}  "
                              f"J{counts['J']}/P{counts['P']}",
                  style="Card.TLabel").pack(anchor="w", pady=12)
        make_button(card, "完成", self.finish).pack(pady=18)

    def finish(self):
        if self.on_done:
            self.on_done()
        self.destroy()

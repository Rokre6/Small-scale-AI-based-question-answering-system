# -*- coding: utf-8 -*-
"""可视化交互界面（Tkinter，Python 标准库自带，PyCharm 中直接运行本文件即可）。

用法：
    python app_tkinter.py
运行后在输入框中提问，可多次提问；输入「退出」或点击「退出」按钮结束会话。
所有提问记录保存在 QASystem.history 列表中，可通过「提问记录」按钮查看。
"""

import tkinter as tk
from tkinter import scrolledtext, ttk

import knowledge_base as kb
from qa_system import EXIT_WORD, NO_ANSWER, QASystem

BG = "#F5F7FA"
CARD = "#FFFFFF"
PRIMARY = "#0056D2"
TEXT = "#1F2937"
MUTED = "#6B7280"
WARN = "#B45309"
FONT = ("Microsoft YaHei", 10)
FONT_BOLD = ("Microsoft YaHei", 11, "bold")
TITLE_FONT = ("Microsoft YaHei", 15, "bold")


class QAApp:
    def __init__(self, root):
        self.root = root
        self.system = QASystem()
        self.exited = False

        root.title("小型人工智能基础问答系统")
        root.geometry("880x640")
        root.minsize(720, 540)
        root.configure(bg=BG)
        self._build_ui()
        self._greet()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        # 布局要点：固定条（标题 / 输入区 / 工具条 / 状态栏）先 pack 到 TOP/BOTTOM，
        # 可伸缩的对话区最后 pack 并 expand，保证窗口偏小时输入框不会被挤出可视区域。
        # 顶部标题
        header = tk.Frame(self.root, bg=PRIMARY, height=64)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)
        tk.Label(header, text="小型人工智能基础问答系统", font=TITLE_FONT,
                 bg=PRIMARY, fg="#FFFFFF").pack(side=tk.LEFT, padx=20)
        stat = kb.summary()
        tk.Label(header,
                 text=f"知识库 {stat['问题数']} 条 · 关键词 {stat['关键词数（去重后）']} 个 · "
                      f"分类 {stat['分类数']} 类",
                 font=("Microsoft YaHei", 9), bg=PRIMARY, fg="#D6E4FF").pack(
                     side=tk.RIGHT, padx=20)

        # 对话区（先创建控件，最后再 pack 到剩余空间）
        body = tk.Frame(self.root, bg=BG)
        self.chat = scrolledtext.ScrolledText(
            body, wrap=tk.WORD, font=FONT, bg=CARD, fg=TEXT, height=12,
            relief=tk.FLAT, bd=0, padx=14, pady=12, spacing1=2, spacing3=4,
        )
        self.chat.pack(fill=tk.BOTH, expand=True)
        self.chat.configure(state=tk.DISABLED)
        self.chat.tag_config("user", foreground=PRIMARY, font=FONT_BOLD, spacing1=8)
        self.chat.tag_config("answer", foreground=TEXT)
        self.chat.tag_config("meta", foreground=MUTED, font=("Microsoft YaHei", 9))
        self.chat.tag_config("warn", foreground=WARN)
        self.chat.tag_config("system", foreground=MUTED, font=("Microsoft YaHei", 9))

        # 输入区
        input_bar = tk.Frame(self.root, bg=CARD, relief=tk.FLAT)
        input_bar.pack(fill=tk.X, side=tk.BOTTOM, padx=16, pady=(0, 6))
        tk.Label(input_bar, text="你的问题：", font=FONT_BOLD, bg=CARD,
                 fg=TEXT).pack(side=tk.LEFT, padx=(12, 6), pady=10)
        self.entry = tk.Entry(input_bar, font=FONT, relief=tk.SOLID, bd=1,
                              highlightthickness=1, highlightcolor=PRIMARY)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=10, ipady=4)
        self.entry.bind("<Return>", lambda event: self.submit())
        self.ask_btn = ttk.Button(input_bar, text="提问", command=self.submit)
        self.ask_btn.pack(side=tk.LEFT, padx=(8, 12), pady=10)

        # 工具条
        tools = tk.Frame(self.root, bg=BG)
        tools.pack(fill=tk.X, side=tk.BOTTOM, padx=16, pady=(0, 4))
        ttk.Button(tools, text="提问记录", command=self.show_history).pack(side=tk.LEFT)
        ttk.Button(tools, text="知识库问题", command=self.show_knowledge).pack(side=tk.LEFT, padx=8)
        ttk.Button(tools, text="清空对话", command=self.clear_chat).pack(side=tk.LEFT)
        ttk.Button(tools, text=EXIT_WORD, command=self.exit_app).pack(side=tk.RIGHT)

        # 状态栏
        self.status = tk.Label(self.root, text="就绪", anchor=tk.W, font=("Microsoft YaHei", 9),
                               bg=BG, fg=MUTED)
        self.status.pack(fill=tk.X, side=tk.BOTTOM, padx=18, pady=(0, 8))

        # 可伸缩对话区最后 pack：剩余空间给它，固定条始终可见
        body.pack(fill=tk.BOTH, expand=True, side=tk.TOP, padx=16, pady=(12, 6))
        self.entry.focus_set()

    # -------------------------------------------------------------- 输出辅助
    def _write(self, text, tag=None):
        self.chat.configure(state=tk.NORMAL)
        self.chat.insert(tk.END, text + "\n", tag or "answer")
        self.chat.configure(state=tk.DISABLED)
        self.chat.see(tk.END)

    def _greet(self):
        self._write("系统：欢迎使用人工智能基础问答系统。可输入「知识库问题」查看可提问范围，"
                    "输入「退出」结束会话。", "system")
        self._write("", "system")

    def _update_status(self):
        self.status.configure(text=f"本次会话已提问 {len(self.system.history)} 次"
                                  + ("（已退出）" if self.exited else ""))

    # ---------------------------------------------------------------- 交互
    def submit(self):
        if self.exited:
            return
        text = self.entry.get().strip()
        self.entry.delete(0, tk.END)
        if not text:
            self._write("系统：请先输入问题。", "warn")
            return
        self._write(f"你：{text}", "user")

        if QASystem.is_exit(text):
            self._do_exit()
            return

        res = self.system.ask(text)
        self._write(f"系统：{res['answer']}", "warn" if res["answer"] == NO_ANSWER else "answer")
        if res["matched"]:
            self._write(f"      〔匹配〕{res['matched']} ｜ 交集关键词 {res['score']} 个："
                        f"{res['keywords']} ｜ 分类：{res['category']}", "meta")
        else:
            self._write("      〔匹配〕未命中任何知识库问题（交集为 0）", "meta")
        self._write("", "meta")
        self._update_status()

    def _do_exit(self):
        res = self.system.ask(EXIT_WORD)
        self.exited = True
        self._write(f"系统：{res['answer']}", "system")
        self._write("提问记录已保存在列表 history 中，可点击「提问记录」查看。", "system")
        self.entry.configure(state=tk.DISABLED)
        self.ask_btn.configure(state=tk.DISABLED)
        self._update_status()

    def exit_app(self):
        if self.exited:
            self.root.destroy()
            return
        self._do_exit()

    def show_history(self):
        win = tk.Toplevel(self.root)
        win.title("提问记录（list 存储）")
        win.geometry("520x420")
        win.configure(bg=BG)
        box = scrolledtext.ScrolledText(win, font=FONT, bg=CARD, relief=tk.FLAT, padx=12, pady=10)
        box.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        if not self.system.history:
            box.insert(tk.END, "暂无提问记录。")
        else:
            box.insert(tk.END, f"共 {len(self.system.history)} 条提问记录：\n\n")
            for i, q in enumerate(self.system.history, 1):
                box.insert(tk.END, f"{i:>2}. {q}\n")
        box.configure(state=tk.DISABLED)

    def show_knowledge(self):
        win = tk.Toplevel(self.root)
        win.title("知识库预设问题（按关键词分类）")
        win.geometry("560x520")
        win.configure(bg=BG)
        box = scrolledtext.ScrolledText(win, font=FONT, bg=CARD, relief=tk.FLAT, padx=12, pady=10)
        box.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        for cat, questions in kb.CATEGORY_INDEX.items():
            box.insert(tk.END, f"【{cat}】 {len(questions)} 条\n")
            for q in sorted(questions):
                box.insert(tk.END, f"    · {q}\n")
            box.insert(tk.END, "\n")
        box.insert(tk.END, "提示：双击某条问题可把它填入输入框。")
        box.configure(state=tk.DISABLED)
        box.bind("<Double-1>", self._fill_from_knowledge)

    def _fill_from_knowledge(self, event):
        """双击知识库窗口中的问题，回填到输入框（仅在会话未结束时）。"""
        if self.exited:
            return
        widget = event.widget
        start = widget.index(f"@{event.x},{event.y} linestart")
        end = widget.index(f"@{event.x},{event.y} lineend")
        line = widget.get(start, end).strip()
        question = line.lstrip("·").strip()
        if question in kb.KNOWLEDGE_BASE:
            self.entry.delete(0, tk.END)
            self.entry.insert(0, question)
            self.entry.focus_set()

    def clear_chat(self):
        self.chat.configure(state=tk.NORMAL)
        self.chat.delete("1.0", tk.END)
        self.chat.configure(state=tk.DISABLED)
        self._greet()


def main():
    root = tk.Tk()
    QAApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

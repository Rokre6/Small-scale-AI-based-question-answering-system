# -*- coding: utf-8 -*-
"""问答系统核心类：负责交互流程、提问记录与兜底答案。"""

from matcher import match

NO_ANSWER = "抱歉，未找到相关答案，请尝试其他问题"
EXIT_WORD = "退出"


class QASystem:
    """一次会话对应一个实例。

    history: list[str] —— 用户所有提问记录（实验要求「存入列表」）
    records: list[dict] —— 每次问答的匹配详情，供界面/测试查看
    """

    EXIT_WORDS = {"退出", "exit", "quit", "q"}

    def __init__(self):
        self.history = []
        self.records = []

    @classmethod
    def is_exit(cls, text):
        """是否输入退出指令（以「退出」为准，附带兼容英文）。"""
        return (text or "").strip().lower() in cls.EXIT_WORDS

    def ask(self, text):
        """处理一次提问，返回结果字典。

        返回字段：
            exited      是否已退出
            skipped     是否为空输入（不计入提问记录）
            question    用户提问
            answer      返回给用户的答案
            matched     命中的知识库问题（未命中为空串）
            score       交集关键词个数
            keywords    命中关键词可读文本
            category    命中问题的分类
        """
        text = (text or "").strip()

        if self.is_exit(text):
            return {
                "exited": True, "skipped": False, "question": text,
                "answer": f"已退出问答系统，本次共提问 {len(self.history)} 次。",
                "matched": "", "score": 0, "keywords": "", "category": "",
            }

        if not text:
            return {
                "exited": False, "skipped": True, "question": "",
                "answer": "请先输入问题再提问。",
                "matched": "", "score": 0, "keywords": "", "category": "",
            }

        self.history.append(text)
        result = match(text)
        record = {
            "exited": False, "skipped": False, "question": text,
            "answer": result.answer if result.is_hit else NO_ANSWER,
            "matched": result.question,
            "score": result.score,
            "keywords": result.keyword_text,
            "category": result.category,
        }
        self.records.append(record)
        return record

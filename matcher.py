# -*- coding: utf-8 -*-
"""关键词匹配引擎。

匹配逻辑（对应实验要求第 3 点）：
  用户关键词集合 U = 从用户输入中提取的核心关键词（set，去重）
  每个知识库问题的核心关键词集合 Kq
  score(q) = |U ∩ Kq|，交集元素最多的问题即匹配度最高的问题
  score = 0 或 U 为空 -> 未匹配，由 QASystem 返回统一兜底文案

优化（对应实验要求第 1 点「按关键词分类，用于优化查询效率与匹配逻辑」）：
  * 查询效率：KEYWORD_TO_QUESTIONS 倒排索引只取出与 U 相关的问题作为候选，
    避免每次提问都遍历全库 18 条；
  * 匹配逻辑：KEYWORD_TO_CATEGORY / CATEGORY_INDEX 给出命中分类，
    在交集同分时优先选择命中分类下的问题，并把分类随结果返回给界面展示。
"""

import re
from dataclasses import dataclass, field

import knowledge_base as kb


@dataclass
class MatchResult:
    """一次匹配的完整结果，便于界面展示「为什么匹配到这条答案」。"""

    user_keywords: set = field(default_factory=set)
    matched_keywords: set = field(default_factory=set)
    score: int = 0
    question: str = ""
    answer: str = ""
    categories: set = field(default_factory=set)
    category: str = ""
    candidate_count: int = 0

    @property
    def is_hit(self):
        return self.score > 0 and bool(self.question)

    @property
    def keyword_text(self):
        """命中关键词的可读文本。"""
        return "、".join(sorted(
            kb.NORMALIZED_VOCAB.get(k, k) for k in self.matched_keywords
        )) or "无"


def clean_text(text):
    """清洗输入：小写化 + 去除标点与空白，保留中英文与数字。"""
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]", "", (text or "").lower())


def extract_keywords(text):
    """提取用户问题中的核心关键词并转换为集合（去重）。

    采用「基于知识库标准词表的子串扫描」，无需 jieba 等第三方分词库，
    保证在 PyCharm 的任意标准 Python 环境中都能直接运行。
    """
    cleaned = clean_text(text)
    if not cleaned:
        return set()

    found = set()
    # 1) 标准词表扫描
    for std in kb.NORMALIZED_VOCAB:
        if std and std in cleaned:
            found.add(std)
    # 2) 别名 / 同义词扫描（如 "python语言" -> python）
    for alias, std in kb.SYNONYMS.items():
        if alias in cleaned:
            found.add(std)
    return {kb.canonical(w) for w in found}


def _candidate_questions(user_keywords):
    """倒排索引取候选：只扫描与用户关键词相关的问题。"""
    candidates = set()
    for kw in user_keywords:
        candidates |= kb.KEYWORD_TO_QUESTIONS.get(kw, set())
    return candidates


def _hit_categories(user_keywords):
    """用户关键词落在哪些分类里。"""
    cats = set()
    for kw in user_keywords:
        cats |= kb.KEYWORD_TO_CATEGORY.get(kw, set())
    return cats


def match(text):
    """返回 MatchResult；未命中时 question/answer 为空、score = 0。"""
    user_keywords = extract_keywords(text)
    categories = _hit_categories(user_keywords)
    candidates = _candidate_questions(user_keywords)

    result = MatchResult(
        user_keywords=user_keywords,
        categories=categories,
        candidate_count=len(candidates),
    )
    if not user_keywords or not candidates:
        return result

    best_key = None
    best = None
    # 固定遍历顺序（知识库字典插入序）保证结果可复现
    for order, question in enumerate(kb.KNOWLEDGE_BASE):
        if question not in candidates:
            continue
        q_keywords = kb.QUESTION_KEYWORDS_NORM[question]
        intersection = user_keywords & q_keywords
        score = len(intersection)
        # 主判据：交集元素最多；同分时依次用「分类命中」「覆盖率」「字典顺序」仲裁
        class_bonus = 1 if kb.get_category(question) in categories else 0
        coverage = score / len(q_keywords) if q_keywords else 0
        key = (score, class_bonus, coverage, -order)
        if best_key is None or key > best_key:
            best_key, best = key, (question, intersection, score)

    if best is None or best[2] == 0:
        return result

    question, intersection, score = best
    result.question = question
    result.answer = kb.KNOWLEDGE_BASE[question]
    result.matched_keywords = intersection
    result.score = score
    result.category = kb.get_category(question)
    return result


if __name__ == "__main__":
    demo = ["什么是人工智能", "请问 AI 的定义是什么", "机器学习和深度学习有啥区别",
            "Python 在 AI 里有什么作用", "今天天气怎么样"]
    for q in demo:
        r = match(q)
        print(f"问：{q}")
        print(f"  关键词：{r.keyword_text}")
        print(f"  候选数：{r.candidate_count}  交集：{r.score}  分类：{r.category}")
        print(f"  命中问题：{r.question or '未匹配'}")
        print(f"  答案：{(r.answer or '未匹配')[:60]}...")

# -*- coding: utf-8 -*-
"""单元测试（unittest，标准库）。运行：python -m unittest -v test_qa_system.py"""

import unittest

import knowledge_base as kb
from matcher import extract_keywords, match
from qa_system import NO_ANSWER, QASystem


class TestKnowledgeBase(unittest.TestCase):
    def test_size_within_15_20(self):
        self.assertTrue(15 <= len(kb.KNOWLEDGE_BASE) <= 20)

    def test_dict_question_answer(self):
        for q, a in kb.KNOWLEDGE_BASE.items():
            self.assertIsInstance(q, str)
            self.assertIsInstance(a, str)
            self.assertTrue(a.strip(), f"答案为空：{q}")

    def test_keyword_set_dedup(self):
        union = {kw for kws in kb.QUESTION_KEYWORDS.values() for kw in kws}
        self.assertIsInstance(kb.ALL_KEYWORDS, set)
        self.assertEqual(kb.ALL_KEYWORDS, union)
        self.assertLess(len(kb.ALL_KEYWORDS), sum(len(v) for v in kb.QUESTION_KEYWORDS.values()))

    def test_every_question_has_keywords(self):
        self.assertEqual(set(kb.QUESTION_KEYWORDS), set(kb.KNOWLEDGE_BASE))
        for q, kws in kb.QUESTION_KEYWORDS.items():
            self.assertTrue(kws, f"无关键词：{q}")

    def test_category_index_covers_all_questions(self):
        indexed = set().union(*kb.CATEGORY_INDEX.values())
        self.assertEqual(indexed, set(kb.KNOWLEDGE_BASE))
        self.assertEqual(len(kb.QUESTION_CATEGORY), len(kb.KNOWLEDGE_BASE))

    def test_inverted_index_consistency(self):
        for kw, questions in kb.KEYWORD_TO_QUESTIONS.items():
            for q in questions:
                self.assertIn(kw, kb.QUESTION_KEYWORDS_NORM[q])


class TestMatcher(unittest.TestCase):
    def test_extract_keywords_returns_set(self):
        got = extract_keywords("请问 AI 和 Python 的区别是什么？")
        self.assertIsInstance(got, set)
        self.assertIn("人工智能", got)
        self.assertIn("python", got)

    def test_exact_question(self):
        for q in ["什么是人工智能？", "机器学习和深度学习的区别？",
                  "Python在人工智能中的作用？", "什么是Transformer架构？"]:
            with self.subTest(q=q):
                self.assertEqual(match(q).question, q)

    def test_paraphrase(self):
        cases = {
            "请问 AI 的定义是什么": "什么是人工智能？",
            "机器学习和深度学习有啥区别": "机器学习和深度学习的区别？",
            "Python 在 AI 里有什么作用": "Python在人工智能中的作用？",
            "梯度下降的学习率怎么调": "什么是梯度下降？",
            "NLP 主要做什么": "什么是自然语言处理？",
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(match(text).question, expected)

    def test_max_intersection_rule(self):
        """命中结果必须是交集合最大的候选。"""
        res = match("机器学习和深度学习的区别")
        candidates = {q: len(res.user_keywords & kws)
                      for q, kws in kb.QUESTION_KEYWORDS_NORM.items()}
        self.assertEqual(res.score, max(candidates.values()))
        self.assertEqual(res.question, "机器学习和深度学习的区别？")

    def test_candidate_index_reduces_scan(self):
        res = match("什么是强化学习")
        self.assertLess(res.candidate_count, len(kb.KNOWLEDGE_BASE))

    def test_no_match(self):
        res = match("今天天气怎么样")
        self.assertFalse(res.is_hit)
        self.assertEqual(res.score, 0)
        self.assertEqual(res.answer, "")


class TestQASystem(unittest.TestCase):
    def test_exit_word(self):
        self.assertTrue(QASystem.is_exit("退出"))
        self.assertTrue(QASystem.is_exit(" 退出 "))
        self.assertFalse(QASystem.is_exit("什么是人工智能"))

    def test_history_list(self):
        sys = QASystem()
        for text in ["什么是人工智能？", "今天天气怎么样", "什么是过拟合？"]:
            sys.ask(text)
        self.assertIsInstance(sys.history, list)
        self.assertEqual(len(sys.history), 3)
        self.assertEqual(sys.history[0], "什么是人工智能？")
        self.assertEqual(sys.ask("退出")["exited"], True)
        self.assertEqual(len(sys.history), 3)  # 退出指令不计入提问

    def test_default_answer(self):
        sys = QASystem()
        self.assertEqual(sys.ask("今天股市怎么样")["answer"], NO_ANSWER)
        self.assertEqual(sys.records[0]["matched"], "")

    def test_empty_input_skipped(self):
        sys = QASystem()
        self.assertTrue(sys.ask("  ")["skipped"])
        self.assertEqual(sys.history, [])

    def test_answer_from_knowledge_base(self):
        sys = QASystem()
        res = sys.ask("机器学习和深度学习的区别？")
        self.assertEqual(res["answer"], kb.KNOWLEDGE_BASE[res["matched"]])
        self.assertGreater(res["score"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

# -*- coding: utf-8 -*-
"""命令行版问答入口（与可视化界面共用同一套 QASystem / matcher）。

用法：
    python main_cli.py            # 交互式，输入「退出」结束
    python main_cli.py --demo     # 自动跑一组演示提问，用于无 GUI 环境验证
"""

import sys

import knowledge_base as kb
from qa_system import EXIT_WORD, NO_ANSWER, QASystem

DEMO_QUESTIONS = [
    "什么是人工智能？",
    "请问 AI 的定义是什么",
    "机器学习和深度学习的区别？",
    "Python在人工智能中的作用？",
    "梯度下降的学习率有什么用",
    "今天股市行情怎么样",
    EXIT_WORD,
]


def run(questions=None):
    system = QASystem()
    stat = kb.summary()
    print("=" * 62)
    print("小型人工智能基础问答系统（命令行版）")
    print(f"知识库 {stat['问题数']} 条 | 核心关键词 {stat['关键词数（去重后）']} 个（去重） | "
          f"分类 {stat['分类数']} 类")
    print(f"输入问题可多次提问，输入「{EXIT_WORD}」结束。")
    print("=" * 62)

    auto = questions is not None
    iterator = iter(questions) if auto else None
    while True:
        if auto:
            text = next(iterator, EXIT_WORD)
            print(f"你：{text}")
        else:
            try:
                text = input("你：").strip()
            except (EOFError, KeyboardInterrupt):
                text = EXIT_WORD

        res = system.ask(text)
        if res["skipped"]:
            print(f"系统：{res['answer']}")
            continue
        print(f"系统：{res['answer']}")
        if res["matched"]:
            print(f"      〔匹配〕{res['matched']} | 交集 {res['score']} 个："
                  f"{res['keywords']} | 分类：{res['category']}")
        elif res["answer"] == NO_ANSWER:
            print("      〔匹配〕交集为 0，返回兜底答案")
        print("-" * 62)

        if res["exited"]:
            break

    print(f"提问记录（list，共 {len(system.history)} 条）：")
    for i, q in enumerate(system.history, 1):
        print(f"  {i:>2}. {q}")
    return system


if __name__ == "__main__":
    run(DEMO_QUESTIONS if "--demo" in sys.argv else None)

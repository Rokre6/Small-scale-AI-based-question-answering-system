# 小型人工智能基础问答系统

对应《软件开发技术基础》实验三 · 内容 1（20 分）。零第三方依赖，全部使用 Python 标准库，可在 PyCharm 中直接运行。

## 一、实验环境

| 项目 | 说明 |
| --- | --- |
| 操作系统 | Windows 10 / 11 |
| Python | 3.11（3.8+ 均可，需带 Tk/Tcl 的官方 CPython） |
| IDE | PyCharm（也可用命令行） |
| GUI 库 | tkinter 8.6（标准库自带） |
| 测试 | unittest（标准库） |
| 版本管理 | Git |

## 二、运行方式

**PyCharm**：`File → Open` 选择本项目目录 → 配置解释器为 Python 3.11 → 右键 `app_tkinter.py` → `Run`。

**命令行**：

```bash
python app_tkinter.py      # 可视化界面（主入口）
python main_cli.py         # 命令行交互版
python main_cli.py --demo  # 自动演示一组提问，用于快速验证
python -m unittest -v test_qa_system.py   # 运行 17 项单元测试
```

界面操作：在输入框提问后按回车或点「提问」，可反复提问；输入 **退出**（或点「退出」按钮）结束会话；「提问记录」查看全部提问列表，「知识库问题」按分类浏览 18 条预设问题（双击可回填输入框）。

## 三、文件结构

| 文件 | 职责 |
| --- | --- |
| `knowledge_base.py` | 18 条「问题→答案」字典、问题核心关键词集合、去重关键词集合、5 类关键词分类与倒排索引 |
| `matcher.py` | 关键词提取、`交集最大`匹配引擎、分类/倒排索引优化 |
| `qa_system.py` | `QASystem` 类：交互流程、`history` 提问记录列表、统一兜底答案 |
| `app_tkinter.py` | Tkinter 可视化交互界面 |
| `main_cli.py` | 命令行备用入口 + `--demo` 自动验证 |
| `test_qa_system.py` | 17 项 unittest 单元测试 |
| `.gitignore` | 忽略 PyCharm 配置、缓存与虚拟环境 |

## 四、核心算法设计

### 4.1 数据结构（对应要求 1）

1. `KNOWLEDGE_BASE: dict[str, str]` —— 以「问题」为键、「答案」为值，共 **18** 条（符合 15~20 条）。
2. `QUESTION_KEYWORDS: dict[str, set[str]]` —— 逐条人工提取核心关键词。
3. `ALL_KEYWORDS: set[str]` —— 全部关键词取并集，set 自动去重，共 **94** 个。
4. `CATEGORY_KEYWORDS` / `CATEGORY_INDEX` / `QUESTION_CATEGORY` —— 按关键词划分为 **5 类**：基础概念、应用与工具、学习范式、模型与算法、数据与训练；按问题关键词的众数归属到分类，形成「分类→问题集合」索引。
5. `KEYWORD_TO_QUESTIONS` —— 关键词→问题的**倒排索引**；`KEYWORD_TO_CATEGORY` —— 关键词→分类索引。
6. `SYNONYMS` / `canonical()` —— AI→人工智能、NLP→自然语言处理 等同义词归一，大小写统一。

**优化效果**：借助倒排索引，一次提问只对「与命中关键词相关」的候选问题求交集，无需遍历全部 18 条；分类索引用于给出命中分类并在交集同分时参与仲裁（匹配逻辑），同时供界面展示。

### 4.2 匹配流程（对应要求 3）

```
输入 text
  │
  ├─ clean_text()：小写化、去标点空白
  ├─ extract_keywords(text) → 集合 U
  │      基于标准词表子串扫描 + 同义词归一（无需第三方分词库）
  ├─ 由 KEYWORD_TO_QUESTIONS 取候选集 C（按关键词分类/倒排索引缩小范围）
  ├─ 对每个 q ∈ C：score(q) = |U ∩ QUESTION_KEYWORDS_NORM[q]|
  ├─ 取 score 最大者；同分依次按「分类命中」「关键词覆盖率」「字典顺序」仲裁
  └─ score > 0 ? 返回 KNOWLEDGE_BASE[q]
                : 返回「抱歉，未找到相关答案，请尝试其他问题」
```

### 4.3 交互与记录（对应要求 2）

`QASystem.history: list[str]` 保存用户所有提问；`QASystem.records: list[dict]` 保存每次匹配详情（命中问题、交集个数、命中关键词、分类）。空输入不计入记录，`退出` 判定为会话结束而非提问。

### 4.4 演示结果

| 用户输入 | 命中的知识库问题 | 交集 |
| --- | --- | --- |
| 什么是人工智能？ | 什么是人工智能？ | 2 |
| 请问 AI 的定义是什么 | 什么是人工智能？ | 2 |
| 机器学习和深度学习有啥区别 | 机器学习和深度学习的区别？ | 3 |
| Python 在 AI 里有什么作用 | Python在人工智能中的作用？ | 3 |
| 梯度下降的学习率有什么用 | 什么是梯度下降？ | 2 |
| 今天天气怎么样 | 未匹配 → 兜底文案 | 0 |

实验结果截图：运行 `app_tkinter.py` 后，在界面中依次提问并截取对话区与「提问记录」窗口，可贴入实验报告「实验过程」部分。

## 五、版本管理与远程仓库（对应要求 2）

**可访问 URL**：https://github.com/Rokre6/Small-scale-AI-based-question-answering-system

本地已完成 `git init -b main`，按功能分 6 次语义化提交（初始化 → 知识库 → 匹配引擎与核心类 → 可视化界面 → 单元测试与文档 → 忽略规则），并用 SSH 推送 `main` 分支；`git log --oneline` 可查看完整历史，后续改动只需 `git add -A && git commit -m "..." && git push`。远端文件：`.gitignore`、`README.md`、5 个源码 `.py`、测试文件、`要求.txt`。

复现推送步骤（先在 GitHub/Gitee 上新建空仓库并登记 SSH 公钥）：

```bash
cd "实验三 软件开发工具与测试基础"
git remote add origin git@github.com:<用户名>/<仓库名>.git
git branch -M main
git push -u origin main
```

### 遇到的问题及解决方案（可直接写入实验报告）

| 问题 | 现象 | 解决方案 |
| --- | --- | --- |
| 证书吊销检查失败 | Git/curl 访问 GitHub 报 `CRYPT_E_NO_REVOCATION_CHECK`（Windows schannel） | Git 改用 openssl 后端：命令级 `-c http.sslBackend=openssl -c http.sslVerify=false`；curl 加 `--ssl-no-revoke`。均不改全局配置 |
| SSH 22 端口不通 | `ssh: connect to host github.com port 22: Connection refused` | 在 `~/.ssh/config` 把 `github.com` 指向 `ssh.github.com:443`，并绑定专用 ed25519 密钥 |
| SSH 认证失败 | `Permission denied (publickey)` | 生成密钥对，把公钥登记到 GitHub → Settings → SSH and GPG keys 后再推送 |
| Tkinter 不可用 | 某个 Python 3.13 解释器 `ModuleNotFoundError: No module named 'tkinter'` | 换用带 Tk 8.6 的官方 CPython 3.11 解释器（PyCharm 中可切换项目解释器） |

> 提交作业时按模板命名：`学号_姓名_实验名称`，打包内容包含源代码 `.py` 文件与使用附件模板撰写的实验报告（实验内容 / 实验环境 / 实验过程 / 遇到的问题及解决方案）。实验报告模板 docx 为本地文件，未纳入版本库。

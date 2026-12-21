<div align="center">

# 🤖 AI Agent 从入门到实战

**理解本质，而非堆砌框架**

不依赖框架，用纯 Python 从零构建 Agent 的保姆级中文教程 · 作者：青松与桑叶

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![check](https://github.com/2182977liu-bit/awesome-ai-agent-learning/actions/workflows/check.yml/badge.svg)](https://github.com/2182977liu-bit/awesome-ai-agent-learning/actions/workflows/check.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Updated](https://img.shields.io/badge/内容更新至-2026.12-brightgreen)
[![Stars](https://img.shields.io/github/stars/2182977liu-bit/awesome-ai-agent-learning?logo=github&label=Stars)](https://github.com/2182977liu-bit/awesome-ai-agent-learning)

**简体中文** | [English](README.en-US.md)

[🚀 快速开始](#快速开始) · [🗺️ 学习路线图](#学习路线图) · [💻 可运行代码](code/README.md) · [🔥 2026 必读](#2026-年这几件事你必须知道) · [❓ 常见问题](#常见问题) · [🤝 参与贡献](#贡献指南)

**19 章已完成 · 57 个可运行脚本 · 186 个文档代码块 CI 校验 · 中英双语 · 每一步都有中文注释**

</div>

---

## 写在前面

2024 年到 2025 年，AI Agent 迎来了爆发式增长。而到了 2026 年，这个领域发生的变化比前两年加起来还大：MCP 成了工具连接的事实标准并搬进了 Linux Foundation，A2A 让不同厂商的 Agent 开始互相协作，AutoGen 归档、微软把两个框架合成了一个，"上下文工程"取代"提示词工程"成了新的核心话题。

**这个仓库的内容也跟着做了一次大更新。** 老版本停在 2024–2025 年的认知上，路线图里还有一半章节是空的。这次更新补齐了协议层、上下文工程、框架选型、多 Agent 协作和评估这五块，并把所有失效链接和过时推荐都清理了一遍。

我的教学理念没变：**先理解原理，再学框架；先动手写，再学理论。** 只有亲手用纯 Python 从零实现一个 Agent，你才能真正理解 LangGraph、Claude Agent SDK 这些框架在帮你做什么。否则，你只是在调 API，而不是在构建智能体。

2026 年发生的一件事更能说明这条路线的价值：**OpenAI 宣布 Agent Builder 于 2026 年 11 月 30 日退役**，官方建议需要继续以代码形式运行的工作流转用 Agents SDK。可视化平台会更迭，底层原理不会。

这个教程和其他教程最大的区别在于：它是**保姆级**的、**从零开始**的、**每一步都可运行**的中文内容。不会假设你已经懂了什么，不会跳过任何关键步骤，不会用一堆术语把你绕晕。每一行代码都有中文注释，每一个概念都有通俗的解释。

> **关于内容来源**：本项目主体为中文原创。2026-11 新增的第 9–13 章采用**转译 + 多来源整合**方式写作 —— 以英文一手资料为事实依据，用中文重新组织重写，并补充原创的解释、代码与练习。2026-12 新增的第14–19章为原创章节，涉及版本与 API 行为的表述均对照官方文档与发布记录核对：第14、16、17、18、19章的免密钥/真实 SDK 示例已实际运行，需要模型或外部服务的示例分别用本地 mock 验证；第15章示例仅用本地 mock 服务验证，未连接真实 Dify 实例；第18章示例 4 未用真实模型 API 运行，第19章未在具体 Host 中触发女娲生成技能（详见各章说明）。每一章章首都标注了来源，逐篇的来源、改动与原创部分说明见 **[SOURCES.md](SOURCES.md)**。

## 你将收获

- 🧠 理解 AI Agent 的核心原理（ReAct、工具调用、记忆系统、规划与反思）
- 💻 不依赖任何框架，用纯 Python 从零构建一个完整的 Agent
- 🔌 掌握 **MCP**，把工具做成即插即用、跨框架可复用的标准组件
- 🧮 掌握 **上下文工程**，让 Agent 连续工作几小时而不跑偏
- 🧭 看懂 **2026 框架全景**，按场景选型而不是背排行榜
- 🤝 理解 **A2A 协议**，让互相不透明的 Agent 安全协作
- 📊 建立 **评估与可观测性** 闭环，用 pass^k 而不是"感觉还行"来决定上线
- 🎯 每一步都有可运行的代码，跟着做就能学会

## 适合谁读

- 有基础 Python 能力的开发者（不需要 AI 背景）
- 想理解 Agent 原理但不想啃论文的工程师
- 想用 Agent 技术提升工作效率的产品经理/数据分析师
- 在校学生，想系统学习 AI Agent 技术
- **看过 2024–2025 年教程、想知道这两年到底变了什么的开发者**（直接从第 9 章开始读）

## 学习路线图

> 只想浏览章节文件？见 [docs/ 章节目录索引](docs/README.md)。

![学习路线图](docs/assets/fig-24-learning-roadmap.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```
第一部分        第二部分        第三部分            第四部分          第五部分          第六部分
 认知篇   ──→   构建篇   ──→  协议与上下文篇  ──→  框架与协作篇  ──→  评估与落地篇  ──→  实战加餐篇
理解本质      从零手写      MCP + 上下文工程     选型与多Agent      RAG + 综合项目     MCP + Skill 实战
 1-3章         4-8章           9-10章             11-12章           13-17章            18-19章
```

</details>

### 第一部分：认知篇 —— 理解 Agent 的本质

| 章节 | 标题 | 核心内容 | 状态 |
|------|------|----------|------|
| 第1章 | [什么是 AI Agent](docs/01-what-is-agent/README.md) | Agent 的定义、与 RL Agent 的术语辨析、核心能力、发展历程（含 2026 更新）、2026 热门术语速查表（1.6 节） | ✅ |
| 第2章 | [LLM 基础入门](docs/02-llm-basics/README.md) | LLM 原理、API 调用、Prompt Engineering | ✅ |
| 第3章 | [Agent 的核心组件](docs/03-agent-components/README.md) | 大脑（LLM）、工具（Tools）、记忆（Memory）、规划（Planning） | ✅ |

### 第二部分：构建篇 —— 从零构建 AI Agent

| 章节 | 标题 | 核心内容 | 状态 |
|------|------|----------|------|
| 第4章 | [手写第一个 Agent](docs/04-first-agent/README.md) | 基础 LLM 调用 → 添加工具 → ReAct 循环 | ✅ |
| 第5章 | [让 Agent 拥有记忆](docs/05-agent-memory/README.md) | 短期记忆、长期记忆、上下文管理 | ✅ |
| 第6章 | [让 Agent 使用工具](docs/06-agent-tools/README.md) | Function Calling、自定义工具、工具链 | ✅ |
| 第7章 | [让 Agent 学会规划](docs/07-agent-planning/README.md) | Plan-and-Solve、反思机制、自我纠错 | ✅ |
| 第8章 | [Agent 行为工程](docs/08-agent-behavior-engineering/README.md) | 技能即代码、反合理化、门控系统、子代理架构 | ✅ |

### 第三部分：协议与上下文篇 —— 2026 的新基本功 🆕

| 章节 | 标题 | 核心内容 | 状态 |
|------|------|----------|------|
| 第9章 | [MCP：让工具即插即用](docs/09-mcp/README.md) | Host/Client/Server、Tools/Resources/Prompts、2026-07-28 无状态规范、MRTR | ✅ 转译整合 |
| 第10章 | [上下文工程](docs/10-context-engineering/README.md) | 注意力预算、工具结果清理、压缩、结构化记事、子代理隔离、跨窗口接力 | ✅ 转译整合 |

### 第四部分：框架与协作篇 —— 选型与落地 🆕

| 章节 | 标题 | 核心内容 | 状态 |
|------|------|----------|------|
| 第11章 | [2026 Agent 框架全景与选型](docs/11-frameworks-2026/README.md) | 主流框架对照、AutoGen 归档等生态变动、按场景选型、活跃度自检脚本 | ✅ 整合 |
| 第12章 | [多 Agent 协作与 A2A 协议](docs/12-multi-agent-a2a/README.md) | 四种协作模式、Agent Card、Task 生命周期、三种协议绑定、A2UI/AG-UI | ✅ 转译整合 |

### 第五部分：评估与落地篇 —— 上线前后的功课

| 章节 | 标题 | 核心内容 | 状态 |
|------|------|----------|------|
| 第13章 | [Agent 评估与可观测性](docs/13-agent-evals/README.md) | pass@k vs pass^k、轨迹硬约束、LLM 裁判、评测仪器误差、OTel GenAI | ✅ 整合 |
| 第14章 | [LangGraph 实战](docs/14-langgraph/README.md) | StateGraph、Reducer、checkpointer 持久化、interrupt 人机协作、v2 流式 | ✅ 原创 |
| 第15章 | [Dify 与低代码平台](docs/15-dify/README.md) | Workflow/Chatflow、Docker Compose 自部署、Service API 阻塞与流式调用、DSL、许可证与取舍 | ✅ 原创 |
| 第16章 | [RAG 知识库 Agent](docs/16-rag-agent/README.md) | 切块与偏移、BM25 可解释基线、混合检索与 rerank、引用审计、检索/生成分层评估 | ✅ 原创 |
| 第17章 | [毕业项目：智能研究助手](docs/17-capstone/README.md) | 离线基线、引用审计与有限重试、Hit@3/MRR 回归、接 MCP 与 Skill 的架构、上线检查清单 | ✅ 原创 |

### 第六部分：实战加餐篇 —— 把工具和流程做成可复用的组件 🆕

| 章节 | 标题 | 核心内容 | 状态 |
|------|------|----------|------|
| 第18章 | [MCP 实战](docs/18-mcp-practice/README.md) | 用 Python SDK 2.3.0 写笔记服务器：Tools/Resources/Prompts、stdio 与 Streamable HTTP、错误语义、接入 Function Calling 循环、安全清单 | ✅ 原创 |
| 第19章 | [Agent Skills 实战](docs/19-skills-practice/README.md) | 规范字段与渐进披露、拆解女娲.skill 的 6 个设计、`skills-ref validate` 实测、标准库检查器、从零写自己的 Skill | ✅ 原创 |

> ✅ = 已完成 | 🚧 = 编写中 | ⏳ = 计划中（当前路线图第 1–19 章均已完成，没有占位文件）

## 每章包含什么

每一章都遵循统一的教学结构：

- **概念讲解**：用通俗的语言解释核心概念，配合图解，不堆砌术语
- **完整代码**：每一步都有可运行的 Python 代码，附详细中文注释
- **运行演示**：展示代码的运行过程和预期输出
- **动手练习**：每章末尾有分难度的练习题，附折叠式思路提示（不含完整答案）
- **踩坑记录**：记录常见错误和排查方法
- **来源声明**（转译章节）：章首标注一手来源与用途

## 仓库结构

![仓库结构](docs/assets/fig-25-repo-tree.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
awesome-ai-agent-learning/
├── README.md / README.en-US.md        # 项目首页：路线图、资源表、FAQ（中英双语）
├── docs/                              # 19 章教程正文，每章一个目录，编号即学习顺序
│   ├── README.md / README.en-US.md    # 章节目录索引（按六大部分分组）
│   └── 01-what-is-agent/ … 19-skills-practice/
│       ├── README.md                  # 中文原文（代码块带中文注释）
│       └── README.en-US.md            # 英文对照版（页首可切换）
├── code/                              # 57 个可运行脚本，由工具从中文文档抽取，勿手工编辑
├── tools/                             # 自检与代码抽取工具（check_repo.py、extract_code.py 等）
├── archive/                           # 历史资料归档（早期草稿，不作为现行教材）
├── SOURCES.md / SOURCES.en-US.md      # 逐篇来源、改动与验证记录
├── CONTRIBUTING.md / CONTRIBUTING.en-US.md  # 贡献规范
├── requirements.txt                   # Python 依赖
└── .github/                           # CI 工作流与 Issue/PR 模板
```

</details>

两条结构约定：**正文只改 `docs/`，`code/` 由 `python3 tools/extract_code.py` 重新生成**；章节目录保持平铺编号、不按主题再嵌套，让学习顺序一目了然、外部链接长期稳定。

## 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/2182977liu-bit/awesome-ai-agent-learning.git
cd awesome-ai-agent-learning

# 2. 安装依赖（Python 3.11+，MCP SDK 要求）
pip install -r requirements.txt

# 3. 配置 API Key（全项目统一这三个变量，支持任何 OpenAI 兼容接口）
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"
export MODEL="gpt-6.2-sol"

# 4. 开始学习！新手从第1章开始；有基础的可以直接跳到第9章看 2026 的新东西
```

**文档之外，还有一份能直接运行的代码。** [`code/`](code/README.md) 目录收录了 57 个示例脚本，由工具从各章 Markdown 中抽取生成，CI 保证两者永远一致：

```bash
# 不需要密钥就能跑的几个例子
python code/ch13_evals/pass_metrics.py        # 体会 pass@k 与 pass^k 的差距
python code/ch11_frameworks/check_repos.py    # 核查框架活跃度（需联网）
python code/ch16_rag/02_bm25_retriever.py     # BM25 检索，只用标准库
python code/ch17_capstone/01_research_core.py # 毕业项目的离线基线，只用标准库

# 改完文档后的自检（无需安装任何依赖）
python tools/check_repo.py
python tools/run_offline_examples.py   # 真跑免密钥离线示例（同样无需依赖）
```

## 2026 年，这几件事你必须知道

如果你上一次学 Agent 是在 2024–2025 年，下面五条会直接推翻旧认知。详细展开见对应章节。

| 变化 | 说明 | 详见 |
|------|------|------|
| **MCP 成了公共底座** | 2025-12 由 Anthropic 捐给 Linux Foundation 旗下 AAIF；2026-07-28 规范改为**无状态内核**，是诞生以来最大改版 | [第9章](docs/09-mcp/README.md) |
| **上下文工程取代提示词工程** | 更大的窗口解决不了注意力摊薄；清理、压缩、记事、隔离才是解法 | [第10章](docs/10-context-engineering/README.md) |
| **AutoGen 已归档** | 微软把 AutoGen 与 Semantic Kernel 合并为 Microsoft Agent Framework；新项目不要再选 AutoGen | [第11章](docs/11-frameworks-2026/README.md) |
| **A2A 让 Agent 互相协作** | 一周年时支持组织超 150 家；2026-08 加入 AAIF，与 MCP 成兄弟项目 | [第12章](docs/12-multi-agent-a2a/README.md) |
| **稳定性比能力上限更重要** | τ-bench 上平均成功率 >60% 的 Agent，pass^8 跌到 25% 以下 | [第13章](docs/13-agent-evals/README.md) |

## 推荐学习资源

以下资源均于 **2026-12-18** 通过 GitHub API 重新实测过状态（Star / 归档 / 最近推送）。

### 系统教程

| 项目 | 说明 | Star | 最近推送 | 链接 |
|------|------|------|---------|------|
| Datawhale Hello-Agents | 最系统的中文 Agent 教程 | 90.2k | 2026-12-16 | [GitHub](https://github.com/datawhalechina/hello-agents) |
| Microsoft AI Agents for Beginners | 微软官方 Agent 入门课程 | 83.4k | 2026-12-13 | [GitHub](https://github.com/microsoft/ai-agents-for-beginners) |
| GenAI Agents | 大量 Agent 实现合集 | 25.3k | 2026-11-24 | [GitHub](https://github.com/NirDiamant/GenAI_Agents) |
| AI Agents From Scratch | 从零构建 Agent，无框架依赖 | 4.9k | 2026-12-14 | [GitHub](https://github.com/pguso/ai-agents-from-scratch) |

### 协议与标准（2026 新增，优先读）

| 项目 | 说明 | Star | 最近推送 | 链接 |
|------|------|------|---------|------|
| MCP 规范 | 工具连接标准，2026-07-28 版 | 10.0k | 2026-12-18 | [GitHub](https://github.com/modelcontextprotocol/modelcontextprotocol) |
| MCP Python SDK | 官方 Python 实现（v2 API） | 25.2k | 2026-12-18 | [GitHub](https://github.com/modelcontextprotocol/python-sdk) |
| MCP Servers | 官方与社区 Server 合集 | 93.0k | 2026-12-18 | [GitHub](https://github.com/modelcontextprotocol/servers) |
| A2A 协议 | Agent 间互操作标准 | 27.0k | 2026-12-16 | [GitHub](https://github.com/a2aproject/A2A) |
| Agent Skills 规范 | 可复用 Agent 专长的开放格式 | 28.2k | 2026-11-04 | [GitHub](https://github.com/agentskills/agentskills) |
| AGENTS.md | 引导编码 Agent 的开放格式 | 26.1k | 2026-09-10 | [GitHub](https://github.com/agentsmd/agents.md) |
| Agentic AI Foundation | MCP / A2A / Agent Skills 的中立治理之家 | — | — | [官网](https://aaif.io/) |

### 框架

| 项目 | 说明 | Star | 最近推送 | 链接 |
|------|------|------|---------|------|
| LangGraph | 图编排 + 持久化，复杂有状态流程首选 | 46.5k | 2026-12-18 | [GitHub](https://github.com/langchain-ai/langgraph) |
| LangChain | 集成目录最广的 LLM 应用框架 | 150.9k | 2026-12-18 | [GitHub](https://github.com/langchain-ai/langchain) |
| Deep Agents | 长任务 harness，内置上下文管理 | 32.1k | 2026-12-18 | [GitHub](https://github.com/langchain-ai/deepagents) |
| OpenAI Agents SDK | 轻量原语 + handoffs + guardrails | 31.3k | 2026-12-18 | [GitHub](https://github.com/openai/openai-agents-python) |
| Claude Agent SDK | Claude Code 同款 agent loop | 8.8k | 2026-12-17 | [GitHub](https://github.com/anthropics/claude-agent-sdk-python) |
| CrewAI | 角色化多 Agent，原型最快 | 62.0k | 2026-12-18 | [GitHub](https://github.com/crewAIInc/crewAI) |
| Google ADK | 多语言、多模态、A2A 支持最深 | 22.7k | 2026-12-18 | [GitHub](https://github.com/google/adk-python) |
| Microsoft Agent Framework | AutoGen + Semantic Kernel 的官方继任者 | — | — | [官方文档](https://learn.microsoft.com/agent-framework/) · [Go 版](https://github.com/microsoft/agent-framework-go) |
| Pydantic AI | 类型安全 Python Agent | 21.8k | 2026-12-18 | [GitHub](https://github.com/pydantic/pydantic-ai) |
| smolagents | 极简 code-agent，适合读源码学习 | 30.9k | 2026-12-17 | [GitHub](https://github.com/huggingface/smolagents) |
| Mastra | TypeScript 全栈 Agent 框架 | 30.3k | 2026-12-18 | [GitHub](https://github.com/mastra-ai/mastra) |
| Dify | 开源 LLM 应用开发平台 | 163.3k | 2026-12-18 | [GitHub](https://github.com/langgenius/dify) |
| ⚠️ Microsoft AutoGen | **已归档（只读）**，新项目请改用 Microsoft Agent Framework | 62.0k | 2026-11-12 | [GitHub](https://github.com/microsoft/autogen) |
| MetaGPT | 多 Agent 元编程框架（更新已放缓） | 71.8k | 2026-01-21 | [GitHub](https://github.com/FoundationAgents/MetaGPT) |
| Langchain-Chatchat | 中文知识库问答（近一年未更新，谨慎选用） | 38.7k | 2025-11-10 | [GitHub](https://github.com/chatchat-space/Langchain-Chatchat) |

### 记忆、评估与可观测性（2026 新增）

| 项目 | 说明 | Star | 最近推送 | 链接 |
|------|------|------|---------|------|
| Mem0 | Agent 记忆层 | 70.7k | 2026-12-16 | [GitHub](https://github.com/mem0ai/mem0) |
| Letta | 有状态 Agent 服务 | 25.8k | 2026-10-18 | [GitHub](https://github.com/letta-ai/letta) |
| DeepEval | LLM / Agent 评测框架 | 20.3k | 2026-12-15 | [GitHub](https://github.com/confident-ai/deepeval) |
| Arize Phoenix | 追踪与评估 | 12.7k | 2026-12-18 | [GitHub](https://github.com/Arize-ai/phoenix) |
| OpenLLMetry | 基于 OpenTelemetry 的 LLM 埋点 | 7.6k | 2026-12-17 | [GitHub](https://github.com/traceloop/openllmetry) |
| τ²-bench | 多轮带政策约束的 Agent 基准 | 2.6k | 2026-12-17 | [GitHub](https://github.com/sierra-research/tau2-bench) |

**收录标准**：本表只收**公开可验证、对学习者有直接帮助**的教学项目或开源代码库——能读到源码、能复现、不是纯导流页。第三方 Skill/工具市场、需付费才能看到内容的平台、以推广为目的的投稿不在收录范围。如果你觉得有项目符合以上标准，欢迎提交 PR 说明它解决什么问题、怎么复现。

**状态标注约定**：Star 是历史累积，`archived` 和最近推送日期才反映当下状态。本表如实标注归档与停更项目，不做隐去。你可以用[第11章的脚本](docs/11-frameworks-2026/README.md)自己复查。

## 常见问题

**需要什么基础？**

只需要 Python 基础就够了。如果你能写简单的 Python 函数、理解列表和字典，就可以开始学习。不需要任何 AI 或机器学习背景。注意第 9 章的 MCP SDK 要求 **Python 3.11+**。

**需要付费 API 吗？**

不需要。教程支持多种 LLM 服务商，你可以使用 DeepSeek、通义千问等提供的免费额度来完成练习。有 OpenAI 的 API Key 也可以直接用。

**我看过 2024–2025 年的 Agent 教程，还需要从头读吗？**

不用。第 1–8 章是原理与手写实现，这部分知识没有过时。你可以直接从**第 9 章**开始，补上 MCP、上下文工程、框架选型、A2A 和评估这五块 2026 的新内容。

**代码能在本地运行吗？**

分两层说，不含糊：

- **有机制保障的部分**：CI 对全部 186 个文档代码块（中英合计）和 `code/` 下 57 个脚本做语法编译检查，校验文档与代码同步、内部链接与页内锚点有效、配置约定统一，并**真跑白名单里的 17 个免密钥离线示例**（独立临时目录、无密钥、无联网）。每次 push 和 PR 都会跑。
- **没有机制保障的部分**：CI **不会**真的调用 LLM API 或启动服务去执行这些脚本（那需要密钥和外部服务）。所以"在你的环境上一次跑通"仍需自己验证。

遇到跑不通的情况请提 Issue，附上章节、报错和你的环境 —— 我们不会把"未验证"说成"已验证"。配置约定见 [code/README.md](code/README.md)。

**还有没写完的章节吗？**

当前路线图第 1–19 章均已完成，没有计划中的占位章节。如果你发现断链、空文件或与实际不符的表述，欢迎提 Issue。

**这里的"Agent"和"规划"跟强化学习里的是同一个意思吗？**

不是。RL 里的 agent 指 MDP 中与环境交互的抽象决策主体，planning 指在已知环境模型下搜索最优动作序列；本教程的 AI Agent 是"LLM 作为决策核心"的实现，规划指任务分解与步骤生成，没有显式环境模型、也不保证最优。完整辨析和术语对照表见[第1章 1.2 / 1.4 节](docs/01-what-is-agent/README.md)。

**转译的内容会不会失真？**

每章章首都列了一手来源，[SOURCES.md](SOURCES.md) 逐篇记录了来源、改动和原创部分。协议字段名、枚举值、版本号一律核对官方规范；二手来源与官方冲突时以官方为准，并在正文写明冲突（例如 A2A 版本号那处）。厂商观点会明确标注，不当作行业标准。

**如何参与贡献？**

欢迎提交 Issue 报告问题或建议，也欢迎直接提 PR。详见下方[贡献指南](#贡献指南)。

## 贡献指南

**完整的贡献规范见 [CONTRIBUTING.md](CONTRIBUTING.md)**，里面写清了本地自检、配置约定、代码同步机制和转译登记要求。最常用的几种方式：

- **提交 Issue**：发现错误、有改进建议、或想请求新内容（已有错误报告和资源推荐两套模板）
- **提交 PR**：修复 Bug、优化代码、补充内容、翻译文档
- **编写新章节**：先开 Issue 讨论大纲，确认后开始编写
- **补充踩坑记录与评测集**：这是对本项目最有价值的贡献之一
- **转译投稿**：请一并提交来源链接与许可说明，并在 [SOURCES.md](SOURCES.md) 登记

提交前跑一下自检，能省去大部分来回：

```bash
python tools/check_repo.py
```

## 更新日志

| 日期 | 内容 |
|------|------|
| 2026-12-21 | **手绘图补全至 26 张**：首页学习路线图（fig-24）、仓库结构树（fig-25）、第8章控制器-子代理模式（fig-26）三处剩余 ASCII 图替换为手绘 PNG，中英同步嵌入、原 ASCII 折叠保留；至此现行教材的图形代码块全部手绘化，`tools/diagrams/` 源 JSON 扩至 26 个 |
| 2026-12-18 | **五项深度优化**：① CI 新增“真跑免密钥离线示例”步骤（`tools/offline_examples.json` 白名单 17 个，独立临时目录、无密钥、无联网，全部实测通过）；② 第1、3、6、7、8、17章补齐踩坑记录（中英），并修正第6章代码执行器“安全执行”的夸大表述（子进程+超时不是沙箱）；③ 第4–8章中英新增折叠式页内目录，`check_repo` 新增页内锚点校验（slug 规则经 GitHub 官方渲染 API 对 1191 个标题逐一校准）；④ 全部 19 章练习题新增折叠式思路提示（中英，共 56 条/语言，不给完整答案）；⑤ 新增 dependabot 每周依赖巡检，仓库 topics 扩至 20 个、简介更新 |
| 2026-12-18 | **全站体检与结构优化**：早期草稿 docx 移入 `archive/` 并附归档说明；新增 `docs/` 章节目录索引（中英）与根 README“仓库结构”说明；修复第1–14章及 SOURCES/CONTRIBUTING/code 共 17 个英文页页首“简体中文”不可点击的问题，统一英文根 README 切换样式；第13章“接下来学什么”改为指向已成稿的第14–17章并补下一章导航；全仓库 130 个外链复核（占位符与动态徽章除外），未发现失效链接 |
| 2026-12-18 | **完成路线图剩余全部章节，并新增 MCP 实战与 Agent Skills 实战**（中英双语）：第16章《RAG 知识库 Agent》（切块器、纯标准库 BM25、引用审计问答；示例 1–2 实测，示例 3 仅本地 mock）；第17章《毕业项目：智能研究助手》（离线抽取式基线、引用审计失败重试循环、Hit@3/MRR 评测；示例 1、3 实测，示例 2 仅本地 mock）；第18章《MCP 实战》（基于 mcp 2.3.0 的笔记服务器、stdio/Streamable HTTP 客户端、接入 Function Calling 循环；示例 1–3 用真实 SDK 实测，示例 4 用真实 SDK + mock 模型）；第19章《Agent Skills 实战》（拿女娲.skill 拆解 6 个设计，实测官方 `skills-ref validate` 与女娲 `quality_check.py`，标准库检查器）；`code/` 扩至 57 个脚本（新增 `ch16_rag/`、`ch17_capstone/`、`ch18_mcp/`、`ch19_skills/`）；`PLANNED_DIRS` 清空，路线图第1–19章全部 ✅；来源与验证边界登记进 SOURCES |
| 2026-12-18 | **新增第15章《Dify 与低代码平台》**（中英双语）：Workflow / Chatflow、Dify DSL 与 `.ifpkg` 应用包、Docker Compose 自部署、Service API 阻塞与流式两种调用（2 个只用标准库的示例脚本，已用本地 mock 服务验证请求与解析，未接真实 Dify 实例）、1.21.0 新特性与破坏性变更、修改版 Apache 2.0 许可证边界、低代码与代码优先的取舍；`code/ch15_dify/` 新增脚本；路线图第15章状态改为 ✅；来源登记进 SOURCES |
| 2026-12-17 | **第1章新增 1.6 节“2026 热门 Agent 术语速查表”**（中英双语，原 1.6–1.8 顺延为 1.7–1.9）；**全仓库模型引用刷新**：第2章常见模型表与平台配置表、第5章上下文窗口表、第4章踩坑说明更新至 2026-12 各厂商官方文档版本，各章代码默认 `MODEL` 由 `gpt-4o-mini` 改为 `gpt-6.2-sol`（第8章由 `gpt-4o` 改为 `gpt-6.3-astra`），DeepSeek 改用 `deepseek-flash`（旧名 `deepseek-chat` 已于 2026-07-24 停用），来源与核对日期登记在 SOURCES |
| 2026-12-17 | **新增第14章《LangGraph 实战》**（中英双语）：State / Reducer / 超步、checkpointer 与 `thread_id`、`interrupt()` + `Command(resume=...)` 人机协作、手搭 ReAct 图、`version="v2"` 流式；3 个示例脚本登记进 `code/ch14_langgraph/`（其中 2 个无需密钥、已在 langgraph 1.3.4 实测，3 号示例用脚本化假模型验证）；路线图第14章状态改为 ✅；来源与验证说明同步登记进 SOURCES |
| 2026-12-14 | **全站英文版**：第 1–13 章新增 `README.en-US.md`（中文原文保留，页首加语言切换），新增 `SOURCES.en-US.md`、`CONTRIBUTING.en-US.md`、`code/README.en-US.md` 与英文 Issue/PR 模板；英文版正文、代码注释与提示词一并译为英文，`code/` 下脚本仍由中文文档生成（保留中文注释） |
| 2026-11-23 | **工程化**：新增 `code/`（41 个可运行脚本，由文档自动生成）、CI 自检 workflow、`tools/` 检查脚本、`CONTRIBUTING.md`、Issue/PR 模板；修复第8–13章环境变量三套写法导致的运行失败，全仓库统一为 `API_KEY`/`BASE_URL`/`MODEL` |
| 2026-11-23 | 新增第 9–12 章与评估章（MCP / 上下文工程 / 框架全景 / A2A / 评估）；更新第1章发展历程至 2026；重排路线图并修复全部断链；按 GitHub API 实测更新资源表（标注 AutoGen 归档、移除失效链接）；新增 SOURCES.md 与 requirements.txt |
| 2025 及更早 | 第 8 章 Agent 行为工程；Agent 与 RL 的术语辨析、资源收录标准；重写为原创中文教程 |

## 致谢

感谢开源社区和所有优秀的教学项目。特别感谢 Datawhale、Microsoft、LangChain 社区在 AI 教育领域的持续投入，以及 Anthropic、Google、Linux Foundation / AAIF 在开放协议上的工作 —— 本次更新中第 9–13 章的事实依据大量来自他们公开的规范与工程博客，具体出处见 [SOURCES.md](SOURCES.md)。也感谢每一位阅读、提建议、提交贡献的你。

## 许可证

本项目基于 [MIT License](LICENSE) 开源，你可以自由使用、修改和分发。转译与整合部分的来源署名见 [SOURCES.md](SOURCES.md)。

## 关于作者

**青松与桑叶** —— 一个热爱 AI 技术的开发者，相信最好的学习方式是动手实践。写这个教程的初衷很简单：希望让每一个想学 Agent 的人都能找到一条清晰、可操作的学习路径。如果你在学习过程中有任何问题，欢迎通过 GitHub Issue 与我交流。

---

## ⭐ Star 增长曲线

如果这个教程对你有帮助，欢迎点一个 ⭐ —— 每一颗星都是持续更新的动力，也能让更多学习者看到这个项目。

<div align="center">

[![Star History Chart](https://api.star-history.com/svg?repos=2182977liu-bit/awesome-ai-agent-learning&type=Date)](https://star-history.com/#2182977liu-bit/awesome-ai-agent-learning&Date)

</div>

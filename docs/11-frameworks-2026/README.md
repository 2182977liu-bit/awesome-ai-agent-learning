# 第11章：2026 Agent 框架全景与选型

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（整合 + 转译）**
> 本章是**多来源整合**：把下列英文评测与官方文档的观点交叉比对后用中文重写，并剔除了互相矛盾或无法验证的说法。
> 表格中的 Star 数、归档状态、最近推送日期，是作者于 **2026-12-18** 通过 GitHub API 复测所得，不是引用二手数字。
>
> | 来源 | 用途 |
> |------|------|
> | [LangChain：The best AI agent frameworks in 2026](https://www.langchain.com/resources/ai-agent-frameworks) | 框架分类与生态定位（注意：出自 LangChain 官方，有立场） |
> | [Splunk：Top Agent Frameworks To Use in 2026](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html) | 各框架架构与版本演进 |
> | [BetterClaw：Best AI Agent Frameworks 2026（11月更新）](https://www.betterclaw.io/blog/ai-agent-frameworks) | 选型速查、Agent Builder 退役消息 |
> | [CannyForge：The State of Agent Frameworks — A 2026 Survey](https://cannyforge.dev/the-state-of-agent-frameworks-2026/) | MCP 支持度、上手成本对比 |
> | [Gamut：Best AI Agent Frameworks in 2026](https://www.gamut.so/blog/best-ai-agent-frameworks-2026) | 语言支持与许可对照 |
> | GitHub API 实测 | Star / 归档 / 最近推送 |
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 11.1 先说结论：框架不是必需品

你在第4–10章已经徒手实现了一个完整 Agent。**那才是你的护城河。**

框架的价值只有三条：

1. **省掉重复劳动** —— 重试、流式、并发、持久化，这些你不想再写一遍
2. **提供你没想到的能力** —— 断点续跑、人机协作中断、分布式执行
3. **接入生态** —— 几百个现成集成、可观测性平台、部署托管

框架的代价也很实在：**多一层抽象，就多一层出问题时要穿透的东西。**

所以本章的目标不是"教你背排行榜"，而是让你能回答一个问题：

> **我这个场景，到底需不需要框架？需要的话，需要它帮我做哪件事？**

---

## 11.2 2026 年的生态发生了什么

如果你上一次看 Agent 教程是在 2024–2025 年，下面这几条会直接推翻你的旧认知。

### ① AutoGen 已经归档

**这是本章最重要的一条事实。** 微软的 AutoGen 仓库在 GitHub 上已标记为 **archived（归档，只读）**。作者于 2026-11-23 通过 GitHub API 核实：`microsoft/autogen` 的 `archived` 字段为 `true`；2026-12-15、2026-12-16 与 2026-12-18 复查仍为 `true`。

微软把 AutoGen 和 Semantic Kernel 合并成了 **Microsoft Agent Framework** —— 继承 AutoGen 的事件驱动 actor 内核，加上 Semantic Kernel 的企业级管线，工作流由带类型边的 executor 组成、按超步（superstep）执行。（[来源](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html)）

**对你的影响**：网上大量"多 Agent 教程"仍在教 AutoGen。它们不是错的，但**你在新项目里不该再选它**。老项目应评估迁移到 Microsoft Agent Framework。

> 教学提示：判断一个开源项目是否还活着，看三个字段就够了 —— `archived`、`pushed_at`、Issue 响应速度。本章末尾给了可直接运行的核查脚本。

### ② MCP 成了所有框架的公共底座

MCP 在 2025 年 12 月被 Anthropic 捐给 Linux Foundation 旗下的 Agentic AI Foundation，现在是中立治理的开放标准。（[来源](https://blog.modelcontextprotocol.io/)）

结果是：**你的工具集成变得可移植了。** 给内部 API 写一个 MCP Server，它能在任何支持 MCP 的框架上工作。（[来源](https://www.gamut.so/blog/best-ai-agent-frameworks-2026)）

这条改变了选型的权重：**既然工具层已经标准化，框架锁定的风险就比以前小了。** 你换框架时，最贵的那部分资产（工具集成）不用重写。

### ③ 出现了"Agent Harness"这一层

2026 年多了一个新分类：**harness（马具/挽具）**，指开箱即用的长任务执行外壳，自带规划、上下文管理、子代理编排。代表是 LangChain 的 **Deep Agents**。（[来源](https://www.langchain.com/resources/ai-agent-frameworks)）

它和"框架"的区别：框架给你积木，harness 给你一台装好的机器。第10章讲的那些上下文工程手段，harness 帮你内置了。

### ④ 可视化搭建在退潮，代码优先在回归

一个标志性事件：**OpenAI 宣布 Agent Builder 于 2026 年 11 月 30 日退役**，官方建议需要继续以代码形式运行的工作流转用 Agents SDK，无代码需求转用 ChatGPT 里的 Workspace Agents。（[来源](https://www.betterclaw.io/blog/ai-agent-frameworks)）

这印证了本教程从第1章就坚持的路线：**先理解原理、先动手写代码。** 可视化平台会更迭，底层原理不会。

---

## 11.3 主流框架横向对照

下表的 Star / 归档 / 最近推送为 **2026-12-18 GitHub API 复测值**；架构与定位来自上表所列来源。

| 框架 | 语言 | 编排模型 | Star | 最近推送 | 许可 | 最适合 |
|------|------|---------|------|---------|------|--------|
| **LangGraph** | Python / TS | 有向图 + 状态机，支持环 | 46.5k | 2026-12-18 | MIT | 需要精确控制流、持久化、断点续跑的复杂有状态流程 |
| **LangChain** | Python / TS | 组件 + 集成层 | 150.9k | 2026-12-18 | MIT | 需要最广集成目录、快速原型 |
| **Deep Agents** | Python / TS | Agent harness | 32.1k | 2026-12-18 | 见仓库 | 长时运行的研究/编码任务，想直接要上下文管理 |
| **OpenAI Agents SDK** | Python / TS | 轻量 agent loop + handoffs | 31.3k（Py） | 2026-12-18 | MIT | OpenAI 为主、要极简抽象和干净的代理交接 |
| **Claude Agent SDK** | Python / TS | 自治循环 + Skills + 子代理 | 8.8k（Py） | 2026-12-17 | MIT | 长时编码、OS 级自动化、深度用 MCP |
| **CrewAI** | Python | 角色化 crew + Flows | 62.0k | 2026-12-18 | MIT | 用"一支专家团队"建模，最快的多 Agent 原型 |
| **Microsoft Agent Framework** | .NET / Python / Go | 图 + 会话式，超步执行 | Go 版 0.7k | 2026-12-18 | MIT | Azure / .NET 体系，AutoGen 与 Semantic Kernel 的官方继任者 |
| **Google ADK** | Python / Go / Java / Kotlin / TS | 2.0 起改为图执行引擎 | 22.7k（Py） | 2026-12-18 | Apache-2.0 | GCP 原生、多模态、多语言团队；A2A 支持最深 |
| **Pydantic AI** | Python | 类型安全 agent + 持久执行 | 21.8k | 2026-12-18 | MIT | 已经在用 Pydantic、想要类型安全和轻松换模型 |
| **Mastra** | TypeScript | 可视化 IDE + agent 原语 | 30.3k | 2026-12-18 | 见仓库 | TS 全栈团队 |
| **smolagents** | Python | 极简 code-agent | 30.9k | 2026-12-17 | Apache-2.0 | 想读懂全部源码、教学与轻量场景 |
| **Strands（AWS）** | Python | harness SDK | 9.5k | 2026-12-18 | Apache-2.0 | AWS 体系 |
| ~~AutoGen~~ | Python / .NET | 会话式多 Agent | 62.0k | **已归档** | CC-BY-4.0 | ❌ 新项目不要选，迁移到 MS Agent Framework |

> ⚠️ **关于评分**：网上不少"2026 框架排行榜"给出 9.4 分、8.5 分这类精确评分。本章**不采纳**这些数字 —— 它们出自各家自己的评测口径，样本、任务集、打分权重都不透明，跨文章不可比。本表只保留**可验证的客观字段**和**有明确出处的定性判断**。

### 几个值得单独说的演进

- **Google ADK 2.0**（Python 2026 年 5 月、Go 6 月）是真正的架构变更：从层级式 agent executor 改成了**图执行引擎**，agent、tool、function 都作为图节点被求值。它也是 A2A 支持最深的框架 —— 毕竟协议是 Google 写的。（[来源](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html)）
- **OpenAI Agents SDK** 2025 年 3 月作为 Swarm 的生产版继任者出现，三个核心概念是 agents / handoffs / guardrails；2026 年 4 月加入了原生沙箱层，用于会执行代码的 Agent。（[来源](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html)）它现在通过 LiteLLM 支持 100+ 模型，不再是 OpenAI 独占。
- **LangGraph** 的定位是"低层编排框架与运行时"，主打持久执行、持久化、流式和人机协作。它存在的理由很朴素：**链式流水线不能循环，而 Agent 需要循环。**（[来源](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html)）

### LangGraph 1.3（2026 年 12 月）：三件会直接影响你写代码的事

本节事实来自 LangGraph 官方仓库的 Releases 与 PR 原文，以及 PyPI 包元数据。**作者未在本机安装运行验证**，只核对了版本号、`requires_python` 与官方文字说明（2026-12-16 纠错审查在 Python 3.12 + langgraph 1.3.3 上实际安装，复现了第 2 条里 v3 事件流会发出弃用警告这一点；其余条目未做运行时验证）。

1. **Python 3.10 支持已移除，环境必须 3.11+。** langgraph 1.3.0 于 2026-12-08 上传 PyPI，1.3.1 / 1.3.2 于 12-10、1.3.3 于 12-12 发布（[Releases](https://github.com/langchain-ai/langgraph/releases)）。PyPI 上 `langgraph` 1.3.3、`langgraph-checkpoint` 4.4.0、`langgraph-sdk` 0.4.17 的 `requires_python` 都是 `>=3.11`。还在用 Python 3.10 的环境，升级前要先换解释器。
2. **v3 事件流被弃用，官方计划在 1.4.0 移除。** 1.3.3 起，`stream_events(version="v3")` 与 `astream_events(version="v3")` 每次调用都会在调用处发出 `LangGraphDeprecatedSinceV13` 警告（它是 `DeprecationWarning` 的子类，**不是抛异常**，调用照常返回；Python 默认会忽略非 `__main__` 模块里的 `DeprecationWarning`，测试里请用 `warnings.catch_warnings` 或 `pytest.warns` 捕获。见 [PR #10137](https://github.com/langchain-ai/langgraph/pull/10137)，已在 langgraph 1.3.3 源码与运行时核实）；官方替代是 `stream()` / `astream()` 配 `stream_mode` 与 `version="v2"`，迁移指南见 [event-streaming 迁移页](https://docs.langchain.com/oss/python/migrate/event-streaming)。同一批改动里，SDK 的 `client.threads.stream()` 也被弃用、计划在 `langgraph-sdk` 0.5.0 移除，替代为 `client.runs.stream()` / `client.runs.join_stream()` / `client.threads.join_stream()`（[PR #10138](https://github.com/langchain-ai/langgraph/pull/10138)）。注意：用 `compile(transformers=...)` 编译的图不会告警。
3. **TranscriptChannel：消息列表不再整份写进每个 checkpoint。** 这是一个 beta 通道（[PR #10089](https://github.com/langchain-ai/langgraph/pull/10089)，2026-12-10 合入，1.3.2 起接入 Pregel），它通过 saver 的 transcript API 把消息列表存成只追加的 transcript：checkpoint 里只留一个指针 `_TranscriptRef(transcript_id, head)`，每条消息只写一次 `_TranscriptEntry(seq, message_id, value)`。节点看到的列表与 `add_messages` 一致，`Overwrite` 仍然整份替换；没有非空字符串 `id` 的消息会抛 `InvalidUpdateError`；如果一次写入后列表没有变化，它不会像 `BinaryOperatorAggregate` 那样产生新版本。

> **厂商公告（不是行业标准）**：langgraph-cli 0.5.2（2026-12-15）为 `langgraph up` 加了弃用警告，指向 `langgraph dev`（需 `langgraph-api` ≥ 0.19.0）或 `langgraph build` + LangSmith / 独立部署，并提示自 2027-01-04 起 `up` 的使用按自托管独立 Agent Server 计费（[PR #10110](https://github.com/langchain-ai/langgraph/pull/10110)）。这是 LangChain 对自家产品线的调整，与其他框架无关。

**对学习者的影响**：本教程[第 14 章](../14-langgraph/README.md)（LangGraph 实战）以 1.3.x 的 API 为准，也就是 `stream(stream_mode=..., version="v2")` 这一套，而不是 v3 事件流。

---

## 11.4 按场景选型（而不是按分数）

下面这张表比任何排行榜都实用。先找到你的场景，再看候选。

| 你的场景 | 首选 | 理由 |
|---------|------|------|
| 学习原理、想读懂每一行 | **不用框架**（本教程第4–10章）或 smolagents | 抽象层越少，学得越透 |
| 复杂有状态流程，要断点续跑、人工审批 | **LangGraph** | 图 + 持久化就是为这个设计的 |
| 长时研究/编码，不想自己写上下文管理 | **Deep Agents** 或 **Claude Agent SDK** | harness 内置第10章那些手段 |
| 已在 OpenAI 生态，要语音/实时 | **OpenAI Agents SDK** | handoff 天然映射"打断 + 转专家" |
| 多模态重、GCP 原生、多语言团队 | **Google ADK** | 原生双向音视频 + 五种语言 |
| .NET / Azure / 需要企业治理 | **Microsoft Agent Framework** | 官方继任者，企业管线完整 |
| 用"一支专家团队"建模业务 | **CrewAI** | 角色化建模最直观，原型最快 |
| Python 类型安全、要频繁换模型 | **Pydantic AI** | 类型即契约 |
| TypeScript 全栈 | **Mastra** | TS 一等公民 |
| 只想给内部 API 加一层 Agent 能力 | **先写 MCP Server**（第9章） | 工具标准化后，框架随时可换 |

### 三条选型原则

1. **先问"要不要"，再问"选哪个"。** 如果你的 Agent 只有 3 个工具、5 轮以内交互，第4章那 100 行代码就是最好的框架。
2. **把赌注押在协议上，而不是框架上。** MCP 工具、A2A 接口是跨框架资产；框架特有写法不是。
3. **看活跃度，不看 Star。** Star 是历史累积，`pushed_at` 和 `archived` 才是当下状态。AutoGen 有 6.2 万 Star，但它已经归档了。

---

## 11.5 动手：自己核查一个框架还活着没

与其相信任何教程（包括本章），不如自己查。这段代码可以直接跑：

```python
# check_repos.py —— 核查候选框架的真实状态
# 需要环境变量 GITHUB_TOKEN（可选，不设置也能跑，只是有速率限制）
import json
import os
import urllib.request

REPOS = [
    "langchain-ai/langgraph",
    "langchain-ai/deepagents",
    "openai/openai-agents-python",
    "anthropics/claude-agent-sdk-python",
    "crewAIInc/crewAI",
    "google/adk-python",
    "pydantic/pydantic-ai",
    "microsoft/autogen",          # 对照组：已归档
    "modelcontextprotocol/python-sdk",
]


def fetch(repo: str) -> dict:
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}",
        headers={"User-Agent": "framework-check"},
    )
    token = os.getenv("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


print(f"{'仓库':<42}{'Star':>8}  {'归档':<6}{'最近推送':<12}")
print("-" * 74)
for repo in REPOS:
    try:
        d = fetch(repo)
        flag = "⚠️是" if d["archived"] else "否"
        print(
            f"{d['full_name']:<42}{d['stargazers_count']:>8}  {flag:<6}{d['pushed_at'][:10]:<12}"
        )
    except Exception as exc:
        print(f"{repo:<42}  查询失败：{exc}")
```

预期输出（数值会随时间变化，归档状态是关键）：

```
仓库                                          Star  归档    最近推送
--------------------------------------------------------------------------
langchain-ai/langgraph                       46376  否     2026-12-15
...
microsoft/autogen                            62000  ⚠️是   2026-11-12
```

**把这段代码加进你的技术选型流程。** 它比读十篇评测都管用。

---

## 11.6 从手写 Agent 迁移到框架：一个对照

假设你要把第7章的 Plan-and-Solve Agent 换成框架实现，对应关系是这样的：

| 你手写的部分 | 框架里对应什么 |
|-------------|---------------|
| `messages` 列表 | State / Session / Memory |
| `for _ in range(max_turns)` 循环 | Agent loop / 图的环 |
| `tools_map` 映射表 | Tool 注册 / MCP 接入 |
| `if not msg.tool_calls: break` | 终止条件 / END 节点 |
| 第7章的计划-执行两段 | 图的两个节点 + 条件边 |
| 第10章的压缩与记事 | 上下文管理策略 / checkpointer |
| 出错重试 | 内置重试与错误边 |

**看懂这张表，你就不会再被任何框架的术语吓住了** —— 它们全都在实现你已经写过的东西。

---

## 11.7 踩坑记录

**坑1：照着 2025 年的教程选了 AutoGen**

仓库已归档。新项目改用 Microsoft Agent Framework，老项目评估迁移。

**坑2：拿不同文章的"评分"直接比大小**

9.4 分和 8.5 分来自不同评测口径，不可比。只看可验证字段 + 自己跑一遍最小用例。

**坑3：为了用框架而用框架**

3 个工具的场景套一层图编排，调试成本反而高于收益。先问"要不要"。

**坑4：把业务逻辑写进框架特有 API，换框架时全废**

把核心逻辑写成普通 Python 函数，框架只做编排。工具走 MCP。这样换框架只改胶水层。

**坑5：只看 Star 不看维护状态**

`archived` 和 `pushed_at` 才是当下事实。用 11.5 的脚本查。

**坑6：忽略许可差异**

MIT / Apache-2.0 / 自定义许可（GitHub API 返回 `NOASSERTION`）在商用合规上差别很大。表中已标注，落地前请自行确认仓库 LICENSE 原文。

---

## 11.8 动手练习

### 练习1：跑一遍健康检查（难度：简单）

运行 11.5 的脚本，把结果和你正在考虑的框架对照。找出至少一个"Star 很高但已经不活跃"的项目。

### 练习2：同一个 Agent 写两遍（难度：中等）

用第4章的手写方式和你选的一个框架，各实现一遍"查天气 + 订提醒"的两工具 Agent。记录：代码行数、调试耗时、你能看懂的比例。

写一段结论：这个场景值得上框架吗？

### 练习3：设计一次"可迁移"架构（难度：困难）

设计一个 Agent 项目结构，要求：换掉编排框架时，工具层和业务逻辑层**一行都不用改**。画出目录结构并说明每层的职责边界。

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：重点看 pushed_at 与 archived 两列而不是 Star；AutoGen 就是现成的“高 Star 但已归档”例子。
- **练习2**：三项指标如实记录；如果框架版省不了多少事、源码又看不懂，这个场景就不值得上框架。
- **练习3**：分三层：工具层（纯函数+schema）、业务层（领域规则）、编排层（框架胶水）；编排层只调用下两层的接口。

</details>


---

## 11.9 小结

| 知识点 | 核心内容 |
|--------|---------|
| **框架的价值** | 省重复劳动、给你没想到的能力、接生态 |
| **2026 四大变动** | AutoGen 归档、MCP 成公共底座、harness 层出现、可视化搭建退潮 |
| **选型方法** | 先问要不要 → 按场景匹配 → 查活跃度而非 Star |
| **抗锁定策略** | 赌协议（MCP / A2A），不赌框架 API |
| **自证能力** | 用 GitHub API 自己核查，别信任何二手排行榜 |

一句话总结：

> **框架会换，协议会长存，而你手写过一遍的那份理解，谁也拿不走。**

---

## 下一章预告

单个 Agent 再强，也有边界：它不该知道另一个部门的内部逻辑，也不该跨公司共享自己的记忆和工具。

那怎么让两个**互相不透明**的 Agent 协作？

在 **第12章：多 Agent 协作与 A2A 协议** 中，我们将：
- 理解多 Agent 的四种协作模式及各自的失败模式
- 学习 A2A 的 Agent Card、Task 生命周期与传输方式
- 弄清 MCP 和 A2A 的分工，并动手写一个可被发现的 Agent

---

> 上一章：[第10章：上下文工程](../10-context-engineering/README.md)
>
> 下一章：[第12章：多 Agent 协作与 A2A 协议](../12-multi-agent-a2a/README.md)

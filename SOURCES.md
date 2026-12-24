# 转译与整合声明（SOURCES）

本项目主体为**中文原创**教程。2026-11 的这次更新中，新增的部分章节采用了**转译 + 多来源整合**的方式写作：以英文一手资料为事实依据，用中文重新组织、重写，并补充作者自己的解释、类比、代码与练习。

本文件逐篇说明：**哪一篇是转译/整合的、来源是什么、做了哪些改动、哪些内容是原创**。

**简体中文** | [English](SOURCES.en-US.md)

---

## 一、写作原则

1. **事实以一手来源为准**。协议字段名、枚举值、版本号、日期，一律核对官方规范或官方公告，不采信二手评测的转述。
2. **不是逐字翻译**。教学结构、章节编排、类比、代码注释、踩坑记录、动手练习均为原创；原文的技术事实被重新组织进本教程既有的知识体系（第1–8章）。
3. **代码为适配本教程而重写**。新增章节的示例代码接的是第4–7章手写 Agent 的接口，不是原文示例的照搬。
4. **厂商观点明确标注**。来自厂商博客的评分体系、评测方法论，标注为"厂商观点"，不当作行业标准。
5. **可验证数据自己测**。仓库 Star 数、归档状态、最近推送日期，由作者通过 GitHub API 实测，并注明测量日期。
6. **冲突如实记录**。二手来源与一手来源冲突时，采用一手来源，并在正文中写明这处冲突。

---

## 二、逐篇说明

### 第9章：MCP —— 让工具即插即用

- **路径**：`docs/09-mcp/README.md`
- **性质**：转译 + 整合（多来源）
- **来源**：

| 来源 | 许可/性质 | 本章用到的内容 |
|------|----------|---------------|
| [The 2026-07-28 Specification](https://blog.modelcontextprotocol.io/posts/2026-07-28/) | MCP 官方公告 | 无状态内核、`server/discover`、`Mcp-Method`/`Mcp-Name` 头部、`ttlMs`/`cacheScope`、MRTR 与 `input_required`/`inputResponses`、RFC 9207 `iss` 校验、DCR→CIMD、Tasks 扩展、12 个月弃用政策、Tier 1 SDK 名单、下载量数据 |
| [MCP 官方博客首页](https://blog.modelcontextprotocol.io/) | MCP 官方公告 | MCP 于 2025-12 捐赠给 Linux Foundation 旗下 AAIF |
| [Swift SDK 晋升 Tier 1](https://blog.modelcontextprotocol.io/posts/swift-sdk-tier-1/) · [Swift.org 公告](https://www.swift.org/blog/swift-sdk-for-mcp-reaches-1.0/) | MCP 官方公告 / Swift.org | 2026-12-17：Swift SDK 1.0.0 晋升 Tier 1（第七个），2025-11-25 与 2026-07-28 双版本 conformance 100%；SEP-2575/2322/2549/2243 覆盖；Tasks/Skills/Server Cards/MCP Apps 扩展（前三者 Beta）；SEP-2577 弃用 Roots/Sampling/Logging；SDK 不校验 inputSchema；需 Swift 6.2.3+；下一版规范计划 2027-03-30 |
| [Claude Code 订阅 MCP 事件 beta](https://claude.com/changelog/mcp-event-subscriptions-in-claude-code) · [配套文档](https://code.claude.com/docs/en/mcp) | 一手厂商公告（Anthropic） | 2026-12-15：Claude Code v2.1.345+ 以可选 beta 订阅 MCP server 事件（`CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1`，Pro/Max/Ultra）；作为 2026-07-28 `subscriptions/listen` 的客户端落地实例，**标注为厂商动态/beta，非协议标准** |
| [TypeScript SDK v2.6.0 release](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/v2.6.0) · [1.32.3 release](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/1.32.3) · [server CHANGELOG v2.6.0](https://github.com/modelcontextprotocol/typescript-sdk/blob/v2.6.0/packages/server/CHANGELOG.md) | MCP 官方 release / changelog | 2026-12-17：v2.6.0 以实验性 API 落地 Events（SEP-3415，`events/*` 五方法 list / poll / stream / subscribe / unsubscribe，投递偏好 webhook→push→poll）、Tasks（`io.modelcontextprotocol/tasks`，`tasks.create(ctx)` / `waitFor`）、Skills（`extensions: [skills]`，`attach()` 弃用）；1.32.3 升级注意（压缩请求体 415、EventStore stream ID 改每会话 UUID）；**标注实验性、未实际运行** |
| [Python SDK v2.4.0 release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.0) · [v2.4.1 release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.1) · [1.30.1 release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v1.30.1) | MCP 官方 release | 2026-12-18 / 2026-12-21：v2.4.0 内置 OAuth 客户端（mcp.client.oauth，OAuthClientProvider 弃用）、Skills 扩展（SEP-2640，provisional，mcp[skills]）、公共扩展点（SEP-3371，provisional）与 middleware；v2.4.1 收紧 JSON 解码、elicitation 1000 项上限、日志 4096 截断；1.30.1 为 1.x 维护修复（-32603 通用错误、token 绑定签发方）；**标注 provisional、未实际运行** |
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | MIT | Python 3.11+ 要求、`pip install "mcp[cli]"`、`from mcp.server import MCPServer`、`from mcp import Client`、`mcp dev` / `mcp run --transport streamable-http`、`result.structured_content` |
| [modelcontextprotocol/modelcontextprotocol](https://github.com/modelcontextprotocol/modelcontextprotocol) | 见仓库 | 规范仓库指向 |

- **原创部分**：Host/Client/Server 的 USB 类比与图示；"会改变世界的是 Tool，只是描述世界的是 Resource"的判别口诀；9.4 节把 MCP 工具桥接回第4章 ReAct 循环的完整代码；显式状态句柄的示例；全部踩坑记录与三道练习；与第6章的对照表。
- **改动说明**：官方公告面向协议实现者，本章重组为"先手写痛点 → 标准解决什么 → 动手 → 规范演进"的教学顺序。规范演进一节的字段与语义逐条对照原文，未作推断。

---

### 第10章：上下文工程

- **路径**：`docs/10-context-engineering/README.md`
- **性质**：转译 + 整合（多来源）
- **来源**：

| 来源 | 许可/性质 | 本章用到的内容 |
|------|----------|---------------|
| [Anthropic：Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Anthropic 官方工程博客 | 注意力预算与 n² 关系；压缩、结构化记事、子代理三大手段；Claude Code 保留最近 5 个文件的做法；"先最大化召回再优化精确率"的调优顺序；工具结果清理是最轻量压缩；子代理返回约 1000–2000 token 摘要；三种手段的选型直觉 |
| [Anthropic：Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Anthropic 官方工程博客 | 两种失败模式（想一次做完、误判已完成）；初始化 Agent + 编码 Agent 两段式；`init.sh` / 进度文件 / 初始 git commit；"干净状态"的定义 |
| [Claude 提示词最佳实践](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | Anthropic 官方文档 | 不告知压缩机制会导致模型提前收工；子代理过度使用倾向与抑制提示 |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | Apache-2.0 | 渐进式披露：约 100 token 元数据、SKILL.md 建议 5000 token 以内、按需读资源 |

- **原创部分**："上下文是工作台不是硬盘"的类比；上下文成分占用表；`clear_stale_tool_results` / `compact` / `ProgressNotes` / `run_subagent` / `should_compact` 全部代码（为对接第5章消息列表结构而写）；"写入详细、读取精简"的归纳；子代理适用/不适用对照表；`BOOTSTRAP_PROMPT`；全部踩坑记录与三道练习。
- **改动说明**：原文是工程随笔，本章拆成四种可独立实现的手段，每种配可运行代码，并补上原文未展开的工程细节（如 OpenAI 格式下 `tool_call_id` 必须配对，因此清理要替换内容而非删消息）。

---

### 第11章：2026 Agent 框架全景与选型

- **路径**：`docs/11-frameworks-2026/README.md`
- **性质**：多来源整合 + 实测数据
- **来源**：

| 来源 | 许可/性质 | 本章用到的内容 |
|------|----------|---------------|
| [LangChain：The best AI agent frameworks in 2026](https://www.langchain.com/resources/ai-agent-frameworks) | ⚠️ 厂商官方（有立场） | 框架分类；Deep Agents 作为 agent harness 的定位；Microsoft Agent Framework 是 AutoGen + Semantic Kernel 的统一继任者 |
| [Splunk：Top Agent Frameworks To Use in 2026](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html) | 技术媒体 | LangGraph 定位与"链不能循环"的动因；MS Agent Framework 的 executor/超步架构与语言支持；OpenAI Agents SDK 源自 Swarm、三原语、2026-04 加入沙箱；Google ADK 2.0 改为图执行引擎、A2A 支持最深 |
| [BetterClaw：Best AI Agent Frameworks 2026（2026-11-12）](https://www.betterclaw.io/blog/ai-agent-frameworks) | 技术媒体 | 按场景选型速查；**OpenAI Agent Builder 于 2026-11-30 退役**及官方迁移建议 |
| [CannyForge：The State of Agent Frameworks — A 2026 Survey](https://cannyforge.dev/the-state-of-agent-frameworks-2026/) | 技术媒体 | MCP 支持度、模型锁定、上手成本对比 |
| [Gamut：Best AI Agent Frameworks in 2026](https://www.gamut.so/blog/best-ai-agent-frameworks-2026) | 技术媒体 | 语言与许可对照；MCP 使工具集成可移植 |
| **GitHub API 复测（2026-12-18）** | 一手数据 | 表中全部 Star 数、`archived` 状态、`pushed_at`、许可标识 |
| [LangGraph Releases（GitHub）](https://github.com/langchain-ai/langgraph/releases) · [PR #10282](https://github.com/langchain-ai/langgraph/pull/10282) · [#10221](https://github.com/langchain-ai/langgraph/pull/10221) | 一手（官方仓库发布记录 / PR 原文） | langgraph 1.3.0–1.3.6、langgraph-prebuilt 1.2.0、langgraph-checkpoint 4.4.0–4.4.2、langgraph-sdk 0.4.17、langgraph-cli 0.5.2 的发布时间与变更条目；1.3.5（2026-12-18）随 prebuilt 1.2.0，ToolNode 把 tool call 名写入 config（PR #10192）；1.3.6（2026-12-22）随 checkpoint 4.4.2，TranscriptChannel 每 entry 搜索文本（#10282）与 channel 切换保留消息（#10221），PyPI 实测 checkpoint 下限 >=4.4.2 |
| [PyPI：langgraph](https://pypi.org/project/langgraph/) | 一手（包元数据） | `requires_python` 为 `>=3.11`（langgraph / langgraph-checkpoint / langgraph-sdk 一致）；各版本上传时间 |
| [LangGraph PR #10137](https://github.com/langchain-ai/langgraph/pull/10137) · [#10138](https://github.com/langchain-ai/langgraph/pull/10138) · [#10089](https://github.com/langchain-ai/langgraph/pull/10089) · [#10110](https://github.com/langchain-ai/langgraph/pull/10110) | 一手（官方 PR 原文） | v3 事件流与 `client.threads.stream()` 的弃用及计划移除版本；TranscriptChannel 的存储结构与异常；`langgraph up` 弃用与计费提示 |
| [LangChain 文档：event-streaming 迁移指南](https://docs.langchain.com/oss/python/migrate/event-streaming) | 一手（官方文档） | v3 事件流的官方替代写法 |

- **原创部分**："先问要不要，再问选哪个"的选型框架；按场景选型表；三条选型原则；`check_repos.py` 健康检查脚本；"手写 Agent → 框架"的概念对照表；全部踩坑记录与三道练习。
- **重要编辑决定**：
  - **不采纳**各家的精确评分（如 9.4 / 8.5 分）。这些数字口径不透明、跨文章不可比，本章只保留可验证客观字段与有明确出处的定性判断，并在正文中说明了这一取舍。
  - **AutoGen 已归档**这一结论来自 GitHub API 的 `archived=true`，不是引用二手说法。原 README 曾把 AutoGen 列为推荐资源，本次已相应更新。
  - Microsoft Agent Framework 的主仓库名在本次核查中未能通过 `microsoft/agent-framework` 直接命中，因此正文与资源表改为引用**官方文档入口**与已核实的 `microsoft/agent-framework-go`，避免给出未经证实的仓库地址。
  - **2026-12-16 在第 11.3 节内新增 `###` 子节"LangGraph 1.3（2026 年 12 月）：三件会直接影响你写代码的事"**：只写可核对的版本事实（发布记录、PyPI `requires_python`、官方 PR 原文、官方迁移指南）。**作者未在本机安装运行验证**，正文已如实标注；`langgraph up` 的计费提示按"厂商公告"标注，不当作行业标准。
  - **2026-12-16 纠错审查修正**（依据 `langgraph` 1.3.3 的 PyPI 源码 `langgraph/pregel/main.py`、`langgraph/warnings.py`，并在 Python 3.12 + langgraph 1.3.3 上实际运行）：原文"每次调用都会在调用处**抛** `LangGraphDeprecatedSinceV13`"不准确——源码用的是 `warnings.warn(..., category=LangGraphDeprecatedSinceV13, stacklevel=2)`，发出的是 `DeprecationWarning` 子类**警告**而非异常，调用照常返回。中英正文已改为"发出警告"，并补充了测试中如何捕获（`warnings.catch_warnings` / `pytest.warns`）。

---

### 第12章：多 Agent 协作与 A2A 协议

- **路径**：`docs/12-multi-agent-a2a/README.md`
- **性质**：转译 + 整合（以官方规范为主）
- **来源**：

| 来源 | 许可/性质 | 本章用到的内容 |
|------|----------|---------------|
| [A2A Protocol Specification（官方）](https://a2a-protocol.org/latest/specification/) | 官方规范 | 四条设计原则（含 Opaque Execution）；三层结构与 `spec/a2a.proto` 为权威定义；核心对象与字段；**九个 TaskState 枚举值**；终态不可再收消息、中断态需同 taskId/contextId；`AUTH_REQUIRED` 不等于授权；`/.well-known/agent-card.json` 发现路径与三种发现方式；JWS 签名与扩展 Card；三种协议绑定；核心操作清单；流式的两种合法模式；**§3.2.6（Service Parameters）/ §3.6 的 `A2A-Version` 版本协商规则（只认 Major.Minor）与 `VersionNotSupportedError`；§9.1 与 §11.1 各自的 `Content-Type` 要求；附录 A 的 v1.0 破坏性变更（移除 `kind` 判别、`extendedAgentCard` 移入 `capabilities`）** |
| [A2A GitHub Releases](https://github.com/a2aproject/A2A/releases) | 官方发布记录 | v1.0.0（2026-03-12）与 v1.0.1（2026-05-28）发布日期；2026-12-15 经 GitHub API 实测 |
| [Linux Foundation 新闻稿（2026-04-09）](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year) | 官方新闻稿 | 150+ 支持组织及名单；SDK 扩展到五种语言；MCP 与 A2A 的纵向/横向分工 |
| [A2A 加入 AAIF（2026-08-27）](https://agent2agent.info/blog/a2a-joins-aaif/) | 社区官方 | Growth Stage 项目身份；框架支持面 |
| [Google Open Source Blog：Meet the A2Family](https://opensource.googleblog.com/2026/04/meet-the-a2family.html) | Google 官方 | A2A / A2UI / AG-UI / MCP Apps 的关系与 A2UI 的预批准组件安全设计 |
| [Agentic Commerce for Developers（PDF）](https://www.agentic-commerce.dev/Agentic_Commerce_For_Developers.pdf) | 社区文档 | 各语言 SDK 安装命令 |

- **原创部分**：12.1 "什么时候才真的需要多 Agent"的判断表；四种协作模式及失败模式的归纳；MCP/A2A 对照表；状态流转图；最小 Agent Card 示例；curl 三步走；`A2AClient` 完整实现；全部踩坑记录与三道练习。
- **核对记录（已在正文标注，2026-12-15 复核）**：官方规范页标注的 **Latest Released Version 为 `1.0.0`**，而官方 GitHub Releases 中另有 **2026-05-28 发布的 `v1.0.1` 维护版**。本章按规范 §3.6 说明这处出入的实质：协议版本只取 `Major.Minor`（`1.0`），补丁号不影响兼容性、也不应出现在请求/响应/Agent Card 中，因此实现上写 `A2A-Version: 1.0`。新增 12.7 的"版本协商"一节与 12.6 的"v1.0 迁移提醒"，依据分别为规范 §3.2.6/§3.6 与附录 A。
- **2026-12-15 纠错审查修正**（依据 `a2aproject/A2A` 仓库 `docs/specification.md` 的 `v1.0.1` 标签原文）：
  - 章节编号勘误：服务参数章节是 **§3.2.6 Service Parameters**，不是 §3.2.5（§3.2.5 是 Metadata）。规范自身 §14.2 的两个 HTTP 头注册条目仍写着"Section 3.2.5"，属于规范内部的编号不一致，正文以 §3.2.6 为准。
  - 示例修正：原先写的 `POST /a2a` + `Content-Type: application/a2a+json` 与规范不符 —— JSON-RPC 绑定要求 `application/json`（§9.1），`application/a2a+json` 是 HTTP+JSON/REST 绑定的 SHOULD 写法（§11.1）；端点路径应取自 Agent Card 的 `supportedInterfaces`。12.7 与 12.8 的示例已按规范 §9.2 的写法改正。
  - 表述修正：v1.0.1"无破坏性变更"改为"其官方发布说明只列了 Bug Fixes"（只陈述发布说明的实际内容）；坑 9 的"违反规范"改为按规范原文区分 SHOULD NOT（请求里不应使用补丁号）与 MUST NOT（协商时不得考虑补丁号）。
  - 补充：v1.0.1 的发布说明标题日期为 2026-05-26，GitHub 发布时间（`published_at`）为 2026-05-28，正文采用后者。
- **改动说明**：规范文本是标准文档语言，本章改写为教学语言，但**所有枚举值、字段名、路径保持原文拼写**，未做意译。

---

### 第13章：Agent 评估与可观测性

- **路径**：`docs/13-agent-evals/README.md`
- **性质**：整合 + 转译（学术 + 官方 + 厂商，分级标注）
- **来源**：

| 来源 | 许可/性质 | 本章用到的内容 |
|------|----------|---------------|
| [Silent Instrument Errors Reorder Agent Leaderboards（arXiv 2611.04399，2026-11-03）](https://arxiv.org/html/2611.04399v1) | 学术论文 | 四个仪器误差案例及其量化影响：未判分被记为失败导致 0.30→0.43、13 分差距变平手；134 次运行中 70 次成本重复计入；2334 条记录中 68% 混入标准答案回放；重判分导致分数漂移 |
| [AI Agent Evaluation: Task Suites, Trajectory Grading and LLM Judges](https://safeguard.sh/resources/blog/ai-agent-evaluation-explained-task-suites-trajectory-grading-llm-judges-and-safety-tests) | 技术综述 | τ-bench 机制（Sierra，2024-06，Yao 等；retail 115 / airline 50 任务）；终态数据库比对；规则一半在工具一半在政策；pass^k / pass@k 无偏估计公式；retail 平均 >60% 但 pass^8 <25%；轨迹检查应作硬约束；原仓库已提示任务过时并指向后续版本 |
| [sierra-research/tau2-bench](https://github.com/sierra-research/tau2-bench) | MIT（API 实测） | 基准仓库现状 |
| [OpenTelemetry：Building an Agent Harness for GenAI Instrumentation（2026-11-12）](https://opentelemetry.io/blog/2026/agent-harness-genai-instrumentation/) | 标准组织官方 | GenAI 语义约定定义的契约；Weaver live-check 机制、advisor、三种发现级别、violation 非零退出；`gen_ai.crewai.*` 命名冲突的真实教训 |
| [Future AGI：AI Agent Evaluation 2026 Guide](https://futureagi.com/blog/definitive-guide-ai-agent-evaluation-2026/) | ⚠️ **厂商观点** | BFCL 三轨（AST / 可执行 / 无关性检测）；公开基准是地板不是天花板；私有评测集分层与每周提升失败轨迹；四维轨迹打分思路 |

- **原创部分**：三层评估（结果/轨迹/成本）的划分；`pass_metrics.py`、`trajectory_checks.py`、`llm_judge.py`、`sanity_check.py`、`tracing_min.py` 全部代码；"该记什么/不该记什么"对照表；闭环纪律四条；全部踩坑记录与三道练习。
- **重要编辑决定**：厂商提出的"4-D trajectory score"**已在正文明确标注为厂商观点、非行业标准**，仅作为"如何写 rubric"的示例。埋点示例刻意只使用 `agent.*` 自定义命名空间，把 `gen_ai.*` 留给语义约定，正是为了呼应官方文章记录的那条教训。

---

### 第14章：LangGraph 实战（2026-12-17 新增）

- **路径**：`docs/14-langgraph/README.md`（英文版 `docs/14-langgraph/README.en-US.md`）
- **性质**：原创写作 + 一手来源核对 + 实际运行验证（不是转译）
- **来源**：

| 来源 | 许可/性质 | 本章用到的内容 |
|------|----------|---------------|
| [LangGraph 文档：Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) | 官方文档 | State / Node / Edge / Reducer 定义；超步（super-step）与 Pregel 风格消息传递；并行节点共享一个超步 |
| [LangGraph 文档：Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | 官方文档 | checkpointer、`thread_id`；`MemorySaver` / `InMemorySaver` 只存内存、重启即丢；生产用 `PostgresSaver` / `SqliteSaver` |
| [LangGraph 文档：Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) | 官方文档 | `interrupt()` / `Command(resume=...)`；恢复时节点从头重跑；`version="v2"` 下的 `GraphOutput`、流式块的 `type`/`ns`/`data` 与 values 块的 `interrupts` 字段 |
| [LangGraph Releases](https://github.com/langchain-ai/langgraph/releases) · [PyPI：langgraph](https://pypi.org/project/langgraph/) | 官方发布记录 + 包元数据（2026-12-17 实测） | 1.3.4（2026-12-16）为当前最新；`requires_python >=3.11`；依赖 `langchain-core>=1.4.7`、`langgraph-checkpoint>=4.4.1`、`langgraph-prebuilt>=1.1.3`、`langgraph-sdk>=0.4.16` |
| [LangGraph PR #10205](https://github.com/langchain-ai/langgraph/pull/10205) | 官方 PR 原文 | 1.3.4 弃用同步路径 `invoke()` / `stream()` 的 `step_timeout`（发 `LangGraphDeprecatedSinceV13` 警告、指向 `ainvoke()` / `astream()`，1.4 起同步路径直接报错） |
| [LangGraph 迁移指南：Migrating from LangGraph v0](https://docs.langchain.com/oss/python/migrate/langgraph-v1) | 官方文档 | `prebuilt.create_react_agent` 已弃用，官方指向 `langchain.agents.create_agent` |
| [PyPI：langgraph-checkpoint-sqlite](https://pypi.org/project/langgraph-checkpoint-sqlite/) · [langgraph-checkpoint-postgres](https://pypi.org/project/langgraph-checkpoint-postgres/) | 包元数据（2026-12-17 实测） | 持久化 checkpointer 的独立包名与版本（3.2.0 / 3.3.0，均 `requires_python >=3.11`） |

- **原创部分**：全部讲解与表格（"什么时候该用 LangGraph"对照表、超步与并行冲突、四个概念拆解）；三个示例脚本（`01_min_graph.py`、`02_checkpoint_interrupt.py`、`03_react_graph.py`）；各节"预期输出"；7 条踩坑记录；三道练习；小结表。
- **运行时验证记录（2026-12-17，Python 3.12.11 + langgraph 1.3.4 + langchain-openai 1.8.10）**：
  - 示例 1、示例 2 在安装了 langgraph 1.3.4 的临时虚拟环境中实际运行，正文"预期输出"与真实输出逐行一致（示例 2 中 `[review] 进入节点` 打印两次，正是"恢复时节点从头重跑"的证据）；
  - 示例 3 把 `ChatOpenAI` 替换为脚本化假模型后跑通同一张图的 `agent → tools → agent` 流程（得到"历史消息条数：4"）；**未用真实模型联网调用**，正文已如实标注；
  - 其余经实测确认并写入正文的 API 行为：`invoke()` / `stream()` 的 `version` 默认值为 `"v1"`；`version="v2"` 下 `invoke` 返回 `GraphOutput`（含 `.value` / `.interrupts`），`stream(stream_mode="updates")` 的块为 `{"type", "ns", "data"}`；同一超步两个节点写同一个无 reducer 的 key 抛 `InvalidUpdateError`；无 checkpointer 时 `Command(resume=...)` 抛 `RuntimeError: Cannot use Command(resume=...) without checkpointer`；`MemorySaver is InMemorySaver` 为 `True`；调用 `create_react_agent` 发出 `LangGraphDeprecatedSinceV10` 警告；`add_messages` 之后消息是对象而非字典（`TypeError: 'AIMessage' object is not subscriptable`）。
- **改动说明**：本章为路线图中标记 ⏳ 的第14章首次成稿；同步把 `tools/check_repo.py` 的 `PLANNED_DIRS` 移除 `14-langgraph`、根 README 中英文第14章状态改为 ✅、`tools/code_manifest.json` 登记 3 个代码块并重新生成 `code/ch14_langgraph/`、`requirements.txt` 与 `code/README*.md` 增加第14章依赖与运行说明、根 README 统计数字更新为 14 章 / 44 个脚本 / 160 个代码块。
- **2026-12-17 纠错审查修正**（依据官方 Interrupts 页面原文、langgraph 1.3.4 源码 `langgraph/pregel/main.py` 及在 Python 3.12.11 + langgraph 1.3.4 上的复跑）：
  1. 原文把一句"官方文档原话"写作 "The graph resumes from the start of the node, re-executing all logic"，官方 Interrupts 页面并无此句；改为原文实际措辞 "the runtime restarts the entire node from the beginning—it does not resume from the exact line where interrupt was called"，示例 2 注释里的 "re-runs from the beginning" 也按原文补全为 "the node re-runs from the beginning on every resume"。
  2. `create_react_agent` 弃用警告代码块此前截断了末尾，按实测补全为 "…Deprecated in LangGraph V1.0 to be removed in V2.0."。
  3. 踩坑第 7 条原写"同步的 `invoke()` / `stream()` 传了 `step_timeout`"；实测 1.3.4 中 `invoke(..., step_timeout=5)` 会被忽略且不告警，`step_timeout` 是 `Pregel` 构造参数、`StateGraph` 路线下是编译后图对象的属性（设置该属性后调用同步 `invoke()` / `stream()` 才发出 `LangGraphDeprecatedSinceV13` 警告），中英正文已改正。
  - 其余复核通过：第14章外链全部 HTTP 200；PyPI 1.3.4 / `requires_python >=3.11` / 依赖版本、Releases 发布时间、PR #10205 原文、Persistence 与 Graph API 引文均与一手来源一致；在全新 venv 复跑示例 1、示例 2 输出与正文逐行一致，示例 3 假模型流程与正文其余 API 行为断言均复现。

---

### 第15章：Dify 与低代码平台（2026-12-18 新增）

- **路径**：`docs/15-dify/README.md`（英文版 `docs/15-dify/README.en-US.md`）
- **性质**：原创写作 + 一手来源核对（不是转译）；示例代码为原创
- **来源**：

| 来源 | 许可/性质 | 本章用到的内容 |
|------|----------|---------------|
| [Dify GitHub 仓库](https://github.com/langgenius/dify) · [Releases](https://github.com/langgenius/dify/releases) · [1.21.0 发布说明](https://github.com/langgenius/dify/releases/tag/1.21.0) | 官方仓库 + 发布记录（GitHub API 实测 2026-12-18） | 实测 163,262 Star / 25,878 Fork、未归档、`pushed_at=2026-12-18T06:31:03Z`、GitHub 识别许可证为 `Other`/`NOASSERTION`；最新 Release **1.21.0**（2026-12-11），此前 1.20.0（11-18）、1.19.0（11-04）、1.18.0（10-23）；1.21.0 的 Dify MCP server、External Agents（BYOA，发布说明原文写 A2A 1.0 agents，需 `worker_external_agents` 服务）、Chatflow Agent 节点与单工具调用上限、CSV 日志导出、Dify App Builder（Alpha，`DIFY_BUILDER_ENABLED=false` 默认关闭）；破坏性变更：`DIFY_AGENT_API_TOKEN` 为空时受保护 `dify-agent` 路由返回 HTTP 503、移除 `flask export-app-messages` 改为 `flask export-app-logs`、MySQL 固定 `READ COMMITTED` 且要求 `binlog_format` 为 `ROW`/`MIXED`、移除 `NEXT_PUBLIC_ENABLE_AGENT_V2_IN_CHATFLOW`、`dev/start-worker --env-file` 改按 dotenv 解析 |
| [Dify LICENSE 原文](https://github.com/langgenius/dify/blob/main/LICENSE) | 官方许可证原文 | 修改版 Apache 2.0：允许商用；未经书面授权不得用 Dify 源码运营多租户环境（一个 workspace 视为一个 tenant）；使用前端（源码 `web/` 目录或 Docker `web` 镜像）不得移除/修改 LOGO 与版权信息；贡献者条款；其余遵循 Apache 2.0 |
| [Dify 文档：核心概念](https://docs.dify.ai/zh/learn/key-concepts) · [Workflow 与 Chatflow](https://docs.dify.ai/zh/cloud/use-dify/build/workflow-chatflow) | 官方文档 | 应用类型（主推 Workflow / Chatflow，另有聊天机器人、Agent、文本生成器，共用工作流引擎）；Workflow 单轮执行、Chatflow 每轮触发；起始/结束节点差异；Dify DSL 为 YAML（不含日志与知识库），1.18.0 起导出 `.ifpkg` 应用包 |
| [Dify 文档：Docker Compose 部署](https://docs.dify.ai/zh/self-host/quick-start/docker-compose) | 官方文档 | 最低 2 核 / 4 GiB、Docker Compose ≥ 2.35.0；克隆 release 标签、`cp .env.example .env`、`openssl rand -hex 32` 设置 `DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN`、`docker compose up -d`、访问 `http://localhost/install`、`EXPOSE_NGINX_PORT` |
| [Dify 文档：API 快速开始](https://docs.dify.ai/zh/api-reference/guides/get-started) · [执行工作流](https://docs.dify.ai/zh/api-reference/workflow-runs/run-workflow) · [处理流式响应](https://docs.dify.ai/zh/api-reference/guides/streaming) | 官方文档 + OpenAPI | 已发布应用即 REST API；App API Key 与 Bearer 认证；Cloud 基础地址 `https://api.dify.ai/v1`，自部署替换；`POST /workflows/run` 的 `inputs` / `response_mode`（`blocking`/`streaming`）/ `user`；阻塞响应字段 `workflow_run_id`、`data.status`/`outputs`/`elapsed_time`/`total_tokens`；SSE 第一帧为 `ping`、只解析 `data: ` 行、Workflow 输出取 `workflow_finished.data.outputs`、流内 `error` 事件时 HTTP 仍为 200、`task_id` 与 `workflow_run_id` 区别及恢复事件流接口 |
| [Dify 文档：MCP 服务器](https://docs.dify.ai/zh/cloud/use-dify/publish/publish-mcp) · [连接外部 Agent](https://docs.dify.ai/zh/cloud/use-dify/build/new-agent/external-agents) | 官方文档 | 应用「访问入口」的 MCP 服务卡片默认禁用，开启后生成唯一 MCP 服务器地址；外部 Agent 通过 A2A 接入，由所有者/管理员管理，需 Agent Card URL 与可选 Bearer 令牌（其他认证不支持），测试最多等 10 分钟 |
| [Dify 文档：知识库概览](https://docs.dify.ai/zh/use-dify/knowledge/overview) · [集成 OpenTelemetry](https://docs.dify.ai/zh/use-dify/monitor/integrations/integrate-opentelemetry) | 官方文档 | Agent 知识库与经典知识库两类及其适用应用；追踪通过 OpenTelemetry（OTLP over HTTP，非 gRPC）发送，每个应用独立配置且同一时间只能发往一个供应商 |

- **原创部分**：全部讲解与整理（"三个问题"、代码优先 vs 低代码对照表与混合架构建议）；两个示例脚本（`01_run_workflow.py`、`02_stream_workflow.py`）；15.5 节示意输出；14 条踩坑记录；三道练习；小结表。
- **验证记录（2026-12-18）**：
  - 仓库数据通过 GitHub API 实测（163,262 Star / 25,878 Fork / `archived=false` / `pushed_at=2026-12-18T06:31:03Z` / 最新 release 1.21.0）；1.21.0 发布说明与 LICENSE 读取自 GitHub 原文；
  - 本章新增外链逐一用 HTTP 请求检查可访问（全部返回 200，最终地址记录在正文链接中）；
  - 两个脚本通过 ast 语法检查，仅用 Python 标准库；作者用本地 mock HTTP 服务模拟 `POST /workflows/run` 的阻塞响应与 SSE 事件流，验证请求路径、请求头、请求体与响应解析逻辑符合官方 OpenAPI 文档；
  - **未实际运行验证的部分（如实标注）**：作者没有在当前环境自部署 Dify，也没有连接真实 Dify 实例或调用真实模型运行两个示例；15.4 节命令逐条来自官方自部署文档但未实际执行；1.21.0 新功能与破坏性变更归纳自厂商发布说明，未在真实实例上逐项复现；示意输出为按官方响应结构编写的示例，不是实跑输出。
- **改动说明**：本章为路线图中标记 ⏳ 的第15章首次成稿；同步把 `tools/check_repo.py` 的 `PLANNED_DIRS` 移除 `15-dify`；根 README 中英文第15章状态改为 ✅ 并更新统计为 15 章 / 46 个脚本 / 164 个代码块（含中英代码块）与更新日志；`tools/code_manifest.json` 登记 2 个代码块并重新生成 `code/ch15_dify/`；`code/README*.md` 增加第15章依赖与目录说明（无新增第三方依赖，`requirements.txt` 不变）；根 README 资源表 Dify 行按 2026-12-18 实测更新为 163.3k / 2026-12-18 并注明复测日期；第1章 1.6 节 Dify 术语由“第15章（计划中）”改为链接到第15章；第14章末尾“下一章（计划中）”改为第15章链接；第11章 11.3 节此前仍写“第 14 章（仍在计划中）”的过时表述改为链接到已完成的第14章。
- **2026-12-18 纠错审查修正**（审查近 24 小时提交 `b297b61` / `907a876` / `a831bd8`；依据 Dify 官方文档、`langgenius/dify` `1.21.0` 标签源码与 GitHub API 复测）：
  - 删除 15.9 踩坑 9 中“带旧 `conversation_id` 时新的 `inputs` 会被忽略”：官方文档只说明 Service API 与 WebApp 会话相互隔离；`1.21.0` 源码 `api/core/app/apps/advanced_chat/app_runner.py` 每轮都把当前请求的 `inputs` 经 `add_node_inputs_to_pool` 写入工作流变量池，该说法没有一手依据，已删除。
  - 把 15.9 踩坑 6 的“1.21 起的运行控制能力轮询/取消”限定为“发布为 MCP 服务器，由 MCP 客户端轮询/取消”：1.21.0 发布说明只在 Dify MCP server 一节描述该能力。
  - 示例 1 注释把“404 应用未发布”改为“400 请求参数错误（例如工作流未发布）”：官方 Run Workflow OpenAPI 把未发布归入 400 `invalid_param`，401 才是密钥错误；`code/ch15_dify/01_run_workflow.py` 已由 `tools/extract_code.py` 重新生成。
  - 把“每个应用一把 App API Key”改为官方表述“只作用于该应用，可服务该应用的所有终端用户”。
  - 用 GitHub API 于 2026-12-18 复测 Dify（163,262 Star / 25,878 Fork，`pushed_at=2026-12-18T06:31:03Z`），并同步根 README 资源表与第11章框架表的 2026-12-18 实测值；根 README 中返回 404 的 `/stargazers` 徽章链接改为仓库主页。
  - 复核 `907a876` 的模型表与全部模型来源：OpenAI / Anthropic / DeepSeek / 阿里云百炼 / 智谱 / Google / Meta 官方页面均与正文一致，无需改动；复核第15章全部新增外链均返回 HTTP 200，`tools/check_repo.py` 全部检查通过，两个示例用本地 mock HTTP 服务复跑通过（仍非真实 Dify 实例）。

---

### 第1章 1.5 节：Agent 发展历程（局部更新）

- **路径**：`docs/01-what-is-agent/README.md`
- **性质**：原创补写，事实依据来自上述各章一手来源
- **改动**：在原时间线后追加 2025–2026 段落（MCP 诞生与捐赠、Agent Skills 开放与捐赠、A2A 一周年与加入 AAIF、AutoGen 归档与框架合流、MCP 2026-07-28 无状态改版）。原有 1950s–2010s 强化学习溯源段落与 2022–2025 时间线**保持不变**。

---

### 第1章 1.6 节：2026 热门 Agent 术语速查表（新增）

- **路径**：`docs/01-what-is-agent/README.md`
- **性质**：原创整理（术语清单与一句话讲解），不引入新的转译内容或数据
- **内容**：按“协议与标准 / 架构与范式 / 上下文与记忆 / 工具与执行 / 评测与可观测 / 框架 / 易混词”七组，为 MCP、A2A、Agent Skills、AGENTS.md、A2UI / AG-UI、Workflow vs Agent、ReAct、Plan-and-Execute / Reflection、Multi-Agent、Agent Harness、Deep Research Agent、Context Rot、Vibe Coding / Spec-driven Development、上下文工程、Prompt Caching、Agentic RAG / GraphRAG、Memory 框架、Function Calling、Computer Use / Browser Use、Code Interpreter / Sandbox、HITL、pass@k 与 pass^k、轨迹评估、LLM-as-Judge、Trace / Span 与 OpenTelemetry GenAI 语义约定、Guardrails、评测基准、LangGraph、Dify 及常见框架、AI Agent / Agentic AI / Autonomous Agent / Agentic Commerce 各给一句话解释，并指向本教程展开讲解的章节。
- **依据**：各术语解释与本仓库对应章节（第4–14章）的既有定稿表述保持一致，展开细节及一手来源见上文各章条目；当时第15、16章尚未成稿，故只标“计划中”而不给链接；第16章后于 2026-12-18 成稿，第1章相关链接已同步更新。
- **改动说明**：原 1.6 应用场景、1.7 动手练习、1.8 小结顺延为 1.7、1.8、1.9；中英文第1章同步新增本节并在小结中补一条；根 README 中英文第1章“核心内容”列补“2026 热门术语速查表”；未新增代码块，`code/` 与脚本数量不变。

---

### 全仓库模型引用更新（2026-12 时效性刷新）

- **涉及路径**：`docs/02-llm-basics/README.md`、`docs/04-first-agent/README.md`、`docs/05-agent-memory/README.md`、`docs/08-agent-behavior-engineering/README.md`、`docs/03`/`09`/`10`/`13`/`14` 章代码默认值、根 `README.md`、`code/README.md`、`CONTRIBUTING.md` 及对应英文版；`code/` 由 `tools/extract_code.py` 重新生成
- **性质**：时效性更新（模型名称与默认模型），不涉及章节结构或知识点改动
- **核对日期**：2026-12-17（仅依据各厂商官方文档；未使用 API Key 实际调用新模型，官方文档以外的价格/能力数据未采纳）
- **一手来源**：

| 来源 | 性质 | 用于核对的内容 |
|------|------|---------------|
| [OpenAI API Models](https://developers.openai.com/api/docs/models) 及单页 `gpt-6.3-astra` / `gpt-6.2-sol` / `gpt-6.1-terra` / `gpt-6-luna` | 官方文档 | 最新模型 ID、定价、上下文窗口、Chat Completions/Responses 与工具调用支持；`gpt-6.1-terra` 的工具调用需要 Responses API，`gpt-6-luna` 在 Chat Completions 下调用工具需 `reasoning_effort=none` |
| [OpenAI Model Release Notes](https://help.openai.com/en/articles/9624314-model-release-notes) | 官方公告 | 2026-12-11 GPT-6.3 Astra 进入 API；GPT-6.2 Astra/Sol（11-17）、GPT-6.1 Terra（10-26）发布记录 |
| [Claude Models overview](https://platform.claude.com/docs/en/models/overview) | 官方文档 | Claude Fable 5.2 / Opus 5.5 / Sonnet 5.5 / Haiku 5.5 的 API ID、定价、1M 上下文、128K 输出 |
| [DeepSeek 更新日志](https://api-docs.deepseek.com/zh-cn/updates/)、[模型 & 价格](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/)、[首次调用 API](https://api-docs.deepseek.com/zh-cn/) | 官方文档 | `deepseek-flash`（对应 DeepSeek-V4.1-Flash-1214，2026-12-14 更新）与 `deepseek-v4-pro`（V4-Pro-0813）；1M 上下文；`deepseek-chat` / `deepseek-reasoner` 已于 2026-07-24 停用；OpenAI 兼容 BASE_URL 为 `https://api.deepseek.com` |
| [阿里云百炼：选择模型](https://help.aliyun.com/zh/model-studio/models)、[OpenAI 兼容接口](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope) | 官方文档 | 最新文本模型 `qwen4-max`、`qwen3.7-plus`、`qwen3.8-flash`；旧 `dashscope.aliyuncs.com` 域名仍可用，官方推荐业务空间专属域名 |
| [智谱：模型概览](https://docs.bigmodel.cn/cn/guide/start/model-overview)、[GLM-4.7-Flash](https://docs.bigmodel.cn/cn/guide/models/free/glm-4.7-flash) | 官方文档 | 旗舰 `GLM-5.4`、原生多模态 `GLM-5.3-Flash`、免费文本模型 `glm-4.7-flash`（200K 上下文） |
| [Gemini API Models](https://ai.google.dev/gemini-api/docs/models) | 官方文档 | Gemini 4 Argon（旗舰稳定版）、Gemini 3.8 Flash、Gemini 3.5 Flash-Lite |
| [Meta：The Llama 4 herd](https://ai.meta.com/blog/llama-4-multimodal-intelligence/) | 官方博客 | Llama 4 Scout / Maverick 为当前最新一代公开的 Llama 开源权重模型 |

- **改动**：
  1. 全仓库代码示例的默认 `MODEL` 由 `gpt-4o-mini` 改为 `gpt-6.2-sol`（支持 Chat Completions 工具调用，适配后续第4、6章的 Function Calling 示例，也避免 `gpt-6.1-terra` / `gpt-6-luna` 在 Chat Completions 工具调用上的限制）；第8章“更强的模型”默认值由 `gpt-4o` 改为 `gpt-6.3-astra`。同步更新根 README、`code/README.md`、`CONTRIBUTING.md` 中的默认值说明及英文版。
  2. 第2章“常见的 LLM”表与 2.4.5 平台配置表按官方文档更新为 2026-12 版本：OpenAI `gpt-6.2-sol`（旗舰 `gpt-6.3-astra`）、DeepSeek `deepseek-flash`（`https://api.deepseek.com`，旧名 `deepseek-chat` 已停用）、通义千问 `qwen3.8-flash`（旗舰 `qwen4-max`）、智谱 `glm-4.7-flash`（旗舰 `glm-5.4`），并新增 Anthropic、Google、Meta 行的最新模型；说明来源与核对日期。
  3. 第5章上下文窗口表由 GPT-4o-mini / GPT-4o / DeepSeek-V3 / Claude 3.5 更新为 GPT-6.2 Sol（1.05M）/ Claude Sonnet 5.5（1M）/ DeepSeek-V4.1-Flash（1M）/ GLM-5.4（1M），并注明估算口径。
  4. 第4章“模型不支持 Function Calling”踩坑说明更新为当前模型，并补充 `gpt-6.1-terra` 在 Chat Completions 下不支持工具调用的提示；第2章“模型名称错误”与“费用超出预期”两处旧模型名同步更新。
  5. 中英文同步；修改中文文档后运行 `tools/extract_code.py` 重新生成 `code/`。

---

### README（整体更新）

- **性质**：原创重写 + 实测数据
- **改动**：时间范围更新到 2026；路线图重排并修复全部断链；推荐资源表按 GitHub API 实测结果更新（标注 AutoGen 归档、移除失效仓库、补充协议与评估类资源）；新增本声明文件的入口。
- **移除的失效链接**：`happydog-intj/awesome-chinese-ai-agents`（API 返回 404）。
- **状态标注**：`microsoft/autogen` 标注为已归档；`chatchat-space/Langchain-Chatchat` 与 `FoundationAgents/MetaGPT` 标注最近推送日期，供读者自行判断活跃度。

---

### 第16章：RAG 知识库 Agent（2026-12-18 新增）

- **路径**：`docs/16-rag-agent/README.md`、`docs/16-rag-agent/README.en-US.md`
- **性质**：原创章节
- **一手来源**：

| 来源 | 性质 | 本章用到的内容 |
|------|------|---------------|
| [Lewis et al., 2020, RAG (arXiv:2005.11401)](https://arxiv.org/abs/2005.11401) | 论文（arXiv 摘要） | RAG 原始定义：参数化记忆 + 非参数化可检索向量索引 |
| [Liu et al., 2023, Lost in the Middle (arXiv:2307.03172)](https://arxiv.org/abs/2307.03172) | 论文（arXiv 摘要） | 长上下文中相关信息位于开头/结尾表现最好、位于中间下降的 U 型效应 |
| [Anthropic, Introducing Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval) | 厂商研究博客（明确标注为厂商数据/观点） | Contextual Embeddings、Contextual BM25、rerank 的失败率数据（5.7%→3.7%/2.9%/1.9%，即 35%/49%/67%）；小于约 200,000 token 时可直接放提示词的厂商建议 |
| [Es et al., 2023, RAGAS (arXiv:2309.15217)](https://arxiv.org/abs/2309.15217) | 论文（arXiv 摘要） | 将检索与生成分开评估的指标框架 |

- **原创部分**：句边界对齐并保留原文偏移的切块器；纯标准库 BM25 与中文“单字 + 相邻二字”简化分词；引用审计问答脚本；Hit@k/MRR、上下文精确率、忠实度、答案相关性、引用正确率的评估表；踩坑记录与三道练习。
- **改动与验证**：新增 `code/ch16_rag/01_chunker.py`、`02_bm25_retriever.py`、`03_rag_answer.py` 并登记 `tools/code_manifest.json`。示例 1、2 在 Python 3.12.11 本机实测，正文贴出实际输出；示例 3 用本地 mock `/chat/completions` 验证请求构造、上下文注入、回答解析与引用审计，**未用真实模型运行**（正文已标注）。厂商实验数据与论文结论均回到一手页面核对，未把厂商数据写成普遍结论。

---

### 第17章：毕业项目——智能研究助手（2026-12-18 新增）

- **路径**：`docs/17-capstone/README.md`、`docs/17-capstone/README.en-US.md`
- **性质**：原创项目章节
- **一手来源**：

| 来源 | 性质 | 本章用到的内容 |
|------|------|---------------|
| [MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28) | 官方规范 | 17.7 节把检索器封装为 MCP 工具的协议依据 |
| [Agent Skills 规范](https://agentskills.io/specification) | 官方规范 | 17.7 节用 Skill 承载研究流程的格式依据 |
| [alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill) | 开源仓库（MIT），2026-12-18 GitHub API 实测：**40,710 Star / 5,118 Fork**，未归档，`pushed_at=2026-12-10T21:48:40Z` | 17.7 节“Skill 化研究流程”的真实案例；详细拆解见第19章 |

- **原创部分**：5 条本地证据语料、可验收标准表、离线抽取式基线、引用审计失败反馈重试闭环（最多 2 次尝试）、5 条黄金问题 Hit@3/MRR 评测、MCP + Skill 组合示意与上线检查清单。
- **改动与验证**：新增 `code/ch17_capstone/01_research_core.py`、`02_research_agent.py`、`03_eval_capstone.py` 并登记 manifest。示例 1、3 免密钥本机实测，正文贴出实际输出；示例 2 用本地 mock 三接口验证“第 1 次引用 `manual-99` 失败 → 带反馈重试 → 第 2 次引用 `mcp-2026#01` 通过”，**未用真实模型 API 运行**；17.7 节的 JSON 配置仅作关系示意，未连接真实宿主验证，正文已标注。

---

### 第18章：MCP 实战（2026-12-18 新增）

- **路径**：`docs/18-mcp-practice/README.md`、`docs/18-mcp-practice/README.en-US.md`
- **性质**：原创章节
- **一手来源**：

| 来源 | 性质 | 本章用到的内容 |
|------|------|---------------|
| [MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28) | 官方规范 | 无状态自包含请求、`MCP-Protocol-Version` / `Mcp-Method` / `Mcp-Name` 头、安全与信任原则、Skills over MCP 扩展 |
| [MCP Python SDK 仓库](https://github.com/modelcontextprotocol/python-sdk) · [What's New in v2](https://py.sdk.modelcontextprotocol.io/whats-new/) | 官方仓库/文档 | `MCPServer`（原 `FastMCP`）命名、`Client` 三种连接、`ToolError` 语义、`mcp.run` 的 `host`/`port` 参数 |
| [MCP Python SDK 2.3.0（PyPI）](https://pypi.org/project/mcp/2.3.0/) | 官方发布包 | 2026-12-18 实测版本 2.3.0，上传时间 `2026-10-02T22:06:52Z`，元数据 `Requires-Python >=3.10`（README 写 3.11+） |

- **原创部分**：项目笔记 MCP Server（`search_notes` / `get_note` 工具、`note://{note_id}` 资源模板、`research_brief` 提示词、stdio 与 Streamable HTTP 双启动）；stdio 与 HTTP 客户端；把 MCP 工具转成 OpenAI 兼容 function schema 的宿主循环；安全清单与踩坑记录。
- **改动与验证**：新增 `code/ch18_mcp/01_notes_server.py`、`02_notes_client.py`、`03_http_client.py`、`04_agent_host.py` 并登记 manifest；`requirements.txt` 与 `code/README*.md` 将 `mcp[cli]` 提升为 `>=2.3.0`。环境为 Python 3.12.11 + `mcp` 2.3.0：示例 1–3 用真实 SDK 实测（含 8000 端口 Streamable HTTP 连接，正文贴出实际输出，协议版本实测 `2026-07-28`）；示例 4 用真实 SDK + 本地 mock `/chat/completions` 验证工具调用往返，**未用真实模型 API 运行**；`mcp dev` 与 MCP Inspector 未实际启动，正文已标注。

---

### 第19章：Agent Skills 实战——拿女娲.skill 讲解（2026-12-18 新增）

- **路径**：`docs/19-skills-practice/README.md`、`docs/19-skills-practice/README.en-US.md`
- **性质**：原创拆解与实战章节
- **一手来源与实测事实**：

| 来源 | 性质 | 本章用到的内容 |
|------|------|---------------|
| [Agent Skills 规范](https://agentskills.io/specification) | 官方规范 | `name`（≤64、小写字母数字连字符、与父目录一致）、`description`（1–1024 字符）、`compatibility`（≤500）、`metadata`、实验性 `allowed-tools`；`SKILL.md` 500 行/5000 token 建议；三级渐进披露与一层相对引用 |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) · [skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref) | 官方仓库/校验器 | `skills-ref validate` 用法与实测输出 |
| [alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill) | 开源仓库（MIT），2026-12-18 GitHub API 实测：**40,710 Star / 5,118 Fork**，未归档，`pushed_at=2026-12-10T21:48:40Z`；克隆 `main` HEAD `f6bd92f`（2026-12-11） | `SKILL.md` 235 行、`description` 344 字符、`name: huashu-nuwa`、`metadata.version: 2.0.2`；`references/` 8 文件、`scripts/` 4 文件、`assets/` 4 文件；`examples/` 实际 15 个子目录（README 写 13+1）；`package.json` 版本 2.0.1；六步工作流与 `quality_check.py` |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | 安装器仓库 | 女娲 README 中的 `npx skills add alchaincyf/nuwa-skill` 来源；作者未实际运行安装器 |
| [MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28) | 官方规范 | Skills over MCP 可选扩展、Skill 与 MCP 的分工 |

- **原创部分**：女娲 6 个设计拆解、标准库最小检查器 `01_skill_check.py`、`meeting-notes-cleaner` 示例 Skill 与三项测试、踩坑记录与练习。
- **改动与验证**：新增 `code/ch19_skills/01_skill_check.py` 并登记 manifest。实际运行结果：官方 `skills-ref validate` 检查直接克隆为 `nuwa-skill` 的目录失败（`Directory name 'nuwa-skill' must match skill name 'huashu-nuwa'`），改名为 `huashu-nuwa` 后输出 `Valid skill`，官方 `steve-jobs-perspective` 示例同样通过；女娲 `scripts/quality_check.py` 在 `examples/steve-jobs-perspective` 上输出 15 项机检通过并提示继续三项测试；本章检查器在两种目录名下的输出已写入正文。**未运行 `npx skills add` 安装器，也未在 Claude Code 等 Host 中实际触发女娲生成技能**（正文已标注）。

---

### 全站体检与结构优化（2026-12-18）

- **性质**：结构调整与纠错，不引入新知识点或新转译内容
- **改动**：
  1. 早期草稿 `GitHub_AI_Agent_教学开源项目完全指南.docx`（标注日期 2026-04-25，资源指南风格）从仓库根目录移入 `archive/`，新增中英文归档说明（只留档、不作为现行教材）；全仓库无任何文档引用该文件，移动不产生断链。
  2. 新增 `docs/README.md` 与 `docs/README.en-US.md` 章节目录索引（按六大部分分组、中英互链，章节标签与根 README 一致）；根 README 中英文新增“仓库结构”一节与路线图处的索引入口。
  3. 修复 17 个英文页（第1–14章、SOURCES、CONTRIBUTING、code/README）页首“简体中文”为纯文本不可点击的问题，改为指向对应中文页的链接；英文根 README 的切换样式一并统一。
  4. 修正第13章“接下来学什么”的过时表述：原文指向“路线图中标记 🚧 的章节（LangGraph、Dify、RAG、毕业项目）”，这些章节均已成稿，改为直接链接第14–17章，并在页脚补“下一章：第14章”导航（中英同步）。
- **外链复核记录**：2026-12-18 对全仓库 Markdown 的 130 个外链做并发 HTTP 检查（排除动态徽章、示例端点与模板占位符）。5 个 `{domain}`、`{repo}` 等模板占位符属正常文档写法；其余未发现失效链接。部分域名在本机因网络限制或反爬返回 000/403，其中 ai.google.dev、ai.meta.com、py.sdk.modelcontextprotocol.io、docs.dify.ai（2 条）、agentic-commerce.dev 的 PDF、developers.openai.com 均经网页抓取确认可访问；`opensource.googleblog.com` 整个域名在本机受网络限制无法直接验证，未发现失效证据，按原样保留。
- **验证**：`python3 tools/check_repo.py` 全部检查通过；本轮未改动任何代码块，`code/` 57 个脚本保持不变。

---

### 五项深度优化（2026-12-18）

- **性质**：工程化与教学结构优化，不引入新知识点；所有新增表述均基于本仓库代码实测或官方渲染校准
- **改动与验证**：
  1. **CI 真跑免密钥离线示例**：新增 `tools/offline_examples.json`（17 个白名单条目）与 `tools/run_offline_examples.py`（标准库实现：独立临时目录、显式移除 `API_KEY`/`BASE_URL`/`MODEL`、90 秒超时），`check.yml` 新增运行步骤。17 个示例在本机 Python 3.12.11 全部实测通过；`ch13_evals/tracing_min.py` 因依赖 opentelemetry 未入选，`ch19_skills/01_skill_check.py` 用最小合规技能夹具传参运行。
  2. **补齐踩坑记录**：第1、3、6、7、8、17章新增踩坑记录（中英），原小结节号顺延（1.9→1.10、3.8→3.9、6.10→6.11、7.5→7.6、8.10→8.11、17.10→17.11），全仓库无对这些节号的交叉引用。第6章 `execute_python_code` 的 docstring 原写“安全执行”，实际实现是 `subprocess.run` + 30 秒超时、无隔离，已改为如实表述并在正文与踩坑记录中说明；`code/` 由文档重新生成。
  3. **页内目录与锚点校验**：第4–8章中英页首新增折叠式目录（共 98 条目录项）；`doc_utils.py` 新增 `heading_slug` / `heading_anchors`，`check_repo.py` 新增 `check_anchors`。slug 规则用 GitHub 官方 `/markdown` 渲染 API 对全仓库 1191 个标题逐一校准（初版 8 处不一致均为带圈数字①–④，修正后全部一致）。
  4. **练习思路提示**：全部 19 章练习节末尾新增折叠式提示（中英各 56 条），只给方向不给完整答案；提示内容对照各章正文与代码写成。
  5. **仓库元数据**：新增 `.github/dependabot.yml`（pip 与 github-actions 每周巡检）；GitHub topics 由 12 个扩至 20 个（新增 mcp、model-context-protocol、a2a、agent-skills、context-engineering、langgraph、dify、python），简介更新为含“19 章中英双语、CI 真跑示例”的表述；discussions 原已开启，未改动。
- **验证**：`python3 tools/check_repo.py` 全部检查通过（内部链接 517、页内锚点 105、代码块 186、脚本 57）；`python3 tools/run_offline_examples.py` 17/17 通过；`compileall` 通过。

---

## 三、未采用转译的部分

以下章节为**完全原创**，本次更新未改动其技术内容（仅修正导航链接）：

- 第2章 LLM 基础入门
- 第3章 Agent 的核心组件
- 第4章 手写第一个 Agent
- 第5章 让 Agent 拥有记忆
- 第6章 让 Agent 使用工具（仅在末尾增加通往第9章的衔接段落）
- 第7章 让 Agent 学会规划
- 第8章 Agent 行为工程

第14章（2026-12-17 新增）、第15–19章（2026-12-18 新增）为原创章节，不属于转译；其来源与验证记录见上文。

---

## 四、许可与署名

- 本项目整体采用 [MIT License](LICENSE)。
- 转译与整合内容均在章首标注来源与链接，并在本文件登记。引用的官方规范、公告、论文的事实性内容按其原始许可与署名要求处理；本项目不主张对原文的所有权。
- 若你认为某处引用标注不完整或署名有误，欢迎提交 Issue 或 PR 指正，我们会优先处理。

---

## 五、时效性声明

- 本次更新的核查日期：**2026-11-23**。
- 第14章（LangGraph 实战）的核查与实测日期：**2026-12-17**。
- 第15章（Dify 与低代码平台）的核查日期：**2026-12-18**；仓库数据为当日 GitHub API 实测，接口与许可证对照官方文档与仓库原文核对；两个示例脚本仅用本地 mock 服务验证，**未连接真实 Dify 实例运行**。
- 第16–19章（RAG、毕业项目、MCP 实战、Agent Skills 实战）的核查与实测日期：**2026-12-18**。第16章示例 1、2，第17章示例 1、3，第18章示例 1–3 已实际运行；第16章示例 3、第17章示例 2、第18章示例 4 仅用本地 mock 验证模型接口部分；第19章实际运行了官方 `skills-ref validate`、女娲 `quality_check.py` 与本仓库检查器，但未运行 `npx skills add` 安装器、未在具体 Host 中触发女娲生成技能；第17章 17.7 节 JSON 配置仅作示意。
- 全仓库模型名称与默认模型（第2章、第5章及各章代码默认值）的核查日期：**2026-12-17**，仅依据各厂商官方文档，未用真实 API Key 调用新模型验证。
- 协议版本、仓库状态、产品退役计划均可能变化。正文中的版本号与状态请以对应官方页面为准。
- 第19章引用的女娲仓库数据为 2026-12-18 GitHub API 实测；Star 数与文档内容可能变化，引用前请重新测量。
- 第9章 Swift SDK Tier 1 与 Tier 1 名单更新的核查日期：**2026-12-19**，依据 MCP 官方博客 2026-12-17 公告并与 Swift.org 同日公告交叉核对。
- 第9章 Claude Code MCP 事件 beta 的核查日期：**2026-12-20**，依据 claude.com 官方 changelog（2026-12-15）实测抓取，英文 changelog 与配套文档链接均 200 可达。
- 第14章 langgraph 1.3.5 / prebuilt 1.2.0 更新的核查日期：**2026-12-21**，依据 GitHub Releases tag `1.3.5` 与 `prebuilt==1.2.0` 正文、PyPI `langgraph` 元数据（version 1.3.5、requires_python >=3.11、prebuilt>=1.2.0）实测；本章示例仍 pin 1.3.4 实测，未因升级改写"已验证"表述。
- 第9章 TypeScript SDK v2.6.0 / 1.32.3 更新的核查日期：**2026-12-22**，依据官方 GitHub Releases tag `v2.6.0` 与 `1.32.3` 正文（published 2026-12-17）与 server CHANGELOG v2.6.0 原文实测，三个链接均 200 可达；本节仅文本核对，**未实际运行**。
- 第9章 Python SDK v2.4.0 / v2.4.1 / 1.30.1 更新的核查日期：**2026-12-23**，依据官方 GitHub Releases 三个 tag 正文实测（published 2026-12-18 / 2026-12-21），三个链接均 200 可达；Skills 的 SEP-2640 与 TS SDK CHANGELOG 记录交叉一致；本节仅文本核对，**未实际运行**。
- 审查复核（2026-12-23，纠错审查轮）：第9章 Python SDK 小节原句把第19章 Agent Skills 格式规范与 SEP-2640 混同；依据[官方 SDK Skills 文档](https://py.sdk.modelcontextprotocol.io/advanced/skills/)（“SEP-2640 defines a convention for serving Agent Skills over MCP”，技能格式指向 agentskills.io）将中英表述改正为“SEP-2640 是服务约定、agentskills.io 是格式规范”，并在该节来源行补登文档链接；其余逐条复测（三个 release 正文、外链 200、check_repo）无误。
- 第14章 langgraph 1.3.6 / checkpoint 4.4.2 更新的核查日期：**2026-12-24**，依据 GitHub Releases tag `1.3.6` 与 `checkpoint==4.4.2` 正文（published 2026-12-22）与 PyPI `langgraph` 元数据（version 1.3.6、requires_python >=3.11、langgraph-checkpoint<5.0.0,>=4.4.2）实测；两条 PR 链接实测 200；本章示例仍 pin 1.3.4 实测，未因升级改写"已验证"表述。
- 建议读者使用[第11章 11.5 节的脚本](docs/11-frameworks-2026/README.md)自行核查仓库活跃度，而不是依赖任何教程（包括本项目）中的快照数字。
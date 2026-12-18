# 可运行示例代码

本目录是各章示例的**可直接运行版本**。

**简体中文** | [English](README.en-US.md)

**这些文件不是手工维护的**：它们由 `tools/extract_code.py` 从 `docs/` 的 Markdown 代码块中抽取生成，文档是唯一的真源。CI 会逐个比对，**直接改这里的文件会导致检查失败**。

要改代码，请改对应章节的 Markdown，然后运行：

```bash
python tools/extract_code.py   # 重新生成本目录
python tools/check_repo.py     # 自检
python tools/run_offline_examples.py   # 真跑免密钥离线示例
```

---

## 统一的配置约定

全项目只使用**三个环境变量**，所有章节、所有脚本一致：

| 变量 | 含义 | 默认值 |
|------|------|--------|
| `API_KEY` | LLM 服务商的密钥 | `your-api-key`（请务必替换） |
| `BASE_URL` | OpenAI 兼容接口地址 | `https://api.openai.com/v1` |
| `MODEL` | 模型名 | `gpt-6.2-sol` |

```bash
export API_KEY="你的密钥"
export BASE_URL="https://api.openai.com/v1"   # DeepSeek、通义千问等兼容端点也可以
export MODEL="gpt-6.2-sol"
```

**唯一的例外**：第8章（Agent 行为工程）默认 `MODEL=gpt-6.3-astra`，因为该章研究的是指令遵循，对模型能力更敏感。它同样只读 `MODEL`，你可以随时覆盖。

> 默认模型 `gpt-6.2-sol` 与第8章的 `gpt-6.3-astra` 是 2026-12 的 OpenAI 模型（依据官方文档，见 [SOURCES.md](../SOURCES.md)）。换用其他兼容平台时只需覆盖 `BASE_URL` 与 `MODEL`（例如 DeepSeek 填 `https://api.deepseek.com` + `deepseek-flash`，通义千问填 `qwen3.8-flash`，智谱填 `glm-4.7-flash`）。

> ⚠️ **不要用 `OPENAI_API_KEY` / `OPENAI_BASE_URL`**，也不要写无参的 `OpenAI()`。
> 无参构造只会读 `OPENAI_*` 那一套变量，按本项目 README 配置环境时会直接认证失败。
> CI 的约定检查会把这两种写法判为不通过。

## 安装依赖

```bash
# 需要 Python 3.11+（第9章的 MCP SDK 有硬性要求）
python --version
pip install -r requirements.txt
```

只学某一章时，可以只装对应依赖：

| 章节 | 需要的包 |
|------|---------|
| 第2–8章 | `openai`、`python-dotenv` |
| 第9章 | `mcp[cli]>=2.3.0`（另需 `openai` 用于 bridge 示例） |
| 第10章 | `openai` |
| 第11章 | 无（只用标准库；可选 `GITHUB_TOKEN` 提高 API 限额） |
| 第12章 | `requests` |
| 第13章 | `openai`、`opentelemetry-api`、`opentelemetry-sdk` |
| 第14章 | `langgraph`（示例 1、2 只需它；示例 3 另需 `langchain-openai`） |
| 第15章 | 无（只用标准库；但需要可访问的 Dify 实例与已发布的 Workflow 应用） |
| 第16章 | 无（只用标准库；示例 3 接模型时需设置 `API_KEY` / `BASE_URL` / `MODEL`） |
| 第17章 | 无（只用标准库；示例 1、3 免密钥，示例 2 需 OpenAI 兼容接口） |
| 第18章 | `mcp[cli]>=2.3.0`（示例 1–3 只用 SDK；示例 4 还需 OpenAI 兼容接口） |
| 第19章 | 无（只用标准库；完整规范校验可选装官方 `skills-ref`） |

## 目录与章节对照

| 目录 | 对应章节 | 说明 |
|------|---------|------|
| `ch02_llm_basics/` | [第2章](../docs/02-llm-basics/README.md) | LLM 调用、System Prompt、Few-shot、思维链、多轮对话 |
| `ch03_agent_components/` | [第3章](../docs/03-agent-components/README.md) | Function Calling 基本流程 |
| `ch04_first_agent/` | [第4章](../docs/04-first-agent/README.md) | 从调用 LLM 到完整 ReAct 循环 |
| `ch05_agent_memory/` | [第5章](../docs/05-agent-memory/README.md) | 短期记忆、长期记忆、完整记忆 Agent |
| `ch06_agent_tools/` | [第6章](../docs/06-agent-tools/README.md) | 代码执行器、文件操作、搜索、数据库、多工具 Agent |
| `ch07_agent_planning/` | [第7章](../docs/07-agent-planning/README.md) | Plan-and-Solve 与反思机制 |
| `ch08_behavior_engineering/` | [第8章](../docs/08-agent-behavior-engineering/README.md) | 行为规范、门控、子代理调度 |
| `ch09_mcp/` | [第9章](../docs/09-mcp/README.md) | MCP Server / Client / 与 ReAct 的桥接 |
| `ch10_context_engineering/` | [第10章](../docs/10-context-engineering/README.md) | 清理、压缩、记事、子代理隔离 |
| `ch11_frameworks/` | [第11章](../docs/11-frameworks-2026/README.md) | 框架活跃度核查脚本 |
| `ch12_a2a/` | [第12章](../docs/12-multi-agent-a2a/README.md) | 最小 A2A 客户端 |
| `ch13_evals/` | [第13章](../docs/13-agent-evals/README.md) | 稳定性指标、轨迹检查、裁判、自检、埋点 |
| `ch14_langgraph/` | [第14章](../docs/14-langgraph/README.md) | 最小图、持久化与 interrupt、手搭 ReAct 图 |
| `ch15_dify/` | [第15章](../docs/15-dify/README.md) | Dify Workflow 的阻塞调用与流式 SSE 调用（需 Dify 实例） |
| `ch16_rag/` | [第16章](../docs/16-rag-agent/README.md) | 句边界切块、BM25 检索、带引用审计的 RAG 问答 |
| `ch17_capstone/` | [第17章](../docs/17-capstone/README.md) | 研究助手离线基线、引用审计重试循环、Hit@3/MRR 评测 |
| `ch18_mcp/` | [第18章](../docs/18-mcp-practice/README.md) | 笔记 MCP Server、stdio/HTTP 客户端、Function Calling 宿主循环 |
| `ch19_skills/` | [第19章](../docs/19-skills-practice/README.md) | Agent Skill 目录最小检查器（教学用） |

## 几个可以直接跑、不需要密钥的例子

```bash
# 最小 LangGraph 图（纯计算，无需联网）
python code/ch14_langgraph/01_min_graph.py

# 持久化与 interrupt 人机协作（无需联网，也不需要 API Key）
python code/ch14_langgraph/02_checkpoint_interrupt.py

# 稳定性指标：pass@k 与 pass^k（纯计算，无需联网）
python code/ch13_evals/pass_metrics.py

# 框架活跃度核查（需要联网；不设 GITHUB_TOKEN 也能跑，只是有速率限制）
python code/ch11_frameworks/check_repos.py

# 第16章：BM25 检索与 RAG（标准库，无需密钥）
python code/ch16_rag/02_bm25_retriever.py

# 第17章：研究助手离线基线与 5 条黄金问题评测（标准库，无需密钥）
python code/ch17_capstone/01_research_core.py
python code/ch17_capstone/03_eval_capstone.py
```

其余示例需要有效的 `API_KEY`，或需要先安装依赖/启动本地服务（第9章与第18章需 `mcp[cli]>=2.3.0`，第9章/第18章 HTTP 示例需先启动本地 MCP 服务器，第12章需要一个可访问的 A2A Agent 地址）。第16章示例 3、第17章示例 2、第18章示例 4 需要模型接口，作者仅用本地 mock 验证，未用真实模型 API 运行。

## 关于"可运行"的诚实说明

- CI 对**全部文档代码块和本目录所有文件**做语法编译检查，校验文档与代码同步、内部链接与页内锚点有效，并**真跑 `tools/offline_examples.json` 登记的 17 个免密钥离线示例**（独立临时目录、无密钥、无联网）。
- CI **不会**调用 LLM API 或启动外部服务来跑其余脚本 —— 那需要密钥和外部依赖。
- 因此"语法正确、链接有效、文档与代码一致、离线示例可运行"是有机制保障的；**需要密钥/依赖的示例"在你的环境上一次跑通"仍需要你自己验证**。遇到出入请提 Issue。
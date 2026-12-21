# AI Agent from Beginner to Practice

> Authors: Qingsong & Sangye (青松与桑叶) | Understand the essence, rather than stacking frameworks

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![check](https://github.com/2182977liu-bit/awesome-ai-agent-learning/actions/workflows/check.yml/badge.svg)](https://github.com/2182977liu-bit/awesome-ai-agent-learning/actions/workflows/check.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Updated](https://img.shields.io/badge/content-2026.12-brightgreen)

[简体中文](README.md) | **English** (this page)

> This is the English edition of the README. **Every chapter also has a full English edition** (`docs/*/README.en-US.md`), sitting side by side with the original Chinese chapter; each page carries a language switcher at the top. One exception: the 57 scripts under `code/` are generated from the Chinese documents, so their comments and prompt strings stay in Chinese.

## Foreword

From 2024 to 2025, AI Agents experienced explosive growth. And in 2026, the field changed more than in the previous two years combined: MCP became the de facto standard for tool connectivity and moved into the Linux Foundation, A2A enabled agents from different vendors to collaborate, AutoGen was archived as Microsoft merged two frameworks into one, and "context engineering" replaced "prompt engineering" as the new core topic.

**This repository went through a major update accordingly.** The old version was stuck in the 2024–2025 mindset, with half of the roadmap chapters left empty. This update fills in the five missing pieces — the protocol layer, context engineering, framework selection, multi-agent collaboration, and evaluation — and cleans up every dead link and outdated recommendation.

My teaching philosophy has not changed: **understand the principles first, then learn the frameworks; write code first, then study the theory.** Only by building an Agent from scratch in pure Python can you truly understand what frameworks like LangGraph and the Claude Agent SDK are doing for you. Otherwise, you are just calling APIs, not building intelligent agents.

One event in 2026 makes the value of this approach especially clear: **OpenAI announced that Agent Builder would be retired on November 30, 2026**, officially recommending the Agents SDK for workflows that need to keep running as code. Visual platforms come and go; the underlying principles stay.

The biggest difference between this tutorial and others: it is **hand-holding step-by-step**, **starts from zero**, and **every step is runnable**. It will not assume you already know something, will not skip any critical step, and will not bury you in jargon. Every line of code has Chinese comments, and every concept has a plain-language explanation.

> **About content sources**: the project is primarily original Chinese content. Chapters 9–13, added in 2026-11, were written by **translating and integrating multiple primary sources** — English first-party materials serve as the factual basis, reorganized and rewritten in Chinese, with original explanations, code, and exercises added. Chapters 14–19, added in 2026-12, are original chapters: statements about versions and API behavior were checked against official documentation and release records. The key-free / real-SDK examples in Chapters 14, 16, 17, 18, and 19 were actually run; examples needing a model or external service were verified with local mocks where noted. Chapter 15's examples were verified only with a local mock server, not against a real Dify instance; Chapter 18's Example 4 was not run against a real model API; Chapter 19 was not triggered inside a specific host (see each chapter for details). Each chapter lists its sources at the top; per-chapter details of sources, changes, and original parts are recorded in **[SOURCES.en-US.md](SOURCES.en-US.md)**.

## What You Will Gain

- 🧠 Understand the core principles of AI Agents (ReAct, tool calling, memory systems, planning and reflection)
- 💻 Build a complete Agent from scratch in pure Python without relying on any framework
- 🔌 Master **MCP** and turn tools into plug-and-play, cross-framework reusable standard components
- 🧮 Master **context engineering** so your Agent can work for hours without drifting
- 🧭 Read the **2026 framework landscape** and choose by scenario instead of memorizing leaderboards
- 🤝 Understand the **A2A protocol** so mutually opaque agents can collaborate safely
- 📊 Build an **evaluation and observability** loop, and decide on shipping with pass^k instead of "feels fine"
- 🎯 Runnable code at every step — learn by doing

## Who Should Read This

- Developers with basic Python skills (no AI background required)
- Engineers who want to understand Agent principles without slogging through papers
- Product managers / data analysts who want to boost their productivity with Agent technology
- Students who want to learn AI Agent technology systematically
- **Developers who read 2024–2025 tutorials and want to know what actually changed** (start directly from Chapter 9)

## Learning Roadmap

> Just browsing the chapter files? See the [docs/ chapter index](docs/README.en-US.md).

![Learning roadmap](docs/assets/fig-24-learning-roadmap.png)

<details>
<summary>Original ASCII diagram</summary>

```
Part 1          Part 2          Part 3                  Part 4              Part 5                  Part 6
Cognition  ──→  Building  ──→  Protocols & Context ──→  Frameworks & A2A ──→  Evals & Shipping ──→  Hands-On Extras
Essence         From zero       MCP + context eng.      Selection + multi    RAG + capstone          MCP + Skill practice
Ch 1-3          Ch 4-8          Ch 9-10                 Ch 11-12             Ch 13-17                Ch 18-19
```

</details>

### Part 1: Cognition — Understanding the Essence of Agents

| Chapter | Title | Core Content | Status |
|------|------|----------|------|
| Ch 1 | [What Is an AI Agent](docs/01-what-is-agent/README.en-US.md) | Definition, terminology vs RL agents, core capabilities, history (updated to 2026), quick reference to 2026 hot terms (section 1.6) | ✅ |
| Ch 2 | [LLM Basics](docs/02-llm-basics/README.en-US.md) | LLM principles, API calls, prompt engineering | ✅ |
| Ch 3 | [Core Components of an Agent](docs/03-agent-components/README.en-US.md) | Brain (LLM), tools, memory, planning | ✅ |

### Part 2: Building — Building an AI Agent from Scratch

| Chapter | Title | Core Content | Status |
|------|------|----------|------|
| Ch 4 | [Writing Your First Agent](docs/04-first-agent/README.en-US.md) | Basic LLM calls → adding tools → the ReAct loop | ✅ |
| Ch 5 | [Giving Agents Memory](docs/05-agent-memory/README.en-US.md) | Short-term memory, long-term memory, context management | ✅ |
| Ch 6 | [Giving Agents Tools](docs/06-agent-tools/README.en-US.md) | Function calling, custom tools, tool chains | ✅ |
| Ch 7 | [Teaching Agents to Plan](docs/07-agent-planning/README.en-US.md) | Plan-and-Solve, reflection, self-correction | ✅ |
| Ch 8 | [Agent Behavior Engineering](docs/08-agent-behavior-engineering/README.en-US.md) | Skills as code, anti-rationalization, gating systems, sub-agent architecture | ✅ |

### Part 3: Protocols & Context — The New Fundamentals of 2026 🆕

| Chapter | Title | Core Content | Status |
|------|------|----------|------|
| Ch 9 | [MCP: Plug-and-Play Tools](docs/09-mcp/README.en-US.md) | Host/Client/Server, Tools/Resources/Prompts, the 2026-07-28 stateless spec, MRTR | ✅ translated & integrated |
| Ch 10 | [Context Engineering](docs/10-context-engineering/README.en-US.md) | Attention budget, tool-result clearing, compaction, structured notes, sub-agent isolation, cross-window handoff | ✅ translated & integrated |

### Part 4: Frameworks & Collaboration — Selection and Practice 🆕

| Chapter | Title | Core Content | Status |
|------|------|----------|------|
| Ch 11 | [The 2026 Agent Framework Landscape](docs/11-frameworks-2026/README.en-US.md) | Framework comparison, ecosystem shifts (AutoGen archived), scenario-based selection, activity self-check script | ✅ integrated |
| Ch 12 | [Multi-Agent Collaboration & A2A](docs/12-multi-agent-a2a/README.en-US.md) | Four collaboration patterns, Agent Card, task lifecycle, three protocol bindings, A2UI/AG-UI | ✅ translated & integrated |

### Part 5: Evaluation & Shipping — Homework Before and After Launch

| Chapter | Title | Core Content | Status |
|------|------|----------|------|
| Ch 13 | [Agent Evaluation & Observability](docs/13-agent-evals/README.en-US.md) | pass@k vs pass^k, hard trajectory constraints, LLM-as-judge, measurement error, OTel GenAI | ✅ integrated |
| Ch 14 | [LangGraph in Practice](docs/14-langgraph/README.en-US.md) | StateGraph, reducers, checkpointer persistence, interrupt human-in-the-loop, v2 streaming | ✅ original |
| Ch 15 | [Dify & Low-Code Platforms](docs/15-dify/README.en-US.md) | Workflow/Chatflow, Docker Compose self-hosting, Service API blocking and streaming, DSL, license, trade-offs | ✅ original |
| Ch 16 | [RAG Knowledge-Base Agents](docs/16-rag-agent/README.en-US.md) | Chunking with offsets, explainable BM25 baseline, hybrid retrieval and rerank, citation audit, separated retrieval/generation evaluation | ✅ original |
| Ch 17 | [Capstone: Intelligent Research Assistant](docs/17-capstone/README.en-US.md) | Offline baseline, citation audit and bounded retry, Hit@3/MRR regression, MCP + Skill architecture, launch checklist | ✅ original |

### Part 6: Hands-On Extras — Turning Tools and Procedures into Reusable Components 🆕

| Chapter | Title | Core Content | Status |
|------|------|----------|------|
| Ch 18 | [MCP in Practice](docs/18-mcp-practice/README.en-US.md) | Build a notes server with Python SDK 2.3.0: Tools/Resources/Prompts, stdio and Streamable HTTP, error semantics, Function Calling loop, security checklist | ✅ original |
| Ch 19 | [Agent Skills in Practice](docs/19-skills-practice/README.en-US.md) | Spec fields and progressive disclosure, six Nuwa Skill design ideas, real `skills-ref validate` runs, standard-library checker, write your own Skill | ✅ original |

> ✅ = completed | 🚧 = in progress | ⏳ = planned (all Chapters 1–19 on the roadmap are complete; no placeholder files)

## What Each Chapter Contains

Every chapter follows a consistent teaching structure:

- **Concept explanation**: core concepts in plain language with diagrams, no jargon overload
- **Complete code**: runnable Python code for every step, with detailed Chinese comments
- **Execution demo**: the run process and expected output
- **Hands-on exercises**: graded exercises at the end of each chapter, with collapsible approach hints (no full solutions)
- **Pitfall records**: common errors and how to troubleshoot them
- **Source statement** (translated chapters): primary sources and their usage listed at the top

## Repository Layout

![Repository layout](docs/assets/fig-25-repo-tree.png)

<details>
<summary>Original ASCII diagram</summary>

```text
awesome-ai-agent-learning/
├── README.md / README.en-US.md        # Project home: roadmap, resource tables, FAQ (bilingual)
├── docs/                              # 19 tutorial chapters, one directory each, numbered in learning order
│   ├── README.md / README.en-US.md    # Chapter index (grouped by the six parts)
│   └── 01-what-is-agent/ … 19-skills-practice/
│       ├── README.md                  # Original Chinese text (code blocks with Chinese comments)
│       └── README.en-US.md            # English edition (language switcher at the top)
├── code/                              # 57 runnable scripts extracted from the Chinese docs — never edit by hand
├── tools/                             # Self-check and code-extraction tooling (check_repo.py, extract_code.py, …)
├── archive/                           # Historical materials (early drafts, not current teaching material)
├── SOURCES.md / SOURCES.en-US.md      # Per-chapter sources, changes, and verification records
├── CONTRIBUTING.md / CONTRIBUTING.en-US.md  # Contribution guide
├── requirements.txt                   # Python dependencies
└── .github/                           # CI workflow and Issue/PR templates
```

</details>

Two structural conventions: **edit content only in `docs/`; regenerate `code/` with `python3 tools/extract_code.py`**; chapter directories stay flat and numbered instead of nested by topic, keeping the learning order obvious and external links stable.

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/2182977liu-bit/awesome-ai-agent-learning.git
cd awesome-ai-agent-learning

# 2. Install dependencies (Python 3.11+, required by the MCP SDK)
pip install -r requirements.txt

# 3. Configure your API key (these three variables are used project-wide;
#    any OpenAI-compatible endpoint works)
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"
export MODEL="gpt-6.2-sol"

# 4. Start learning! Beginners start at Chapter 1;
#    experienced readers can jump straight to Chapter 9 for what's new in 2026.
```

**Beyond the docs, there is a directly runnable code directory.** [`code/`](code/README.en-US.md) contains 57 example scripts extracted from the chapter Markdown by tooling; CI guarantees the two stay in sync:

```bash
# A few examples that run without any API key
python code/ch13_evals/pass_metrics.py        # feel the gap between pass@k and pass^k
python code/ch11_frameworks/check_repos.py    # verify framework activity (needs network)
python code/ch16_rag/02_bm25_retriever.py     # BM25 retrieval, standard library only
python code/ch17_capstone/01_research_core.py # capstone offline baseline, standard library only

# Self-check after editing docs (no dependencies required)
python tools/check_repo.py
python tools/run_offline_examples.py   # actually run the key-free offline examples (also dependency-free)
```

## Five Things You Must Know in 2026

If you last studied Agents in 2024–2025, the following five changes will directly overturn old assumptions. See the linked chapters for details.

| Change | Explanation | Details |
|------|------|------|
| **MCP became public infrastructure** | Donated by Anthropic to the Linux Foundation's AAIF in 2025-12; the 2026-07-28 spec switched to a **stateless core**, the biggest revision since its inception | [Ch 9](docs/09-mcp/README.en-US.md) |
| **Context engineering replaced prompt engineering** | Bigger windows don't fix attention dilution; clearing, compaction, note-taking, and isolation do | [Ch 10](docs/10-context-engineering/README.en-US.md) |
| **AutoGen is archived** | Microsoft merged AutoGen and Semantic Kernel into the Microsoft Agent Framework; do not pick AutoGen for new projects | [Ch 11](docs/11-frameworks-2026/README.en-US.md) |
| **A2A lets agents collaborate** | Over 150 supporting organizations at its first anniversary; joined AAIF in 2026-08 alongside MCP | [Ch 12](docs/12-multi-agent-a2a/README.en-US.md) |
| **Reliability matters more than peak capability** | Agents averaging >60% success on τ-bench drop below 25% at pass^8 | [Ch 13](docs/13-agent-evals/README.en-US.md) |

## Recommended Learning Resources

All entries below were re-measured via the GitHub API on **2026-12-18** (stars / archived status / last push).

### Systematic Tutorials

| Project | Description | Stars | Last Push | Link |
|------|------|------|---------|------|
| Datawhale Hello-Agents | The most systematic Chinese Agent tutorial | 90.2k | 2026-12-16 | [GitHub](https://github.com/datawhalechina/hello-agents) |
| Microsoft AI Agents for Beginners | Microsoft's official Agent beginner course | 83.4k | 2026-12-13 | [GitHub](https://github.com/microsoft/ai-agents-for-beginners) |
| GenAI Agents | A large collection of Agent implementations | 25.3k | 2026-11-24 | [GitHub](https://github.com/NirDiamant/GenAI_Agents) |
| AI Agents From Scratch | Build agents from zero, no framework dependency | 4.9k | 2026-12-14 | [GitHub](https://github.com/pguso/ai-agents-from-scratch) |

### Protocols & Standards (new in 2026, read these first)

| Project | Description | Stars | Last Push | Link |
|------|------|------|---------|------|
| MCP Specification | The tool-connectivity standard, 2026-07-28 edition | 10.0k | 2026-12-18 | [GitHub](https://github.com/modelcontextprotocol/modelcontextprotocol) |
| MCP Python SDK | Official Python implementation (v2 API) | 25.2k | 2026-12-18 | [GitHub](https://github.com/modelcontextprotocol/python-sdk) |
| MCP Servers | Official and community server collection | 93.0k | 2026-12-18 | [GitHub](https://github.com/modelcontextprotocol/servers) |
| A2A Protocol | The agent interoperability standard | 27.0k | 2026-12-16 | [GitHub](https://github.com/a2aproject/A2A) |
| Agent Skills Spec | An open format for reusable agent expertise | 28.2k | 2026-11-04 | [GitHub](https://github.com/agentskills/agentskills) |
| AGENTS.md | An open format for guiding coding agents | 26.1k | 2026-09-10 | [GitHub](https://github.com/agentsmd/agents.md) |
| Agentic AI Foundation | Neutral governance home of MCP / A2A / Agent Skills | — | — | [Website](https://aaif.io/) |

### Frameworks

| Project | Description | Stars | Last Push | Link |
|------|------|------|---------|------|
| LangGraph | Graph orchestration + persistence; first choice for complex stateful flows | 46.5k | 2026-12-18 | [GitHub](https://github.com/langchain-ai/langgraph) |
| LangChain | The LLM application framework with the broadest integration catalog | 150.9k | 2026-12-18 | [GitHub](https://github.com/langchain-ai/langchain) |
| Deep Agents | A long-task harness with built-in context management | 32.1k | 2026-12-18 | [GitHub](https://github.com/langchain-ai/deepagents) |
| OpenAI Agents SDK | Lightweight primitives + handoffs + guardrails | 31.3k | 2026-12-18 | [GitHub](https://github.com/openai/openai-agents-python) |
| Claude Agent SDK | The same agent loop that powers Claude Code | 8.8k | 2026-12-17 | [GitHub](https://github.com/anthropics/claude-agent-sdk-python) |
| CrewAI | Role-based multi-agent; fastest for prototypes | 62.0k | 2026-12-18 | [GitHub](https://github.com/crewAIInc/crewAI) |
| Google ADK | Multi-language, multimodal, deepest A2A support | 22.7k | 2026-12-18 | [GitHub](https://github.com/google/adk-python) |
| Microsoft Agent Framework | Official successor of AutoGen + Semantic Kernel | — | — | [Docs](https://learn.microsoft.com/agent-framework/) · [Go edition](https://github.com/microsoft/agent-framework-go) |
| Pydantic AI | Type-safe Python agents | 21.8k | 2026-12-18 | [GitHub](https://github.com/pydantic/pydantic-ai) |
| smolagents | A minimalist code-agent, great for reading the source | 30.9k | 2026-12-17 | [GitHub](https://github.com/huggingface/smolagents) |
| Mastra | A full-stack TypeScript agent framework | 30.3k | 2026-12-18 | [GitHub](https://github.com/mastra-ai/mastra) |
| Dify | Open-source LLM application development platform | 163.3k | 2026-12-18 | [GitHub](https://github.com/langgenius/dify) |
| ⚠️ Microsoft AutoGen | **Archived (read-only)**; use the Microsoft Agent Framework for new projects | 62.0k | 2026-11-12 | [GitHub](https://github.com/microsoft/autogen) |
| MetaGPT | Multi-agent meta-programming framework (updates have slowed) | 71.8k | 2026-01-21 | [GitHub](https://github.com/FoundationAgents/MetaGPT) |
| Langchain-Chatchat | Chinese knowledge-base Q&A (no updates for a year; choose with care) | 38.7k | 2025-11-10 | [GitHub](https://github.com/chatchat-space/Langchain-Chatchat) |

### Memory, Evaluation & Observability (new in 2026)

| Project | Description | Stars | Last Push | Link |
|------|------|------|---------|------|
| Mem0 | A memory layer for agents | 70.7k | 2026-12-16 | [GitHub](https://github.com/mem0ai/mem0) |
| Letta | Stateful agent services | 25.8k | 2026-10-18 | [GitHub](https://github.com/letta-ai/letta) |
| DeepEval | LLM / Agent evaluation framework | 20.3k | 2026-12-15 | [GitHub](https://github.com/confident-ai/deepeval) |
| Arize Phoenix | Tracing and evaluation | 12.7k | 2026-12-18 | [GitHub](https://github.com/Arize-ai/phoenix) |
| OpenLLMetry | OpenTelemetry-based LLM instrumentation | 7.6k | 2026-12-17 | [GitHub](https://github.com/traceloop/openllmetry) |
| τ²-bench | A multi-turn agent benchmark with policy constraints | 2.6k | 2026-12-17 | [GitHub](https://github.com/sierra-research/tau2-bench) |

**Inclusion criteria**: this list only accepts **publicly verifiable teaching projects or open-source codebases that directly help learners** — you can read the source, reproduce it, and it is not a pure traffic-redirect page. Third-party skill/tool marketplaces, paywalled platforms, and promotional submissions are out of scope. If you believe a project meets these criteria, feel free to open a PR explaining what problem it solves and how to reproduce it.

**Status annotation convention**: stars are a historical accumulation; `archived` status and the last push date reflect the current state. This list honestly marks archived and stalled projects instead of hiding them. You can re-verify with the [script from Chapter 11](docs/11-frameworks-2026/README.en-US.md).

## FAQ

**What background do I need?**

Just basic Python. If you can write simple functions and understand lists and dictionaries, you can start. No AI or ML background is required. Note that the MCP SDK in Chapter 9 requires **Python 3.11+**.

**Do I need a paid API?**

No. The tutorial supports multiple LLM providers; you can complete the exercises with free tiers from DeepSeek, Qwen, and others. An OpenAI API key works too.

**I already read 2024–2025 Agent tutorials. Do I need to start over?**

No. Chapters 1–8 cover principles and hand-written implementations, which have not gone stale. You can start directly from **Chapter 9** to catch up on the five new topics of 2026: MCP, context engineering, framework selection, A2A, and evaluation.

**Does the code run locally?**

Two layers, stated plainly:

- **What is mechanically guaranteed**: CI compiles every documentation code block (186 in total across Chinese and English) and all 57 scripts under `code/`, verifies doc-code sync, internal links and in-page anchors, and configuration conventions, and **actually runs the 17 key-free offline examples in the whitelist** (isolated temp directories, no keys, no network). It runs on every push and PR.
- **What is not mechanically guaranteed**: CI does **not** actually call LLM APIs or start services to execute these scripts (that would require keys and external services). So "runs on your machine on the first try" still needs your own verification.

If something fails to run, please open an Issue with the chapter, the error, and your environment — we will never claim "verified" for something unverified. Configuration conventions are in [code/README.en-US.md](code/README.en-US.md).

**Are there any chapters still unfinished?**

All Chapters 1–19 on the current roadmap are complete; there are no planned placeholder chapters. If you find a broken link, empty file, or inaccurate claim, please open an Issue.

**Is "Agent" / "planning" here the same as in reinforcement learning?**

No. In RL, an agent is the abstract decision-making entity interacting with an environment in an MDP, and planning means searching for optimal action sequences given a known environment model. This tutorial's AI Agent is an implementation with "an LLM as the decision core"; planning means task decomposition and step generation, with no explicit environment model and no optimality guarantee. See the full discussion and terminology table in [Chapter 1, sections 1.2 / 1.4](docs/01-what-is-agent/README.en-US.md).

**Could the translated content be distorted?**

Every translated chapter lists its primary sources at the top, and [SOURCES.en-US.md](SOURCES.en-US.md) records sources, changes, and original parts per chapter. Protocol field names, enum values, and version numbers are always checked against official specs; when secondary sources conflict with official ones, the official version wins and the conflict is noted in the text (e.g., the A2A version-number case). Vendor opinions are explicitly labeled and never treated as industry standards.

**How do I contribute?**

Issues for problems and suggestions are welcome, and so are PRs. See the [contributing guide](#contributing) below.

## Contributing

**The full contribution guide is in [CONTRIBUTING.en-US.md](CONTRIBUTING.en-US.md)** — local self-checks, configuration conventions, the code-sync mechanism, and translation registration requirements. The most common ways:

- **Open an Issue**: report errors, suggest improvements, or request new content (templates exist for bug reports and resource recommendations)
- **Open a PR**: fix bugs, improve code, add content, or translate docs
- **Write a new chapter**: open an Issue to discuss the outline first, then start writing once confirmed
- **Add pitfall records and eval sets**: among the most valuable contributions to this project
- **Translation submissions**: include source links and license notes, and register them in [SOURCES.en-US.md](SOURCES.en-US.md)

Run the self-check before submitting to save most of the back-and-forth:

```bash
python tools/check_repo.py
```

## Changelog

| Date | Content |
|------|------|
| 2026-12-21 | **Hand-drawn figures completed to 26**: the three remaining ASCII diagrams — the home learning roadmap (fig-24), the repository layout tree (fig-25), and the Chapter 8 controller–subagent pattern (fig-26) — replaced with hand-drawn PNGs, embedded in both languages with the original ASCII kept folded; all diagram code blocks in the current teaching material are now hand-drawn, `tools/diagrams/` source JSONs grown to 26 |
| 2026-12-18 | **Five deep optimizations**: (1) CI now actually runs key-free offline examples (`tools/offline_examples.json` whitelist of 17, isolated temp dirs, no keys, no network, all verified locally); (2) pitfall records added to Chapters 1, 3, 6, 7, 8, 17 (both languages), and the overstated "safely execute" wording of the Chapter 6 code executor corrected (subprocess + timeout is not a sandbox); (3) collapsible in-page TOCs added to Chapters 4–8 (both languages) and in-page anchor checking added to `check_repo` (slug rules calibrated against the official GitHub rendering API on 1,191 headings); (4) collapsible approach hints added to exercises in all 19 chapters (both languages, 56 hints per language, no full solutions); (5) weekly dependabot added, repo topics expanded to 20, description refreshed |
| 2026-12-18 | **Repository-wide review and structural cleanup**: moved the early draft `.docx` into `archive/` with an archive note; added a bilingual `docs/` chapter index and a "Repository Layout" section in the root README; made the "简体中文" switcher clickable on 17 English pages (Chapters 1–14 plus SOURCES/CONTRIBUTING/code) and unified the root English switcher style; Chapter 13's "What to Learn Next" now points to the finished Chapters 14–17 with next-chapter navigation; re-checked 130 external links (excluding placeholders and dynamic badges) with no dead links found |
| 2026-12-18 | **Completed all remaining roadmap chapters and added MCP and Agent Skills practice** (Chinese + English): Chapter 16, RAG Knowledge-Base Agents (chunker, standard-library BM25, citation-audited Q&A; Examples 1–2 actually run, Example 3 mock-tested only); Chapter 17, Capstone: Intelligent Research Assistant (offline extractive baseline, citation-audit retry loop, Hit@3/MRR evaluation; Examples 1 and 3 actually run, Example 2 mock-tested only); Chapter 18, MCP in Practice (notes server on mcp 2.3.0, stdio/Streamable HTTP clients, Function Calling loop; Examples 1–3 run with the real SDK, Example 4 with the real SDK plus a mock LLM); Chapter 19, Agent Skills in Practice (six design ideas dissected from Nuwa Skill, real `skills-ref validate` and Nuwa `quality_check.py` runs, standard-library checker); `code/` grew to 57 scripts (new `ch16_rag/`, `ch17_capstone/`, `ch18_mcp/`, `ch19_skills/`); `PLANNED_DIRS` is empty, Chapters 1–19 are all ✅; sources and verification boundaries registered in SOURCES |
| 2026-12-18 | **Added Chapter 15, Dify and Low-Code Platforms** (Chinese + English): Workflow / Chatflow, Dify DSL and `.ifpkg` app packages, Docker Compose self-hosting, blocking and streaming calls to the Service API (2 standard-library example scripts verified with a local mock server, not against a real Dify instance), 1.21.0 features and breaking changes, the modified Apache 2.0 license boundaries, and low-code vs code-first trade-offs; new scripts under `code/ch15_dify/`; Chapter 15 marked ✅ on the roadmap; sources registered in SOURCES |
| 2026-12-17 | **Added Chapter 1, section 1.6 "A Quick Reference to the Hot Agent Terms of 2026"** (Chinese + English; former sections 1.6–1.8 renumbered 1.7–1.9); **repository-wide model reference refresh**: Chapter 2's common-models table and platform configuration table, Chapter 5's context-window table, and Chapter 4's pitfall note updated to the December 2026 official vendor docs; the default `MODEL` in code examples changed from `gpt-4o-mini` to `gpt-6.2-sol` (Chapter 8 from `gpt-4o` to `gpt-6.3-astra`), and DeepSeek now uses `deepseek-flash` (the old `deepseek-chat` was retired on 2026-07-24); sources and check date recorded in SOURCES |
| 2026-12-17 | **Added Chapter 14, LangGraph in Practice** (Chinese + English): State / Reducer / super-steps, checkpointer and `thread_id`, `interrupt()` + `Command(resume=...)` human-in-the-loop, a hand-built ReAct graph, and `version="v2"` streaming; 3 example scripts registered under `code/ch14_langgraph/` (two require no key and were actually run on langgraph 1.3.4; example 3 was verified with a scripted fake model); Chapter 14 marked ✅ on the roadmap; sources and verification notes registered in SOURCES |
| 2026-12-14 | **Full English edition**: added `README.en-US.md` for Chapters 1–13 (the Chinese originals are kept, with a language switcher at the top of each page), plus `SOURCES.en-US.md`, `CONTRIBUTING.en-US.md`, `code/README.en-US.md`, and English Issue/PR templates; the English prose, code comments, and prompt strings are all translated, while the scripts under `code/` are still generated from the Chinese documents (Chinese comments kept) |
| 2026-11-23 | **Engineering**: added `code/` (41 runnable scripts auto-generated from the docs), the CI self-check workflow, `tools/` check scripts, `CONTRIBUTING.md`, and Issue/PR templates; fixed run failures caused by three different environment-variable styles in Chapters 8–13, unified project-wide to `API_KEY`/`BASE_URL`/`MODEL` |
| 2026-11-23 | Added Chapters 9–12 and the evaluation chapter (MCP / context engineering / framework landscape / A2A / evals); updated the Chapter 1 history to 2026; reorganized the roadmap and fixed all dead links; refreshed the resource tables with GitHub API measurements (marking AutoGen's archival, removing dead links); added SOURCES.md and requirements.txt |
| 2025 and earlier | Chapter 8 on agent behavior engineering; Agent-vs-RL terminology discussion and resource inclusion criteria; rewritten as an original Chinese tutorial |

## Acknowledgements

Thanks to the open-source community and all the excellent teaching projects. Special thanks to Datawhale, Microsoft, and the LangChain community for their sustained investment in AI education, and to Anthropic, Google, and the Linux Foundation / AAIF for their work on open protocols — the factual basis of Chapters 9–13 draws heavily on their public specs and engineering blogs, with detailed attribution in [SOURCES.en-US.md](SOURCES.en-US.md). And thanks to everyone who reads, suggests, and contributes.

## License

This project is open-sourced under the [MIT License](LICENSE); you are free to use, modify, and distribute it. Attribution for translated and integrated parts is in [SOURCES.en-US.md](SOURCES.en-US.md).

## About the Authors

**Qingsong & Sangye (青松与桑叶)** — developers who love AI technology and believe the best way to learn is by doing. The motivation for this tutorial is simple: to give everyone who wants to learn Agents a clear, actionable learning path. If you have questions along the way, feel free to reach out via GitHub Issues.

# Chapter 11: The 2026 Agent Framework Landscape and How to Choose

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **📌 Source statement for this chapter (integration + translation)**
> This chapter is **a multi-source integration**: the viewpoints in the English reviews and official docs below were cross-checked and then rewritten in Chinese, with contradictory or unverifiable claims removed.
> The star counts, archive status, and last-push dates in the table were re-measured by the authors through the GitHub API on **2026-12-18** — they are not second-hand numbers.
>
> | Source | Used for |
> |------|------|
> | [LangChain: The best AI agent frameworks in 2026](https://www.langchain.com/resources/ai-agent-frameworks) | Framework categories and ecosystem positioning (note: published by LangChain itself, so it has a standpoint) |
> | [Splunk: Top Agent Frameworks To Use in 2026](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html) | Each framework's architecture and version evolution |
> | [BetterClaw: Best AI Agent Frameworks 2026 (November update)](https://www.betterclaw.io/blog/ai-agent-frameworks) | Quick selection reference, news of Agent Builder's retirement |
> | [CannyForge: The State of Agent Frameworks — A 2026 Survey](https://cannyforge.dev/the-state-of-agent-frameworks-2026/) | MCP support and onboarding cost comparison |
> | [Gamut: Best AI Agent Frameworks in 2026](https://www.gamut.so/blog/best-ai-agent-frameworks-2026) | Language support and license comparison |
> | GitHub API measurements | Stars / archive status / last push |
>
> Full sources and a description of the changes are in [SOURCES.md](../../SOURCES.en-US.md).

> [简体中文](README.md) | **English** (this page)

---

## 11.1 Conclusion First: a Framework Is Not a Necessity

In Chapters 4–10 you already built a complete Agent by hand. **That is your moat.**

A framework is worth exactly three things:

1. **It saves repetitive work** — retries, streaming, concurrency, persistence: things you don't want to write again
2. **It gives you capabilities you didn't think of** — resuming from a checkpoint, human-in-the-loop interrupts, distributed execution
3. **It plugs you into an ecosystem** — hundreds of ready-made integrations, observability platforms, managed deployment

The cost is real too: **one more layer of abstraction is one more layer you have to dig through when something breaks.**

So the goal of this chapter is not "teach you to memorize a leaderboard" but to let you answer one question:

> **For my scenario, do I need a framework at all? If so, what exactly do I need it to do for me?**

---

## 11.2 What Happened in the Ecosystem in 2026

If the last Agent tutorial you read was from 2024–2025, the following will overturn what you think you know.

### ① AutoGen Is Archived

**This is the most important fact in the chapter.** Microsoft's AutoGen repository is marked **archived (read-only)** on GitHub. The authors verified through the GitHub API on 2026-11-23 that the `archived` field of `microsoft/autogen` is `true`; re-checked on 2026-12-15, 2026-12-16, and 2026-12-18, it is still `true`.

Microsoft merged AutoGen and Semantic Kernel into the **Microsoft Agent Framework** — it inherits AutoGen's event-driven actor core plus Semantic Kernel's enterprise-grade pipeline; workflows are composed of executors with typed edges and executed in supersteps. ([source](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html))

**What it means for you**: a huge number of "multi-agent tutorials" online still teach AutoGen. They are not wrong, but **you should not pick it for a new project**. Existing projects should evaluate migrating to Microsoft Agent Framework.

> Teaching tip: to judge whether an open-source project is still alive, three fields are enough — `archived`, `pushed_at`, and issue response speed. A runnable check script is at the end of this chapter.

### ② MCP Became the Common Foundation of Every Framework

MCP was donated by Anthropic in December 2025 to the Agentic AI Foundation under the Linux Foundation, and is now an openly governed standard. ([source](https://blog.modelcontextprotocol.io/))

The result: **your tool integrations became portable.** Write one MCP Server for an internal API and it works on any framework that supports MCP. ([source](https://www.gamut.so/blog/best-ai-agent-frameworks-2026))

This changes the weighting in a framework decision: **now that the tool layer is standardized, the risk of framework lock-in is smaller than before.** When you switch frameworks, the most expensive asset — the tool integrations — does not have to be rewritten.

### ③ A New Layer Appeared: the "Agent Harness"

A new category emerged in 2026: the **harness** — a ready-to-use execution shell for long tasks, with planning, context management, and subagent orchestration built in. The representative is LangChain's **Deep Agents**. ([source](https://www.langchain.com/resources/ai-agent-frameworks))

How it differs from a "framework": a framework gives you building blocks; a harness gives you an assembled machine. The context engineering techniques from Chapter 10 come built in.

### ④ Visual Builders Are Receding, Code-First Is Back

A landmark event: **OpenAI announced that Agent Builder will be retired on November 30, 2026**, officially recommending that workflows that must keep running as code move to the Agents SDK, and no-code needs move to Workspace Agents inside ChatGPT. ([source](https://www.betterclaw.io/blog/ai-agent-frameworks))

This confirms the path this tutorial has taken since Chapter 1: **understand the principles first, write the code first.** Visual platforms will come and go; the underlying principles will not.

---

## 11.3 A Side-by-Side Comparison of Mainstream Frameworks

Stars / archive status / last push below are **GitHub API re-measurements on 2026-12-18**; architecture and positioning come from the sources listed above.

| Framework | Language | Orchestration model | Stars | Last push | License | Best for |
|------|------|---------|------|---------|------|--------|
| **LangGraph** | Python / TS | Directed graph + state machine, cycles allowed | 46.5k | 2026-12-18 | MIT | Complex stateful flows needing precise control flow, persistence, and resume-from-checkpoint |
| **LangChain** | Python / TS | Components + integration layer | 150.9k | 2026-12-18 | MIT | The widest integration catalog, fast prototyping |
| **Deep Agents** | Python / TS | Agent harness | 32.1k | 2026-12-18 | See repo | Long-running research/coding tasks where you want context management out of the box |
| **OpenAI Agents SDK** | Python / TS | Lightweight agent loop + handoffs | 31.3k (Py) | 2026-12-18 | MIT | Mostly OpenAI; want minimal abstraction and clean agent handoffs |
| **Claude Agent SDK** | Python / TS | Autonomous loop + Skills + subagents | 8.8k (Py) | 2026-12-17 | MIT | Long-running coding, OS-level automation, deep MCP usage |
| **CrewAI** | Python | Role-based crews + Flows | 62.0k | 2026-12-18 | MIT | Modeling "a team of experts"; the fastest multi-agent prototype |
| **Microsoft Agent Framework** | .NET / Python / Go | Graph + conversational, superstep execution | Go version 0.7k | 2026-12-18 | MIT | Azure / .NET stacks; the official successor to AutoGen and Semantic Kernel |
| **Google ADK** | Python / Go / Java / Kotlin / TS | Graph execution engine since 2.0 | 22.7k (Py) | 2026-12-18 | Apache-2.0 | GCP-native, multimodal, multi-language teams; deepest A2A support |
| **Pydantic AI** | Python | Type-safe agents + durable execution | 21.8k | 2026-12-18 | MIT | Already using Pydantic; want type safety and easy model swapping |
| **Mastra** | TypeScript | Visual IDE + agent primitives | 30.3k | 2026-12-18 | See repo | Full-stack TypeScript teams |
| **smolagents** | Python | Minimal code-agent | 30.9k | 2026-12-17 | Apache-2.0 | Want to read every line of the source; teaching and lightweight scenarios |
| **Strands (AWS)** | Python | Harness SDK | 9.5k | 2026-12-18 | Apache-2.0 | AWS stacks |
| ~~AutoGen~~ | Python / .NET | Conversational multi-agent | 62.0k | **Archived** | CC-BY-4.0 | ❌ Do not pick for new projects; migrate to MS Agent Framework |

> ⚠️ **About scores**: many "2026 framework rankings" online give precise scores like 9.4 and 8.5. This chapter **does not adopt** those numbers — they come from each outlet's own methodology, with opaque samples, task sets, and weights, and are not comparable across articles. This table keeps only **verifiable objective fields** and **qualitative judgments with a clear source**.

### A Few Evolutions Worth Calling Out

- **Google ADK 2.0** (Python in May 2026, Go in June) is a real architectural change: it moved from a hierarchical agent executor to a **graph execution engine**, where agents, tools, and functions are all evaluated as graph nodes. It also has the deepest A2A support — after all, Google wrote the protocol. ([source](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html))
- **OpenAI Agents SDK** appeared in March 2025 as the production successor to Swarm, with three core concepts: agents / handoffs / guardrails; in April 2026 it added a native sandbox layer for agents that execute code. ([source](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html)) It now supports 100+ models through LiteLLM, so it is no longer OpenAI-only.
- **LangGraph** is positioned as a "low-level orchestration framework and runtime", focused on durable execution, persistence, streaming, and human-in-the-loop. Its reason to exist is plain: **chain pipelines cannot loop, and Agents need loops.** ([source](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html))

### LangGraph 1.3 (December 2026): Three Things That Directly Affect Your Code

The facts in this section come from the LangGraph official repository's Releases and PR text, plus PyPI package metadata. **The authors did not install and run it locally**; we only verified version numbers, `requires_python`, and the official wording (during the 2026-12-16 correction review, langgraph 1.3.3 was installed on Python 3.12 and the deprecation warning from v3 event streaming in item 2 was reproduced; the remaining items were not verified at runtime).

1. **Python 3.10 support is gone; you need 3.11+.** langgraph 1.3.0 was uploaded to PyPI on 2026-12-08, followed by 1.3.1 / 1.3.2 on 12-10 and 1.3.3 on 12-12 ([Releases](https://github.com/langchain-ai/langgraph/releases)). On PyPI, `langgraph` 1.3.3, `langgraph-checkpoint` 4.4.0 and `langgraph-sdk` 0.4.17 all declare `requires_python` as `>=3.11`. If your environment is still on Python 3.10, switch the interpreter before upgrading.
2. **v3 event streaming is deprecated, with removal planned in 1.4.0.** Since 1.3.3, every call to `stream_events(version="v3")` and `astream_events(version="v3")` emits a `LangGraphDeprecatedSinceV13` warning at the caller's line (it is a `DeprecationWarning` subclass, **not an exception** — the call returns normally; Python ignores `DeprecationWarning` outside `__main__` by default, so catch it in tests with `warnings.catch_warnings` or `pytest.warns`. See [PR #10137](https://github.com/langchain-ai/langgraph/pull/10137); verified in the langgraph 1.3.3 source and at runtime); the official replacement is `stream()` / `astream()` with `stream_mode` and `version="v2"`, and the migration guide is the [event-streaming migration page](https://docs.langchain.com/oss/python/migrate/event-streaming). In the same batch, the SDK's `client.threads.stream()` was deprecated as well, with removal planned in `langgraph-sdk` 0.5.0; use `client.runs.stream()` / `client.runs.join_stream()` / `client.threads.join_stream()` instead ([PR #10138](https://github.com/langchain-ai/langgraph/pull/10138)). Note: graphs compiled with `compile(transformers=...)` stay silent.
3. **TranscriptChannel: the message list is no longer written in full into every checkpoint.** This is a beta channel ([PR #10089](https://github.com/langchain-ai/langgraph/pull/10089), merged 2026-12-10, wired into Pregel since 1.3.2) that stores the message list as an append-only transcript through the saver's transcript API: the checkpoint holds only a pointer, `_TranscriptRef(transcript_id, head)`, and each message is written once as `_TranscriptEntry(seq, message_id, value)`. Nodes see the same list as with `add_messages`, and `Overwrite` still replaces the whole list; a message without a non-empty string `id` raises `InvalidUpdateError`; if a write leaves the list unchanged, it does not create a new version the way `BinaryOperatorAggregate` does.

> **Vendor announcement (not an industry standard)**: langgraph-cli 0.5.2 (2026-12-15) adds a deprecation warning to `langgraph up`, pointing to `langgraph dev` (requires `langgraph-api` >= 0.19.0) or `langgraph build` plus LangSmith / standalone deploys, and notes that `up` usage is billed as a self-hosted standalone Agent Server starting 2027-01-04 ([PR #10110](https://github.com/langchain-ai/langgraph/pull/10110)). This is LangChain adjusting its own product line and has nothing to do with other frameworks.

**What this means for learners**: [Chapter 14](../14-langgraph/README.en-US.md) of this tutorial (LangGraph in Practice) targets the 1.3.x API — that is, `stream(stream_mode=..., version="v2")` rather than v3 event streaming.

---

## 11.4 Choosing by Scenario (Not by Score)

This table is more useful than any leaderboard. Find your scenario first, then look at the candidates.

| Your scenario | First choice | Why |
|---------|------|------|
| Learning the principles, want to read every line | **No framework** (this tutorial's Chapters 4–10) or smolagents | The fewer abstraction layers, the more thoroughly you learn |
| Complex stateful flow; need resume and human approval | **LangGraph** | Graph + persistence was designed for exactly this |
| Long research/coding; don't want to write context management | **Deep Agents** or **Claude Agent SDK** | The harness has Chapter 10's techniques built in |
| Already in the OpenAI ecosystem; need voice/realtime | **OpenAI Agents SDK** | Handoffs map naturally to "interrupt + transfer to a specialist" |
| Heavy multimodal, GCP-native, multi-language team | **Google ADK** | Native bidirectional audio/video + five languages |
| .NET / Azure / need enterprise governance | **Microsoft Agent Framework** | The official successor, with a complete enterprise pipeline |
| Modeling the business as "a team of experts" | **CrewAI** | Role-based modeling is the most intuitive; fastest prototype |
| Python type safety; switch models often | **Pydantic AI** | Types are the contract |
| Full-stack TypeScript | **Mastra** | TypeScript is a first-class citizen |
| Just want to add an Agent layer to an internal API | **Write an MCP Server first** (Chapter 9) | Once tools are standardized, the framework can be swapped anytime |

### Three Selection Principles

1. **Ask "whether" before "which".** If your Agent has only 3 tools and fewer than 5 rounds of interaction, the 100 lines from Chapter 4 are the best framework there is.
2. **Bet on protocols, not frameworks.** MCP tools and A2A interfaces are cross-framework assets; framework-specific code is not.
3. **Look at activity, not stars.** Stars accumulate over history; `pushed_at` and `archived` describe the present. AutoGen has 62k stars — and it is archived.

---

## 11.5 Hands-On: Check for Yourself Whether a Framework Is Still Alive

Rather than trusting any tutorial (including this chapter), look it up yourself. This code runs as is:

```python
# check_repos.py — check the real status of candidate frameworks
# Needs the GITHUB_TOKEN environment variable (optional; it works without it, just rate-limited)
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
    "microsoft/autogen",          # control group: archived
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


print(f"{'repo':<42}{'stars':>8}  {'archived':<8}{'last push':<12}")
print("-" * 74)
for repo in REPOS:
    try:
        d = fetch(repo)
        flag = "⚠️yes" if d["archived"] else "no"
        print(
            f"{d['full_name']:<42}{d['stargazers_count']:>8}  {flag:<8}{d['pushed_at'][:10]:<12}"
        )
    except Exception as exc:
        print(f"{repo:<42}  query failed: {exc}")
```

Expected output (the numbers change over time; the archive flag is the key):

```
repo                                          stars  archived last push
--------------------------------------------------------------------------
langchain-ai/langgraph                       46376  no       2026-12-15
...
microsoft/autogen                            62000  ⚠️yes    2026-11-12
```

**Add this code to your technology-selection process.** It beats reading ten reviews.

---

## 11.6 Migrating from a Hand-Written Agent to a Framework: a Mapping

Suppose you want to reimplement Chapter 7's Plan-and-Solve Agent with a framework. The correspondence is:

| What you wrote by hand | What it is in a framework |
|-------------|---------------|
| The `messages` list | State / Session / Memory |
| The `for _ in range(max_turns)` loop | Agent loop / a cycle in the graph |
| The `tools_map` mapping table | Tool registration / MCP integration |
| `if not msg.tool_calls: break` | Termination condition / END node |
| Chapter 7's plan-then-execute two stages | Two graph nodes + a conditional edge |
| Chapter 10's compaction and note-taking | Context management strategy / checkpointer |
| Retry on error | Built-in retries and error edges |

**Once you understand this table, no framework's terminology can intimidate you** — they are all implementing things you have already written.

---

## 11.7 Pitfall Records

**Pitfall 1: picking AutoGen by following a 2025 tutorial**

The repository is archived. Use Microsoft Agent Framework for new projects; evaluate migrating old ones.

**Pitfall 2: comparing "scores" from different articles directly**

9.4 and 8.5 come from different methodologies and are not comparable. Look only at verifiable fields, and run a minimal example yourself.

**Pitfall 3: using a framework for the sake of using a framework**

Wrapping a 3-tool scenario in graph orchestration makes debugging costlier than the benefit. Ask "whether" first.

**Pitfall 4: writing business logic into framework-specific APIs, so everything breaks when you switch**

Write the core logic as plain Python functions and let the framework do only orchestration. Tools go through MCP. Then switching frameworks only changes the glue layer.

**Pitfall 5: looking only at stars, not maintenance status**

`archived` and `pushed_at` are the present facts. Use the script in 11.5.

**Pitfall 6: ignoring license differences**

MIT / Apache-2.0 / custom licenses (the GitHub API returns `NOASSERTION`) differ a lot for commercial compliance. They are marked in the table, but confirm against the repository's LICENSE text before shipping.

---

## 11.8 Hands-On Exercises

### Exercise 1: Run a Health Check (Difficulty: Easy)

Run the script from 11.5 and compare the results with the frameworks you are considering. Find at least one project with "high stars but no longer active".

### Exercise 2: Write the Same Agent Twice (Difficulty: Medium)

Implement a two-tool "check weather + set reminder" Agent both by hand (Chapter 4 style) and with a framework of your choice. Record: lines of code, time spent debugging, and the proportion you actually understand.

Write a conclusion: is a framework worth it for this scenario?

### Exercise 3: Design a "Portable" Architecture (Difficulty: Hard)

Design an Agent project structure such that swapping the orchestration framework requires **no change at all** to the tool layer or the business logic layer. Draw the directory structure and explain each layer's responsibility boundary.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Focus on pushed_at and archived, not stars; AutoGen is a ready-made "high stars but archived" example.
- **Ex2**: Record the three metrics honestly; if the framework version saves little effort and its source is unreadable to you, this scenario does not justify a framework.
- **Ex3**: Three layers: tools (pure functions + schema), domain (business rules), orchestration (framework glue); the orchestration layer only calls the interfaces of the two below.

</details>


---

## 11.9 Summary

| Topic | Core content |
|--------|---------|
| **Value of a framework** | Saves repetitive work, gives you capabilities you didn't think of, plugs into the ecosystem |
| **Four changes in 2026** | AutoGen archived, MCP as common foundation, the harness layer, visual builders receding |
| **How to choose** | Ask whether → match by scenario → check activity rather than stars |
| **Anti-lock-in strategy** | Bet on protocols (MCP / A2A), not framework APIs |
| **Self-verification** | Check with the GitHub API yourself; don't trust any second-hand ranking |

In one sentence:

> **Frameworks will change, protocols will endure, and the understanding you gained by writing it once by hand is something nobody can take away.**

---

## Next Chapter Preview

However strong a single Agent is, it has boundaries: it should not know another department's internal logic, and it should not share its memory and tools across companies.

So how do two **mutually opaque** Agents collaborate?

In **Chapter 12: Multi-Agent Collaboration and the A2A Protocol**, we will:
- Understand the four collaboration patterns for multi-agent systems and each one's failure modes
- Learn A2A's Agent Card, Task lifecycle, and transports
- Clarify the division of labor between MCP and A2A, and build a discoverable Agent by hand

---

> Previous: [Chapter 10: Context Engineering](../10-context-engineering/README.en-US.md)
>
> Next: [Chapter 12: Multi-Agent Collaboration and the A2A Protocol](../12-multi-agent-a2a/README.en-US.md)

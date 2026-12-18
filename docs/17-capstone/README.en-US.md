# Chapter 17: Capstone — Build a Research Assistant That Cites Evidence and Admits When It Does Not Know

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **[简体中文](README.md)** | **English** (this page)

> **📌 Source statement for this chapter (original project + first-hand verification)**
> This is an original capstone combining retrieval, tools, evaluation, citation auditing, and retry loops from the first 16 chapters. The project uses no paid framework; all three scripts use only the standard library. Protocol and Agent Skills facts were checked against the [MCP 2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28) and the [Agent Skills specification](https://agentskills.io/specification) (check date **2026-12-18**).
> Verification boundary: Examples 1 and 3 were actually run locally. Example 2 calls an OpenAI-compatible `/chat/completions` endpoint; the author verified only the "invalid citation → retry with feedback → valid citation" loop against a local mock endpoint and **did not run it against a real model**. The offline baseline demonstrates the mechanics only; it is not evidence of results on your data.
>
> | Source | Used for |
> |------|------|
> | [MCP 2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28) | Protocol basis for wrapping retrieval as an MCP server in section 17.7 |
> | [Agent Skills specification](https://agentskills.io/specification) | Format basis for carrying the research workflow as a Skill in section 17.7 |
> | [alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill) (measured 2026-12-18: **40,710 stars / 5,118 forks**, MIT, not archived, `pushed_at=2026-12-10T21:48:40Z`) | A real-world case for turning a workflow into a Skill in section 17.7; full breakdown in Chapter 19 |
> | Chapters 13, 16, 18, 19 of this repository | pass@k / citation evaluation, RAG pipeline, MCP in practice, Agent Skills in practice |
>
> Full sources and change notes are in [SOURCES.en-US.md](../../SOURCES.en-US.md).

---

## 17.1 Project Goal: A Verifiable Research Assistant, Not a Shell Around a Chat API

Imagine you are the first person on your team building an Agent, and your manager says: "Build an assistant that researches industry material and writes briefs with sources." The easiest way to fail is to build a shell that sends the question to a model and prints something that looks like a paper. Write the acceptance criteria first:

| Criterion | Pass condition | Failure looks like |
|-----------|----------------|--------------------|
| Grounded | Every key claim traces to an evidence chunk `[chunk_id]` | Fabricated sources, no citations, IDs that do not exist |
| Knows limits | Says "no evidence found" when the corpus has no answer | Fills gaps with common knowledge and pretends it came from the corpus |
| Inspectable | Output lists which evidence chunks, scores, and titles were used | Only a black-box paragraph |
| Evaluable | At least a golden question set with retrieval Hit@k / MRR and a citation audit | "The answer feels good" |
| Cost-controlled | Only top-k evidence goes to the model; retries are capped | Infinite loops or stuffing the whole corpus into the prompt |
| Safe | Keys live only in environment variables; outputs do not leak keys; instructions inside documents are not executed | Treating "ignore previous instructions" in a document as a command |

**Scope control**: this version researches local documents only — no public web crawler, no browser, no automatic email. First make the "retrieve → evidence → generate → audit" loop reproducible, then extend.

---

## 17.2 Architecture: Four Parts, Two Loops

![Capstone architecture](../assets/fig-20-capstone-architecture.png)

<details>
<summary>Original ASCII diagram</summary>

```text
                ┌──────────────────────────────────────────┐
Question ──────▶ │ 1. Retriever search(question, top_k=3)    │
                │    local EVIDENCE corpus → BM25 → top-k   │
                └────────────────────┬─────────────────────┘
                                     │ no hits → admit we do not know
                                     ▼
                ┌──────────────────────────────────────────┐
                │ 2. Generator: number evidence, call LLM   │
                │    system: evidence only, cite [id]       │
                └────────────────────┬─────────────────────┘
                                     ▼
                ┌──────────────────────────────────────────┐
                │ 3. audit_citations()                      │
                │    every cited id must be in this evidence│
                └───────────────┬───────────────┬──────────┘
                        pass    │               │ fail
                                ▼               ▼
                         final report     retry once with specific feedback
                                                │ still fails
                                                ▼
                                      mark "audit failed", never claim success
```

</details>

**Two loops**:

1. **Inner loop (retrieve-audit-retry)**: only for citation failures, with a strict attempt cap — no unbounded self-reflection.
2. **Outer loop (evaluate → improve chunking/retrieval)**: measure Hit@3 / MRR on a golden set; when retrieval misses, change chunking or retrieval instead of telling the model to "try harder".

**Why no big framework?** A capstone should expose every boundary. A few dozen lines of BM25, one citation audit function, and `for attempt in range(2)` are enough to make the RAG loop understandable; when you later adopt LangGraph (Chapter 14), Dify (Chapter 15), or MCP tools (Chapter 18), you will know what each part is doing for you.

---

## 17.3 Project Files and Environment

The code for this chapter lives in [`code/ch17_capstone/`](../../code/ch17_capstone/). Keep a similar layout in your own project:

![Capstone project tree](../assets/fig-21-capstone-tree.png)

<details>
<summary>Original ASCII diagram</summary>

```text
research-assistant/
├── 01_research_core.py     # corpus, BM25 search, citation audit, offline extractive baseline
├── 02_research_agent.py    # LLM report generation + citation-audit retry
├── 03_eval_capstone.py     # Hit@3 / MRR regression on 5 golden questions
└── README.md               # how to run + known limitations
```

</details>

**Environment variables** follow the project-wide convention:

| Variable | Meaning | Default |
|----------|---------|---------|
| `API_KEY` | Model provider key | `your-api-key` |
| `BASE_URL` | OpenAI-compatible base URL | `https://api.openai.com/v1` |
| `MODEL` | Model name | `gpt-6.2-sol` |

```bash
# Examples 1 and 3 need no key
python 01_research_core.py
python 03_eval_capstone.py

# Example 2 needs a real model; set variables first (never hardcode keys)
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"
export MODEL="gpt-6.2-sol"
python 02_research_agent.py "MCP 2026-07-28 为什么取消握手？"
```

---

## 17.4 Example 1: An Offline Baseline Without an LLM

Before writing the LLM part, write a baseline that does not call a model. It gives you three things: it is free, deterministic, and runnable in CI; it separates "retrieval failed" from "the model wrote badly"; and it forces you to define the data structures.

`01_research_core.py` holds five evidence chunks about MCP, Agent Skills, Nuwa Skill, and RAG evaluation. `search()` returns `(chunk, score)`, `build_offline_report()` quotes hits verbatim with `[chunk_id]`, and `audit_citations()` checks that cited IDs exist in the corpus.

```python
# 01_research_core.py — offline baseline: retrieve evidence, render extractive report, audit citations
# Run: python 01_research_core.py (standard library only)
from __future__ import annotations

import math
import re
from collections import Counter

EVIDENCE = [
    {"chunk_id": "mcp-2026#01", "title": "MCP 2026-07-28 无状态内核",
     "text": "2026-07-28 的 MCP 规范取消 initialize/initialized 握手和 Mcp-Session-Id 会话头；每个请求在 _meta 中自带协议版本与客户端能力，可选调用 server/discover 预知服务器能力。"},
    {"chunk_id": "mcp-2026#02", "title": "MCP 头部路由",
     "text": "2026-07-28 的 Streamable HTTP 请求必须携带 Mcp-Method 和 Mcp-Name 请求头，网关可只按头部路由与限流。"},
    {"chunk_id": "skills#01", "title": "Agent Skills 渐进披露",
     "text": "Agent Skills 在启动时只加载每个技能的 name 和 description，任务匹配后加载完整 SKILL.md，需要时再读 references、scripts 或 assets。"},
    {"chunk_id": "nuwa#01", "title": "女娲 skill 的产物结构",
     "text": "女娲.skill（alchaincyf/nuwa-skill）把人物材料提炼成三份产物：核心 SKILL.md、按需读取的 references/casebook.md 案例库和 references/voice.md 原话库，并用 quality_check.py 与三项测试验收。"},
    {"chunk_id": "rag#01", "title": "RAG 评估分层",
     "text": "RAG 评估要拆成检索与生成两段：检索看上下文召回率与上下文精确率，生成看忠实度与答案相关性。"},
]


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for match in re.finditer(r"[a-z0-9_]+|[\u4e00-\u9fff]+", text.lower()):
        piece = match.group(0)
        if piece[0].isascii():
            tokens.append(piece)
        else:
            tokens.append(piece)
            tokens.extend(piece[i : i + 2] for i in range(len(piece) - 1))
    return tokens


def search(query: str, top_k: int = 3) -> list[tuple[dict, float]]:
    tfs = [Counter(tokenize(item["text"])) for item in EVIDENCE]
    lengths = [sum(tf.values()) for tf in tfs]
    avg_len = sum(lengths) / len(lengths)
    df = Counter(term for tf in tfs for term in tf)
    n = len(EVIDENCE)
    terms = tokenize(query)
    scored: list[tuple[float, dict]] = []
    for i, item in enumerate(EVIDENCE):
        score = 0.0
        for term in terms:
            freq = tfs[i].get(term, 0)
            if not freq:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            denom = freq + 1.5 * (1 - 0.75 + 0.75 * lengths[i] / avg_len)
            score += idf * freq * 2.5 / denom
        if score > 0:
            scored.append((score, item))
    scored.sort(key=lambda row: (-row[0], row[1]["chunk_id"]))
    return [(item, round(score, 2)) for score, item in scored[:top_k]]


def audit_citations(text: str, valid_ids: set[str]) -> tuple[list[str], list[str]]:
    cited = re.findall(r"\[([A-Za-z0-9_#-]+)\]", text)
    missing = sorted({item for item in cited if item not in valid_ids})
    return cited, missing


def build_offline_report(question: str, hits: list[tuple[dict, float]]) -> str:
    if not hits:
        return f"# 研究简报：{question}\n\n本地资料中没有找到直接相关的证据，不能给出有依据的结论。"
    lines = [
        f"# 研究简报：{question}",
        "",
        "> 离线抽取式基线：下面每句话都直接摘自本地证据，不是模型生成的综合结论。",
        "",
        "## 证据摘要",
    ]
    for item, score in hits:
        lines.append(f"- {item['text']} [{item['chunk_id']}]（{item['title']}，BM25={score:.2f}）")
    lines += ["", "## 说明", "这份基线只验证“检索是否命中”和“引用是否存在”，不评价综合推理质量。"]
    return "\n".join(lines)


if __name__ == "__main__":
    for question in ["MCP 2026-07-28 协议改了什么？", "女娲 skill 的产物怎么组织？"]:
        hits = search(question)
        report = build_offline_report(question, hits)
        cited, missing = audit_citations(report, {item["chunk_id"] for item in EVIDENCE})
        print(report)
        print(f"\n[审计] 引用 {len(set(cited))} 个，缺失引用 {len(missing)} 个\n" + "-" * 60)
```

Actual output (Python 3.12.11 locally, excerpt; output strings are Chinese):

```text
# 研究简报：MCP 2026-07-28 协议改了什么？

> 离线抽取式基线：下面每句话都直接摘自本地证据，不是模型生成的综合结论。

## 证据摘要
- 2026-07-28 的 MCP 规范取消 initialize/initialized 握手和 Mcp-Session-Id 会话头；每个请求在 _meta 中自带协议版本与客户端能力，可选调用 server/discover 预知服务器能力。 [mcp-2026#01]（MCP 2026-07-28 无状态内核，BM25=4.82）
- 2026-07-28 的 Streamable HTTP 请求必须携带 Mcp-Method 和 Mcp-Name 请求头，网关可只按头部路由与限流。 [mcp-2026#02]（MCP 头部路由，BM25=4.32）

## 说明
这份基线只验证“检索是否命中”和“引用是否存在”，不评价综合推理质量。

[审计] 引用 2 个，缺失引用 0 个
------------------------------------------------------------
# 研究简报：女娲 skill 的产物怎么组织？

> 离线抽取式基线：下面每句话都直接摘自本地证据，不是模型生成的综合结论。

## 证据摘要
- 女娲.skill（alchaincyf/nuwa-skill）把人物材料提炼成三份产物：核心 SKILL.md、按需读取的 references/casebook.md 案例库和 references/voice.md 原话库，并用 quality_check.py 与三项测试验收。 [nuwa#01]（女娲 skill 的产物结构，BM25=6.39）
- Agent Skills 在启动时只加载每个技能的 name 和 description，任务匹配后加载完整 SKILL.md，需要时再读 references、scripts 或 assets。 [skills#01]（Agent Skills 渐进披露，BM25=0.93）

## 说明
这份基线只验证“检索是否命中”和“引用是否存在”，不评价综合推理质量。

[审计] 引用 2 个，缺失引用 0 个
------------------------------------------------------------
```

**How to read it**: this is not an AI-written report; it pastes retrieved sentences and attaches citations. Its value is letting you confirm that `search()` ranks `mcp-2026#01` and `nuwa#01` first and that the auditor counts citations correctly. Treat it as a regression baseline: no LLM version should become easier to fabricate with than this.

---

## 17.5 Example 2: Add an LLM and Citation-Audit Retries

Now swap in an OpenAI-compatible `/chat/completions` call. The key design is not fancy prompting; it is making **citation auditing a programmatic gate**:

1. Retrieve first; if nothing matches, say there is no evidence and do not call the model;
2. Number evidence as `[chunk_id]` and tell the model to use evidence only and cite key sentences;
3. Parse `[id]` from the answer; if any ID is not in the evidence set, or no citation exists, send the specific error back for a rewrite;
4. **Retry at most once** (two attempts total); if it still fails, mark the output as "audit failed" and exit non-zero — never pretend success.

```python
# 02_research_agent.py — retrieve, generate with citations, audit, retry once with feedback
# Env: API_KEY / BASE_URL / MODEL. Standard library only.
# Verified with a local mock endpoint only (invalid citation then corrected citation).
from __future__ import annotations

import importlib.util
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.getenv("MODEL", "gpt-6.2-sol")


def load_core():
    path = Path(__file__).with_name("01_research_core.py")
    spec = importlib.util.spec_from_file_location("research_core", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def call_model(messages: list[dict]) -> str:
    payload = json.dumps({"model": MODEL, "messages": messages}).encode("utf-8")
    request = urllib.request.Request(
        f"{BASE_URL}/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def main() -> int:
    core = load_core()
    question = " ".join(sys.argv[1:]) or "MCP 2026-07-28 为什么取消握手与会话？"
    hits = core.search(question, top_k=3)
    if not hits:
        print("本地资料没有相关证据，停止生成。")
        return 1
    valid_ids = {item["chunk_id"] for item, _ in hits}
    context = "\n\n".join(f"[{item['chunk_id']}] {item['title']}\n{item['text']}" for item, _ in hits)
    messages = [
        {"role": "system", "content": "你是研究助手。只能依据给定证据写 Markdown 简报，每个关键句后用 [chunk_id] 标注来源；没有依据就明确说不知道。"},
        {"role": "user", "content": f"问题：{question}\n\n证据：\n{context}"},
    ]
    feedback = ""
    answer = ""
    for attempt in range(1, 3):
        try:
            answer = call_model(messages)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            print(f"模型接口返回 HTTP {exc.code}：{detail}")
            return 1
        except urllib.error.URLError as exc:
            print(f"无法连接模型接口：{exc.reason}")
            return 1
        cited, missing = core.audit_citations(answer, valid_ids)
        if cited and not missing:
            print(f"引用审计通过（第 {attempt} 次尝试，引用 {', '.join(sorted(set(cited)))}）\n")
            print(answer)
            return 0
        if not cited:
            feedback = "回答里没有任何 [chunk_id] 引用，请为每个关键句补上证据里存在的 chunk_id。"
        else:
            feedback = f"回答引用了不存在的 ID：{', '.join(missing)}；只能使用这些 ID：{', '.join(sorted(valid_ids))}。"
        print(f"[第 {attempt} 次] 引用审计未通过：{feedback}")
        messages.append({"role": "assistant", "content": answer})
        messages.append({"role": "user", "content": f"引用检查未通过：{feedback} 请重写，不要添加证据之外的内容。"})
    print("\n两次尝试都未通过引用审计，最后一次输出如下（未标记为可信）：\n" + answer)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
```

**Verification boundary (honest note)**: the author ran the full loop against a local mock `/chat/completions` server: the first response cited a non-existent `[manual-99]`, the script printed that attempt 1 failed, fed the valid IDs back, and the second response cited `[mcp-2026#01]` and passed. **It was not run against a real model.** Whether a real model reliably rewrites after feedback needs your own API test. Mock output:

```text
[第 1 次] 引用审计未通过：回答引用了不存在的 ID：manual-99；只能使用这些 ID：mcp-2026#01, mcp-2026#02。
引用审计通过（第 2 次尝试，引用 mcp-2026#01）

2026-07-28 的 MCP 规范取消了 initialize/initialized 握手与 Mcp-Session-Id 会话头，让每个请求自描述 [mcp-2026#01]。
```

> Engineering note: a real model may still ignore feedback on retry. Recording failures into your evaluation set is more effective and cheaper than looping forever.

---

## 17.6 Example 3: A Regression Evaluation for the Capstone

A capstone without evaluation is just a demo. You do not need an LLM judge at first: start with **retrieval** using five golden questions, each labelled with expected `chunk_id`s, and compute Hit@3 and MRR (mean reciprocal rank of the first relevant result).

```python
# 03_eval_capstone.py — Hit@3 and MRR on five golden questions (offline, standard library only)
# Run: python 03_eval_capstone.py
from __future__ import annotations

import importlib.util
from pathlib import Path

GOLDEN = [
    ("MCP 2026-07-28 为什么取消握手", {"mcp-2026#01"}),
    ("MCP 网关怎么按请求头路由", {"mcp-2026#02"}),
    ("Agent Skills 怎么做到渐进披露", {"skills#01"}),
    ("女娲 skill 有哪些产物", {"nuwa#01"}),
    ("RAG 评估为什么要分检索和生成", {"rag#01"}),
]


def load_core():
    path = Path(__file__).with_name("01_research_core.py")
    spec = importlib.util.spec_from_file_location("research_core", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def main() -> int:
    core = load_core()
    hit_count = 0
    mrr_total = 0.0
    print(f"{'问题':<32} {'命中':<4} {'首个相关排名':<12} 返回的 top-3")
    print("-" * 88)
    for question, expected in GOLDEN:
        results = core.search(question, top_k=3)
        ids = [item["chunk_id"] for item, _ in results]
        rank = next((i + 1 for i, chunk_id in enumerate(ids) if chunk_id in expected), None)
        hit = rank is not None
        hit_count += int(hit)
        mrr_total += 1 / rank if rank else 0.0
        print(f"{question:<32} {'✓' if hit else '✗':<4} {str(rank or '-'):<12} {ids}")

    total = len(GOLDEN)
    print("-" * 88)
    print(f"Hit@3 = {hit_count}/{total} = {hit_count / total:.2%}")
    print(f"MRR   = {mrr_total / total:.3f}")
    print("注意：这里只评检索层；回答忠实度、引用正确率仍需单独评测。")
    return 0 if hit_count == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

Actual output (locally):

```text
问题                               命中   首个相关排名       返回的 top-3
----------------------------------------------------------------------------------------
MCP 2026-07-28 为什么取消握手           ✓    1            ['mcp-2026#01', 'mcp-2026#02']
MCP 网关怎么按请求头路由                   ✓    1            ['mcp-2026#02', 'mcp-2026#01']
Agent Skills 怎么做到渐进披露            ✓    1            ['skills#01']
女娲 skill 有哪些产物                   ✓    1            ['nuwa#01', 'skills#01']
RAG 评估为什么要分检索和生成                 ✓    1            ['rag#01']
----------------------------------------------------------------------------------------
Hit@3 = 5/5 = 100.00%
MRR   = 1.000
注意：这里只评检索层；回答忠实度、引用正确率仍需单独评测。
```

**Know the limits of these numbers**: five samples are tiny; 100% only means "these five did not expose a problem", not generalization. And this evaluates retrieval only, **not generation faithfulness**. Before shipping:

- expand to 30–50 real user questions, including unanswerable ones;
- manually sample generated reports for claim-level support and citation accuracy;
- keep failure cases and rerun the same regression after changing chunking or models;
- log `MODEL`, index version, and latency so a model upgrade and a retrieval change are never mixed in one comparison.

---

## 17.7 Connecting to MCP and Agent Skills

Your capstone need not stay an isolated script. Two mainstream ways to reuse it:

### Option 1: Wrap the retriever as an MCP tool (Chapter 18)

Expose `search()` as the MCP tool `search_evidence(query, top_k)` so any MCP-capable host can call it. Return structured `chunk_id` / `title` / `score` / `text` instead of one concatenated string, so the host can audit citations. Chapter 18's `01_notes_server.py` is a minimal implementation of the same pattern (tools + resource template + prompt).

### Option 2: Carry the research workflow as an Agent Skill (Chapter 19)

Write "retrieve first → if no evidence, say so → use only provided evidence → cite `[chunk_id]` → rewrite when the citation audit fails" into `SKILL.md`, and let the host load it when a "research brief" task matches. Chapter 19 dissects the real open-source [Nuwa Skill (alchaincyf/nuwa-skill)](https://github.com/alchaincyf/nuwa-skill) to show how to write a Skill that Agents actually follow: a consistent checker script, on-demand references, and explicit "do not know" boundaries.

An illustrative configuration that puts both together (**illustration only; not tested against a real host**):

```json
{
  "mcpServers": {
    "research-evidence": {
      "command": "python",
      "args": ["01_notes_server.py"]
    }
  },
  "skills": ["research-brief"]
}
```

**Boundary note**: MCP configuration formats and Skill directories differ by host. The snippet above only illustrates the relationship; it is not a universal config format. Follow your client's official documentation. Chapters 18 and 19 give verifiable fields and directory rules.

---

## 17.8 Acceptance, Observability, and Pre-Launch Checklist

| Stage | Check | Suggested practice |
|-------|-------|--------------------|
| Local acceptance | `01` and `03` run without keys; `02` runs once with mock or real API | Put commands in the project README so others can reproduce |
| Retrieval quality | Golden-set Hit@3, MRR baseline | Rerun on every chunking/index change and record versions |
| Generation quality | Sample and manually check faithfulness and citation accuracy | Judge "is there evidence", not just "does it sound right" |
| Failure handling | No answer without evidence; stop after one citation-audit retry | Log failures into the evaluation set |
| Cost & latency | Log `MODEL`, token usage, retrieval time | Set timeouts and retry caps; no unbounded loops |
| Security | No keys in code or logs; treat evidence as data, not instructions | Require human confirmation for write tools (Chapter 18 security checklist) |
| Observability | Use OpenTelemetry when production tracing is needed (Chapter 13) | Record retrieval hits, retry count, final audit status |

**Minimum pre-launch checklist**:

- [ ] Uses the unified `API_KEY` variable; no plaintext token or local absolute path in code or docs;
- [ ] Unanswerable questions never produce invented citations;
- [ ] Rebuilding the index after doc updates retires old chunks;
- [ ] Users can tell which document and passage each `[chunk_id]` points to;
- [ ] The team knows the limits of the evaluation set and does not treat 5/5 as a performance guarantee.

---

## 17.9 Hands-On Extensions (Pick One)

1. **Use a real corpus**: replace `EVIDENCE` with a directory of Markdown files, chunk as in Chapter 16, keep file names and offsets; label 20 golden questions and report Hit@3.
2. **Use a real MCP server**: build one exposing `search_evidence` as in Chapter 18, change `02_research_agent.py` to call it via an MCP Client, and compare direct import vs MCP (processes, timeouts, schema, errors).
3. **Turn it into a Skill and validate officially**: write the workflow as a `SKILL.md` per Chapter 19, make the directory name match `name`, pass `skills-ref validate`, and test whether the Agent stops when evidence is missing on three real tasks.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ext1**: Keep filename + start/end offsets when chunking so citations trace back to the source; re-annotate the golden questions instead of reusing old labels.
- **Ext2**: The differences are mostly at the process boundary: schema comes from tools/list, errors are ToolError, timeouts are yours to set; compare with the four examples in Chapter 18.
- **Ext3**: Directory name = name; pass skills-ref validate before testing behavior; the "unanswerable question" is the key acceptance item.

</details>


---

## 17.10 Pitfalls

**Trap 1: The model fabricates citation IDs**

In our local mock test, the first answer cited `manual-99`, which does not exist in the corpus; the citation audit caught it, the failure reason was fed back for a retry, and only the second attempt produced a valid citation. Never assume the model "won't make things up".

**Trap 2: Evaluating only the answer, not the retrieval**

An answer that looks right may be the model guessing from parametric knowledge. Evaluate Hit@3 / MRR and answer quality in separate layers (17.6, Chapter 16).

**Trap 3: Retries without a cap**

Audit fails → retry → fails again… costs spiral. This project caps at 2 attempts and then honestly reports "cannot give an evidence-backed answer".

**Trap 4: Treating the offline baseline as the final result**

The extractive baseline is a regression floor — it guarantees "you notice when something breaks", not a capability ceiling; rerun the golden question set after wiring in a real model.

## 17.11 Summary and Course Wrap-Up

| Skill learned | Where |
|---------------|-------|
| Turn a vague request into acceptance criteria | 17.1 |
| Build an explainable retrieval baseline | Chapter 16, 17.4 |
| Make the model answer from evidence and audit citations programmatically | 17.5 |
| Evaluate retrieval with a golden set and know metric limits | 17.6 |
| Package tools as MCP servers and workflows as Agent Skills | Chapters 18, 19 |
| Be honest about what was not verified | 17.5, 17.6 |

**What this project really teaches is a way of working**: define what "correct" means, build the smallest reproducible baseline, let the model do what it is good at, then check programmatically that it stayed in bounds. This transfers to support assistants, code-review assistants, and data-analysis assistants — tools change, verification thinking does not.

---

## What to Learn Next

- Review [Chapter 16, RAG Knowledge-Base Agents](../16-rag-agent/README.en-US.md): chunking, BM25, and evaluation in depth;
- Next: [Chapter 18, MCP in Practice](../18-mcp-practice/README.en-US.md) — build a standard MCP server and connect it to an Agent with the real SDK;
- After that: [Chapter 19, Agent Skills in Practice](../19-skills-practice/README.en-US.md) — use Nuwa Skill to learn how to write a maintainable, verifiable Agent Skill.

---

> Previous chapter: [Chapter 16: RAG Knowledge-Base Agents](../16-rag-agent/README.en-US.md)
>
> Next chapter: [Chapter 18: MCP in Practice](../18-mcp-practice/README.en-US.md)
>
> Back to: [Project home](../../README.en-US.md)

# Chapter 16: RAG Knowledge-Base Agents — Get the Evidence Right Before Asking the Model to Answer

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **[简体中文](README.md)** | **English** (this page)

> **📌 Source statement for this chapter (original + first-hand verification)**
> The explanations, code, pitfalls, and exercises are original. Claims about papers are checked against their abstracts, and vendor experiment numbers are explicitly marked as vendor-blog results (check date: **2026-12-18**).
> The three Python examples use only the standard library. Examples 1 and 2 were actually run locally. Example 3 calls an OpenAI-compatible `/chat/completions` endpoint; the author verified request construction and citation auditing only against a local mock server and **did not run it against a real model** (see section 16.6).
>
> | Source | Used for |
> |------|------|
> | [Lewis et al., 2020, *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (arXiv:2005.11401)](https://arxiv.org/abs/2005.11401) | The original RAG paper and definition (parametric memory + non-parametric vector index) |
> | [Liu et al., 2023, *Lost in the Middle: How Language Models Use Long Contexts* (arXiv:2307.03172)](https://arxiv.org/abs/2307.03172) | U-shaped performance when relevant information sits in the middle of long contexts |
> | [Anthropic, *Introducing Contextual Retrieval* (official research blog)](https://www.anthropic.com/research/contextual-retrieval) | Vendor experiment numbers and implementation advice for Contextual Embeddings / Contextual BM25 / rerank |
> | [Es et al., 2023, *RAGAS: Automated Evaluation of Retrieval Augmented Generation* (arXiv:2309.15217)](https://arxiv.org/abs/2309.15217) | A framework that separates retrieval evaluation from generation evaluation |
>
> Full sources and change notes are in [SOURCES.en-US.md](../../SOURCES.en-US.md).

---

## 16.1 Why RAG Is Not "Plug In a Vector Database and Done"

In Chapter 15, Dify's knowledge base packaged "upload → chunk → retrieve → answer" into a few form fields. In production, most failures happen in the steps those forms hide:

1. **Nothing relevant was retrieved**: the answer is in the document, but chunking split it in half, the tokenizer broke a keyword apart, or the user phrased the question differently.
2. **Retrieved but used badly**: three evidence chunks go into the prompt, the model cites the outdated one, or ignores the chunk sitting in the middle.
3. **No verifiable source**: the answer reads smoothly, but you cannot point to the paragraph it came from.
4. **The knowledge base itself is dirty**: duplicates, stale versions, and files with different permissions are mixed in one index.

**RAG (Retrieval-Augmented Generation)** was proposed by Lewis et al. in 2020: pair a sequence-to-sequence model's **parametric memory (weights)** with a **non-parametric memory (a retrievable dense vector index of Wikipedia)**, then retrieve before generating ([original paper](https://arxiv.org/abs/2005.11401)). The engineering shape is more complex today, but the point still holds: **RAG is less about the model and more about putting the right evidence in front of the model at the right time, in the right form.**

### RAG vs long context vs fine-tuning

| Option | Good for | Main cost |
|--------|----------|-----------|
| Stuff everything into a long prompt | Small, stable corpora (e.g., fewer than a few hundred pages), low query volume | High per-call token cost; models may miss the middle as context grows (see *Lost in the Middle* below); hard to cite per sentence |
| Retrieve then generate (RAG) | Large or frequently updated corpora, citations required, permission filtering | Extra indexing/retrieval pipeline; chunking, refresh, and evaluation must be maintained |
| Fine-tuning | Changing style, enforcing output format, or teaching domain terminology habits | Cannot reliably memorize private facts that change daily; factual updates still need retrieval or retraining |

> Anthropic's research blog suggests that if the knowledge base is smaller than about 200,000 tokens (roughly 500 pages), putting the whole knowledge base in the prompt is often simpler than RAG ([source](https://www.anthropic.com/research/contextual-retrieval)). This is a **vendor recommendation**, not an industry standard; decide using token cost, update cadence, and permission boundaries.

---

## 16.2 Minimal Architecture: Offline Index + Online Answering

A minimal usable RAG system has two pipelines:

![Minimal RAG architecture](../assets/fig-19-rag-architecture.png)

<details>
<summary>Original ASCII diagram</summary>

```text
Offline (build index):
documents → parse → chunk (keep doc_id / offsets / title) → index (BM25 / vectors / hybrid) → store

Online (answer):
question → optional query rewrite → retrieve top-k → optional rerank → build context → generate → audit citations → log
```

</details>

Four things belong in the data model from day one:

- **`chunk_id`**: a stable unique ID per chunk (for example `doc_id#03`); citations and evaluation labels depend on it;
- **source offsets**: `start` / `end` character offsets or page numbers so you can check the original;
- **metadata**: title, source path, version/date, access-permission tags — filter permissions at retrieval time and retire stale documents;
- **index version**: changing the chunker or embedding model requires a full rebuild; never mix old and new vectors.

### Why *Lost in the Middle* matters

Liu et al. tested how models use information placed at different positions in a long context: performance is highest when relevant information is at the beginning or end, and degrades when it sits in the middle, especially as the context gets longer ([abstract](https://arxiv.org/abs/2307.03172)). The practical lesson for RAG: **bigger top-k is not automatically better**. Stuffing 20 chunks into the prompt raises cost and can bury the useful chunk in the middle. Tune k against an evaluation set, and add reranking if needed so the best evidence comes first.

---

## 16.3 Chunking: The Most Underestimated Step in RAG

Chunking determines whether retrieval can hit the answer at all. Three common approaches:

1. **Fixed size + overlap**: split by characters or tokens with 10%–20% overlap. Simple, but can cut mid-sentence; overlap softens boundary loss.
2. **Structure-aware**: split on Markdown headings, paragraphs, code blocks, or PDF sections; prepend the heading path (for example `Chapter 16 > 16.3 Chunking`) so small chunks keep context.
3. **Contextual enrichment (Contextual Retrieval)**: at chunk time, ask a model to write a short context sentence explaining what the chunk is about and where it comes from, then embed and index the enriched text. Anthropic's research blog reports that in its experiments, Contextual Embeddings reduced the top-20-chunk retrieval failure rate from 5.7% to 3.7% (35% reduction); adding Contextual BM25 reduced it to 2.9% (49% reduction); adding reranking reduced it to 1.9% (67% reduction). **These are vendor results on specific datasets, not a promise for your workload**, but "give isolated chunks their context back" is a practical idea.

A reasonable starting point (rule of thumb, not a standard): 200–500 tokens per chunk with 10%–15% overlap; test on real questions before tuning.

---

## 16.4 Example 1: A Sentence-Aligned Chunker

This script uses only the standard library: it splits sentences on Chinese/English sentence marks and newlines, packs whole sentences into chunks up to `max_chars`, and lets the next chunk overlap by whole sentences up to `overlap` characters. Every chunk carries `chunk_id`, `doc_id`, source offsets, and character count.

```python
# 01_chunker.py — sentence-aligned chunking with source offsets (standard library only)
# Run: python 01_chunker.py
from __future__ import annotations

DOCS = [
    {
        "doc_id": "mcp-2026-07-28",
        "title": "MCP 2026-07-28 规范",
        "text": (
            "2026-07-28 的 MCP 规范把协议内核改成无状态。它取消了 initialize/initialized 握手，"
            "也取消了 Mcp-Session-Id 会话头，每个请求在 _meta 中自带协议版本、客户端信息和能力。"
            "客户端如果想提前知道服务器能力，可以调用 server/discover。这样任何请求都可以落到"
            "负载均衡器后面的任意实例，不必为会话做粘性路由。"
        ),
    },
    {
        "doc_id": "rag-eval",
        "title": "RAG 评估的两层指标",
        "text": (
            "评估 RAG 时要拆成检索和生成两段。检索层看上下文召回率和上下文精确率：前者问"
            "“该找到的资料有没有漏”，后者问“找回来的资料有多少是真正相关的”。生成层看忠实度和"
            "答案相关性：回答是否只依据给定资料，以及是否真正回答了用户的问题。只测最终答案的"
            "好坏，会把检索错误和生成错误混在一起。"
        ),
    },
    {
        "doc_id": "chunking-tips",
        "title": "切块的取舍",
        "text": (
            "RAG 的第一步是切块。每块都要保留来源和位置。块太大容易稀释相关性。"
            "块太小又容易丢上下文。因此要按文档结构调整块大小。标题和段落是天然的边界。"
            "相邻块之间可以保留少量重叠。重叠能减少边界处丢句。但重叠也会增加索引和召回成本。"
            "最后要用真实问题检验切块效果。"
        ),
    },
    {
        "doc_id": "langgraph-interrupt",
        "title": "LangGraph interrupt 的重跑语义",
        "text": (
            "LangGraph 的 interrupt() 会把图挂起，并依赖 checkpointer 保存当前状态。恢复执行时，"
            "运行时会从节点开头重新执行整个节点，而不是从 interrupt 那一行继续。因此，在 interrupt() "
            "之前做的副作用必须幂等，否则恢复时会重复执行。生产环境还要把 InMemorySaver 换成"
            "持久化 checkpointer，进程重启才不会丢状态。"
        ),
    },
]


def chunk_text(doc_id: str, text: str, max_chars: int = 120, overlap: int = 24) -> list[dict]:
    if max_chars <= 0 or overlap < 0 or overlap >= max_chars:
        raise ValueError("要求 max_chars > overlap >= 0")
    import re


    spans = [
        (m.start(), m.end())
        for m in re.finditer(r"[^。！？；\n]+[。！？；\n]?", text)
        if m.group(0).strip()
    ]
    chunks: list[dict] = []
    index = 0
    i = 0
    while i < len(spans):
        first = i
        used = 0

        while i < len(spans):
            length = spans[i][1] - spans[i][0]
            if used and used + length > max_chars:
                break
            if not used and length > max_chars:
                break
            used += length
            i += 1
        if i == first:

            s_start, s_end = spans[first]
            end = min(s_start + max_chars, s_end)
            spans[first] = (end, s_end)
            piece = text[s_start:end].strip()
            start_pos, end_pos = s_start, end
        else:
            start_pos, end_pos = spans[first][0], spans[i - 1][1]
            piece = text[start_pos:end_pos].strip()
        if piece:
            chunks.append(
                {
                    "chunk_id": f"{doc_id}#{index:02d}",
                    "doc_id": doc_id,
                    "start": start_pos,
                    "end": end_pos,
                    "text": piece,
                    "char_count": len(piece),
                }
            )
            index += 1
        if not spans or end_pos >= len(text.rstrip()):
            break

        back = i
        acc = 0
        j = i - 1
        while j > first and acc + (spans[j][1] - spans[j][0]) <= overlap:
            acc += spans[j][1] - spans[j][0]
            back = j
            j -= 1
        if back == i and i < len(spans):
            back = i
        i = back if back < i else i
    return chunks


if __name__ == "__main__":
    all_chunks = []
    for doc in DOCS:
        all_chunks.extend(chunk_text(doc["doc_id"], doc["text"]))
    for chunk in all_chunks:
        preview = chunk["text"].replace("\n", " ")
        print(f"{chunk['chunk_id']:20s} [{chunk['start']:3d}:{chunk['end']:3d}] "
              f"{chunk['char_count']:3d}字  {preview[:36]}…")
    print(f"\n共 {len(DOCS)} 篇文档 → {len(all_chunks)} 个块")
```

Actual output (Python 3.12.11 locally; output strings are Chinese):

```text
mcp-2026-07-28#00    [  0:114] 114字  2026-07-28 的 MCP 规范把协议内核改成无状态。它取消了 i…
mcp-2026-07-28#01    [114:186]  72字  客户端如果想提前知道服务器能力，可以调用 server/discover…
rag-eval#00          [  0:115] 115字  评估 RAG 时要拆成检索和生成两段。检索层看上下文召回率和上下文精确率…
rag-eval#01          [115:141]  26字  只测最终答案的好坏，会把检索错误和生成错误混在一起。…
chunking-tips#00     [  0:112] 112字  RAG 的第一步是切块。每块都要保留来源和位置。块太大容易稀释相关性。块…
chunking-tips#01     [ 97:127]  30字  但重叠也会增加索引和召回成本。最后要用真实问题检验切块效果。…
langgraph-interrupt#00 [  0: 99]  99字  LangGraph 的 interrupt() 会把图挂起，并依赖 ch…
langgraph-interrupt#01 [ 99:191]  92字  因此，在 interrupt() 之前做的副作用必须幂等，否则恢复时会重…

共 4 篇文档 → 8 个块
```

Notice that `chunking-tips#01` starts at character 97 and overlaps 15 characters with the end of `chunking-tips#00`. Whole-sentence overlap avoids cutting a sentence in half, at the cost of uneven chunk sizes; choose your strategy by document type (contracts, code, papers).

---

## 16.5 Example 2: An Explainable BM25 Retriever First

Many beginners install a vector database first and then cannot explain why a chunk was missed. **BM25** is a classic lexical ranking function: it scores a chunk by query-term frequency, term rarity (IDF), and chunk length. It is fast, explainable, and still strong on keyword-heavy tasks.

This example builds an in-memory index over six chunks and runs two queries. Since Chinese has no spaces, the teaching tokenizer emits single characters plus adjacent bigrams; production systems should use a proper tokenizer.

```python
# 02_bm25_retriever.py — an explainable BM25 baseline (standard library only)
# Run: python 02_bm25_retriever.py
from __future__ import annotations

import math
import re
from collections import Counter

CHUNKS = [
    {"chunk_id": "mcp-2026#01", "title": "无状态内核",
     "text": "2026-07-28 的 MCP 规范把协议内核改成无状态：取消 initialize/initialized 握手和 Mcp-Session-Id 头，每个请求在 _meta 中自带协议版本、客户端信息与能力；需要预知能力时调用 server/discover。"},
    {"chunk_id": "mcp-2026#02", "title": "头部路由",
     "text": "2026-07-28 规范要求 Streamable HTTP 请求携带 Mcp-Method 和 Mcp-Name 请求头，网关可以只按头部路由和限流，不必解析 JSON 请求体。"},
    {"chunk_id": "rag-eval#01", "title": "检索与生成分开评",
     "text": "RAG 评估分成检索和生成两段：检索看上下文召回率与上下文精确率，生成看忠实度（是否只依据上下文）与答案相关性。"},
    {"chunk_id": "rag-eval#02", "title": "Contextual Retrieval",
     "text": "Contextual Retrieval 在切块时给每块补一句背景说明，同时建立上下文嵌入和上下文 BM25 索引；Anthropic 报告其失败检索减少 49%，加 rerank 后减少 67%（厂商博客在特定数据集上的结果）。"},
    {"chunk_id": "langgraph#01", "title": "interrupt 从头重跑",
     "text": "LangGraph 的 interrupt() 会把图挂起并依赖 checkpointer 保存状态；恢复时整个节点从头重新执行，所以 interrupt 之前的副作用要幂等。"},
    {"chunk_id": "skills#01", "title": "三级渐进披露",
     "text": "Agent Skills 使用三级渐进披露：启动时只加载 name 和 description，匹配任务后加载完整 SKILL.md，需要时再读 references、scripts 或 assets。"},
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


class BM25Index:

    def __init__(self, chunks: list[dict], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.tfs = [Counter(tokenize(c["text"])) for c in chunks]
        self.lengths = [sum(tf.values()) for tf in self.tfs]
        self.avg_len = sum(self.lengths) / len(self.lengths)
        self.df = Counter(term for tf in self.tfs for term in tf)

    def search(self, query: str, top_k: int = 3) -> list[tuple[dict, float]]:
        terms = tokenize(query)
        n = len(self.chunks)
        scored: list[tuple[int, float]] = []
        for i, tf in enumerate(self.tfs):
            score = 0.0
            for term in terms:
                freq = tf.get(term, 0)
                if not freq:
                    continue

                idf = math.log(1 + (n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                denom = freq + self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avg_len)
                score += idf * freq * (self.k1 + 1) / denom
            if score > 0:
                scored.append((i, score))
        scored.sort(key=lambda row: (-row[1], self.chunks[row[0]]["chunk_id"]))
        return [(self.chunks[i], round(score, 2)) for i, score in scored[:top_k]]


if __name__ == "__main__":
    index = BM25Index(CHUNKS)
    for query in ["MCP 2026-07-28 无状态协议", "RAG 怎么评估检索质量"]:
        print(f"\n问题：{query}")
        for rank, (chunk, score) in enumerate(index.search(query, top_k=3), start=1):
            print(f"  {rank}. {chunk['chunk_id']:14s} score={score:5.2f}  {chunk['title']}")
```

Actual output (locally):

```text

问题：MCP 2026-07-28 无状态协议
  1. mcp-2026#01    score= 8.55  无状态内核
  2. mcp-2026#02    score= 4.84  头部路由
  3. langgraph#01   score= 1.11  interrupt 从头重跑

问题：RAG 怎么评估检索质量
  1. rag-eval#01    score= 4.58  检索与生成分开评
  2. rag-eval#02    score= 0.91  Contextual Retrieval
```

### Vector retrieval, hybrid retrieval, and reranking

- **Vector retrieval**: embed questions and chunks and rank by cosine similarity. Handles paraphrases, but may miss exact model numbers, error codes, and proper nouns.
- **Hybrid retrieval**: run lexical (BM25) and vector retrieval together and fuse rankings, for example with **RRF (Reciprocal Rank Fusion)**. A common setup takes top 20–50 from each, fuses, then reranks.
- **Reranking**: score candidate chunks against the query with a cross-encoder or stronger model, then pass only the best 3–5 chunks to generation. In Anthropic's Contextual Retrieval experiment, adding rerank further lowered failures (section 16.3).

> With only a few dozen documents, BM25 plus structured metadata is often enough. **Get a baseline with the simplest retriever before adding vectors and reranking** — that makes failures easier to diagnose.

---

## 16.6 Example 3: Give Evidence to the Model and Audit Citations

The last step is to make the model answer **only from evidence and cite every factual sentence**. The script below retrieves top-3 chunks with local BM25, builds context labelled with `[chunk_id]`, calls an OpenAI-compatible `/chat/completions`, and checks by regex that every cited ID actually came from this retrieval result.

```python
# 03_rag_answer.py — retrieve evidence, ask an OpenAI-compatible model, audit citations
# Env: API_KEY / BASE_URL / MODEL. Standard library only.
# Verified with a local mock endpoint only, not a real model API.
from __future__ import annotations

import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from collections import Counter

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.getenv("MODEL", "gpt-6.2-sol")

CHUNKS = [
    {"chunk_id": "mcp-2026#01", "title": "无状态内核",
     "text": "2026-07-28 的 MCP 规范取消了 initialize/initialized 握手和 Mcp-Session-Id 头，每个请求在 _meta 中自带协议版本、客户端信息与能力；客户端需要预知能力时可调用 server/discover。"},
    {"chunk_id": "mcp-2026#02", "title": "头部路由",
     "text": "2026-07-28 规范要求 Streamable HTTP 请求携带 Mcp-Method 和 Mcp-Name 头，网关可以只按头部路由和限流。"},
    {"chunk_id": "rag-eval#01", "title": "检索与生成分开评",
     "text": "RAG 评估分成检索和生成两段：检索看上下文召回率与精确率，生成看忠实度与答案相关性。"},
    {"chunk_id": "langgraph#01", "title": "interrupt 从头重跑",
     "text": "LangGraph 的 interrupt() 依赖 checkpointer 保存状态；恢复时整个节点从头重新执行，interrupt 之前的副作用要幂等。"},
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


def search(query: str, top_k: int = 3) -> list[dict]:
    tfs = [Counter(tokenize(c["text"])) for c in CHUNKS]
    lengths = [sum(tf.values()) for tf in tfs]
    avg_len = sum(lengths) / len(lengths)
    df = Counter(term for tf in tfs for term in tf)
    n = len(CHUNKS)
    terms = tokenize(query)
    scored: list[tuple[float, dict]] = []
    for i, chunk in enumerate(CHUNKS):
        score = 0.0
        for term in terms:
            freq = tfs[i].get(term, 0)
            if not freq:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            denom = freq + 1.5 * (1 - 0.75 + 0.75 * lengths[i] / avg_len)
            score += idf * freq * 2.5 / denom
        if score > 0:
            scored.append((score, chunk))
    scored.sort(key=lambda row: (-row[0], row[1]["chunk_id"]))
    return [chunk for _, chunk in scored[:top_k]]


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


def audit_citations(answer: str, valid_ids: set[str]) -> tuple[list[str], list[str]]:
    cited = re.findall(r"\[([A-Za-z0-9_#-]+)\]", answer)
    missing = sorted({item for item in cited if item not in valid_ids})
    return cited, missing


def main() -> int:
    question = " ".join(sys.argv[1:]) or "MCP 2026-07-28 为什么取消会话？"
    hits = search(question, top_k=3)
    if not hits:
        print("没有检索到相关资料，拒绝硬答。")
        return 1
    context = "\n\n".join(f"[{c['chunk_id']}] {c['title']}\n{c['text']}" for c in hits)
    messages = [
        {"role": "system", "content": "你是严格依据资料的问答助手。只能使用给定资料，每个事实句后用 [chunk_id] 标注来源；资料不足就直说，不要补常识。"},
        {"role": "user", "content": f"问题：{question}\n\n资料：\n{context}"},
    ]
    try:
        answer = call_model(messages)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        print(f"模型接口返回 HTTP {exc.code}：{detail}")
        return 1
    except urllib.error.URLError as exc:
        print(f"无法连接模型接口：{exc.reason}")
        return 1

    print("检索到的证据：", [c["chunk_id"] for c in hits])
    print("\n回答：\n" + answer)
    cited, missing = audit_citations(answer, {c["chunk_id"] for c in hits})
    if not cited:
        print("\n引用检查：未通过 —— 回答没有标注任何来源")
        return 1
    if missing:
        print("\n引用检查：未通过 —— 出现资料里不存在的引用：" + ", ".join(missing))
        return 1
    print("\n引用检查：通过 —— " + ", ".join(sorted(set(cited))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

**Environment variables** (project-wide convention, see [code/README.en-US.md](../../code/README.en-US.md)):

- `API_KEY`: model provider key;
- `BASE_URL`: OpenAI-compatible base URL, default `https://api.openai.com/v1`;
- `MODEL`: model name, default `gpt-6.2-sol`.

```bash
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"
export MODEL="gpt-6.2-sol"
python 03_rag_answer.py "MCP 2026-07-28 为什么取消会话？"
```

**Verification boundary**: the author did not run this against a real model. A local mock `/chat/completions` returned an answer citing `[mcp-2026#01]`, and the script correctly sent the context, parsed the answer, and printed the passing citation audit. With a real model, missing citations or invented IDs make the script exit non-zero — that is a signal for you to investigate, not something to swallow silently.

---

## 16.7 Evaluation: Retrieval and Generation Must Be Measured Separately

If you only look at whether the final answer seems right, you cannot tell whether retrieval or generation failed. The RAGAS paper proposes automated dimensions for RAG evaluation ([arXiv:2309.15217](https://arxiv.org/abs/2309.15217)); in practice, start with:

| Layer | Metric | How to compute (small-scale manual or semi-automatic is fine) |
|-------|--------|----------------------------------------------------------------|
| Retrieval | **Hit@k / MRR** | Label 1–2 expected `chunk_id`s per question; check whether they appear in top-k and at what rank |
| Retrieval | **Context precision** | Ask a human or judge model what fraction of retrieved chunks is actually relevant |
| Generation | **Faithfulness** | Can every claim in the answer be supported by the given evidence? **No support means not faithful** |
| Generation | **Answer relevance** | Does the answer address the user's question instead of restating unrelated chunks? |
| End to end | **Citation accuracy** | Do `[chunk_id]` references exist and actually support the sentence? |

Minimum requirements for an evaluation set:

1. **Questions come from real users**, not just document headings; include unanswerable questions to see whether the model invents;
2. **Label expected `chunk_id`s** and maintain them when documents change;
3. **Keep failure cases** and regress against the same set whenever you change chunking, embeddings, or models;
4. **Never leak evaluation samples into prompts**, and do not use the same model as both sole author and sole judge.

The pass@k / pass^k, trajectory checks, and judge calibration from Chapter 13 apply here too. Chapter 17 combines retrieval evaluation, citation auditing, and generation checks into a capstone.

---

## 16.8 Pitfalls

1. **Chunking splits the answer in half**: "not supported" in one chunk, "refund" in the next, so "can I get a refund?" retrieves nothing useful. Add overlap, split on structure, or prepend headings.
2. **Vectors only, no keywords**: an error code like `E1024` gets blurred by embeddings. Use hybrid BM25 + vectors and boost exact terms.
3. **Bigger top-k must be safer**: 20 chunks raise cost, bury evidence in the middle (Lost in the Middle), and may surface contradictory old versions. Tune k with an evaluation set and rerank.
4. **Chunks lack metadata**: you cannot trace the source or filter by department permission. Every chunk needs `doc_id`, offsets, heading path, version/date; enforce permissions at retrieval, not only in the prompt.
5. **No index versioning**: documents change while old vectors remain. Rebuild and switch atomically, keeping a version number.
6. **No citations, or fabricated citations**: asking a model to write its own reference links is unreliable. Validate citations programmatically against retrieved IDs as in Example 3.
7. **Treat vendor blog numbers as guarantees**: the 49% / 67% Contextual Retrieval figures come from specific experiments. Re-measure every optimization on your own set.
8. **Blame the model for everything**: when answers are bad, separate retrieval misses, conflicting evidence, and instruction-following failures before switching to a bigger model.

---

## 16.9 Exercises

1. Change `max_chars` to 60 and `overlap` to 12 in `01_chunker.py`, observe the chunk count and overlap; then try heading-based chunking and compare Hit@3 on the same question.
2. Add three questions from your own domain to `02_bm25_retriever.py`, label their expected `chunk_id`s, and compute Hit@3 and MRR.
3. Add an older, contradictory document with a date to the corpus in `03_rag_answer.py`, tell the prompt to prefer newer evidence, and audit whether the answer still cites the old chunk.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Smaller chunks mean more chunks and a higher overlap ratio; heading-based splitting preserves semantic boundaries — compare Hit@3 on the same golden questions.
- **Ex2**: Annotate "which chunks should be hit", not "is the answer right"; MRR uses the reciprocal rank of the first correct hit.
- **Ex3**: Put dates into both evidence text and the prompt; the audit should check not only that the ID exists but that the cited chunk is the newest version.

</details>


---

## 16.10 Summary

| Concept | Key takeaway |
|---------|--------------|
| What RAG really is | Put the right evidence in front of the model at the right time; not "build a vector store" |
| Chunking | Sentence/paragraph alignment + metadata + modest overlap; Contextual Retrieval if needed |
| Retrieval | Start with BM25; then consider vectors, hybrid fusion (RRF), and reranking |
| Generation | Answer only from evidence, require `[chunk_id]` citations, validate programmatically |
| Evaluation | Retrieval: Hit@k / MRR / precision; generation: faithfulness / relevance; attribute failures separately |
| Boundaries | Vendor experiment numbers are not your guarantee; size, language, and permissions change results |

One-sentence summary:

> **Good RAG is not measured by fluent answers, but by whether you can point to the evidence behind each sentence — and whether it still finds the right evidence on a new batch of questions.**

---

## What to Learn Next

- Review [Chapter 9, MCP](../09-mcp/README.en-US.md) and [Chapter 18, MCP in Practice](../18-mcp-practice/README.en-US.md): wrap this chapter's `search` as an MCP server any host can call;
- Review [Chapter 13, Evaluation and Observability](../13-agent-evals/README.en-US.md): add Hit@k, faithfulness, and citation accuracy to regression;
- Next: [Chapter 17, Capstone: Intelligent Research Assistant](../17-capstone/README.en-US.md) — assemble retrieval, citation auditing, retry loops, and evaluation into one complete project.

---

> Previous chapter: [Chapter 15: Dify and Low-Code Platforms](../15-dify/README.en-US.md)
>
> Next chapter: [Chapter 17: Intelligent Research Assistant](../17-capstone/README.en-US.md)
>
> Back to: [Project home](../../README.en-US.md)

# 第16章：RAG 知识库 Agent —— 先让证据找得准，再让模型答得对

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（原创 + 一手核对）**
> 本章的讲解、代码、踩坑记录与练习为作者原创；涉及论文结论的表述均对照论文摘要，涉及厂商实验数据的表述明确标注为厂商博客结果，核对日期 **2026-12-18**。
> 本章 3 个 Python 示例只用标准库。示例 1、2 已在本机实际运行；示例 3 需要调用 OpenAI 兼容的 `/chat/completions` 接口，作者只用本地 mock 服务验证了请求与引用检查逻辑，**没有用真实模型跑过**（见 16.6 节）。
>
> | 来源 | 用途 |
> |------|------|
> | [Lewis et al., 2020, *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* (arXiv:2005.11401)](https://arxiv.org/abs/2005.11401) | RAG 的原始论文与基本定义（参数化记忆 + 非参数化向量索引） |
> | [Liu et al., 2023, *Lost in the Middle: How Language Models Use Long Contexts* (arXiv:2307.03172)](https://arxiv.org/abs/2307.03172) | 长上下文“中间信息容易丢”的 U 型现象 |
> | [Anthropic, *Introducing Contextual Retrieval*（官方研究博客）](https://www.anthropic.com/research/contextual-retrieval) | Contextual Embeddings / Contextual BM25 / rerank 的厂商实验数据与实现建议 |
> | [Es et al., 2023, *RAGAS: Automated Evaluation of Retrieval Augmented Generation* (arXiv:2309.15217)](https://arxiv.org/abs/2309.15217) | 将检索与生成分开评估的指标框架 |
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 16.1 为什么 RAG 不是“接个向量库就完了”

第15章里 Dify 的知识库把“上传文件 → 分段 → 检索 → 回答”包装成了几个表单，看起来很简单。真正落到工程里，问题通常出在表单掩盖掉的那几个步骤：

1. **没检索到**：文档里明明有答案，但切块把答案拦腰截断、关键词被分词器拆散，或者用户换了说法，召回结果全是无关段落。
2. **检索到了但没用对**：三块证据拼进提示词，模型引用了过时的那块，或者放在中间的证据被忽略。
3. **答案没有可核验的出处**：回答看起来很流畅，却找不到原句在哪一段，出了问题无法追溯。
4. **知识库本身脏了**：重复文档、旧版本、权限不同的文件混进同一个索引。

**RAG（Retrieval-Augmented Generation，检索增强生成）**最早由 Lewis 等人在 2020 年提出：给序列到序列模型配一个**参数化记忆（模型权重）**和一个**非参数化记忆（可检索的文档向量索引）**，生成时先去检索再生成。[RAG 原始论文](https://arxiv.org/abs/2005.11401) 解决的问题是知识密集型任务里“模型记不全、编得快”；今天的工程形态更复杂，但这句话仍然成立：**RAG 的核心不是模型，而是“在正确的时间，把正确的证据，以正确的方式放到模型面前”。**

### RAG、长上下文、微调怎么选

| 方案 | 适合什么 | 主要代价 |
|------|---------|---------|
| 长上下文直接塞资料 | 资料少（例如总量小于几百页）、变化少、问答不频繁 | 每轮 token 成本高，资料一多模型会漏看中间内容（见 16.2 节的 *Lost in the Middle*），且难做逐句溯源 |
| RAG 检索后生成 | 资料多、更新频繁、需要引用出处、按权限过滤 | 多了一套索引与检索链路，要维护切块、索引刷新与评估 |
| 微调 | 要改变模型的表达风格、固定输出格式或领域术语习惯 | 不能可靠地“记住”每天变化的私有事实；事实更新仍要重新训练或结合检索 |

> Anthropic 官方研究博客曾建议：如果知识库小于约 200,000 token（约 500 页），直接把整个知识库放进提示词往往更简单。[来源](https://www.anthropic.com/research/contextual-retrieval) 这是**厂商观点**，不是行业标准；实际选择要算清 token 成本、更新频率和权限边界。

---

## 16.2 最小架构：离线索引 + 在线问答

一个最小可用的 RAG 系统可以拆成两条链路：

![RAG 最小架构](../assets/fig-19-rag-architecture.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
离线（建索引）：
文档 → 解析 → 切块（保留 doc_id / 位置 / 标题） → 索引（BM25 / 向量 / 混合） → 存盘

在线（回答）：
问题 → 查询改写（可选） → 检索 top-k → 重排（可选） → 拼上下文 → 模型生成 → 引用检查 → 记录日志
```

</details>

四件事必须从第一天就放进数据结构：

- **`chunk_id`**：每个块要有稳定唯一的编号（例如 `doc_id#03`），回答里的引用和评估样本都靠它；
- **原文位置**：`start` / `end` 字符偏移或页码，方便回到原文核对；
- **元数据**：标题、来源路径、版本/日期、访问权限标签——检索后要按权限过滤，过期文档要有办法下线；
- **索引版本**：换了切块策略或 embedding 模型必须全量重建，不能新旧向量混着用。

### 为什么“Lost in the Middle”值得警惕

Liu 等人的论文测试了模型在长上下文中使用信息的位置效应：当相关信息放在上下文开头或结尾时表现最好，放在中间时明显下降，而且上下文越长下降越明显（[论文摘要](https://arxiv.org/abs/2307.03172)）。对 RAG 的直接启示是：**不是把 top-k 调得越大越好**。塞 20 个块进去，既增加成本，也可能把真正有用的块淹没在中间。先用评估集确定 k，必要时加重排，把最相关的放前面。

---

## 16.3 切块：RAG 里最容易被低估的一步

切块策略直接决定“检索能不能命中”。三种常见做法：

1. **固定长度 + 重叠**：按字符或 token 切，相邻块重叠 10%–20%。实现简单，但可能在句子中间截断；重叠能缓解边界丢句。
2. **结构感知**：按 Markdown 标题、段落、代码块、PDF 章节切；每块前缀带上标题路径（例如 `第16章 > 16.3 切块`），让小块也保留上下文。
3. **上下文增强（Contextual Retrieval）**：在切块时让模型为每块补一句“这段在讲什么、来自哪篇文档哪部分”的背景说明，再拿补充后的文本做 embedding 和 BM25。Anthropic 研究博客报告：在其测试中，Contextual Embeddings 把 top-20 检索失败率从 5.7% 降到 3.7%（降低 35%）；再叠加 Contextual BM25 降到 2.9%（降低 49%）；再加 rerank 降到 1.9%（降低 67%）。**这是特定数据集上的厂商实验数据，不能直接当成你业务上的提升幅度**，但“给孤立块补上下文”这个思路可操作。

一个实用的起步参数（经验值，不是规范）：每块 200–500 token，重叠 10%–15%；先用真实问题做小规模评估，再调切块大小和数量。

---

## 16.4 示例 1：句边界对齐的切块器

下面这个脚本只用标准库：按句号、问号、叹号、分号、换行切句，再把整句拼成不超过 `max_chars` 的块；下一块会回退若干整句作为重叠，总长度不超过 `overlap`。每块都带 `chunk_id`、`doc_id`、原文起止位置和字符数。

```python
# 01_chunker.py —— 把文档切成可引用的块（只用标准库）
# 依赖：Python 3.11+，无需安装第三方包
# 运行：python 01_chunker.py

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
    """按句子拼块（优先在句末断开），并尽量用上一块末尾的整句做重叠。"""
    if max_chars <= 0 or overlap < 0 or overlap >= max_chars:
        raise ValueError("要求 max_chars > overlap >= 0")
    import re

    # 把原文切成“句子 + 起止位置”，避免在句子中间截断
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
        # 尽量多装整句，但不超过 max_chars
        while i < len(spans):
            length = spans[i][1] - spans[i][0]
            if used and used + length > max_chars:
                break
            if not used and length > max_chars:
                break
            used += length
            i += 1
        if i == first:
            # 极端情况：单句超过 max_chars，只好硬切这一句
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
        # 回退到末尾若干整句作为下一块的重叠，总长度不超过 overlap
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

运行输出（本机 Python 3.12.11 实测）：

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

注意 `chunking-tips#01` 从第 97 个字符开始，和上一块 `chunking-tips#00` 的结尾重叠了 15 个字符——这就是“句级重叠”的效果。块里没有强行截断半句话，但代价是块长不完全均匀；生产环境里要按你的文档类型（合同、代码、论文）选择切法。

---

## 16.5 示例 2：先用 BM25 做可解释的检索

很多初学者一上来就装向量数据库，结果连“为什么这条没被召回”都查不出来。**BM25** 是经典的词项检索算法：它按查询词在块中的出现频率、词的稀有程度（IDF）和块长度打分，简单、快、可解释，在关键词匹配任务上仍然很强。

下面这个示例把 6 个知识块建成内存索引，查询“MCP 2026-07-28 无状态协议”和“RAG 怎么评估检索质量”。中文没有空格，教学代码用“单字 + 相邻二字”做简化分词；生产环境请换 jieba、ICU 或按业务词典分词。

```python
# 02_bm25_retriever.py —— 不装向量库，先用 BM25 做可解释的检索（只用标准库）
# 依赖：Python 3.11+，无需安装第三方包
# 运行：python 02_bm25_retriever.py
# 说明：中文按“单字 + 相邻二字”切词，是教学用简化分词，不等于生产级分词器。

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
    """英文数字按词切，中文切成单字和相邻二字，保留词形便于 BM25 计分。"""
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
    """一个最小可用的 BM25 索引：k1 控制词频饱和，b 控制文档长度惩罚。"""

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
                # 加 1 的 IDF 写法：即使词出现在多数文档里，分数也不会变成负数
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

运行输出（本机实测）：

```text

问题：MCP 2026-07-28 无状态协议
  1. mcp-2026#01    score= 8.55  无状态内核
  2. mcp-2026#02    score= 4.84  头部路由
  3. langgraph#01   score= 1.11  interrupt 从头重跑

问题：RAG 怎么评估检索质量
  1. rag-eval#01    score= 4.58  检索与生成分开评
  2. rag-eval#02    score= 0.91  Contextual Retrieval
```

### 向量检索、混合检索与重排

- **向量检索**：用 embedding 模型把问题和块映射成向量，按余弦相似度找语义相近的块。能处理“换了说法”的问题，但可能漏掉精确型号、错误码、专有名词。
- **混合检索**：同时跑词项检索（BM25）和向量检索，用 **RRF（Reciprocal Rank Fusion）** 等方法融合排名。常见做法是各取 top 20–50，再融合、重排。
- **重排（Rerank）**：用一个 cross-encoder 或更强的模型对候选块逐对打分，只把最相关的 3–5 块交给生成模型。Anthropic 的 Contextual Retrieval 实验里，加 rerank 后失败率进一步下降（见 16.3 节）。

> 文档量只有几十篇时，纯 BM25 加结构化元数据往往已经够用。**先用最简单的检索拿到基线指标，再决定要不要加向量、加 rerank**——这比一开始就搭一套复杂管道更容易定位问题。

---

## 16.6 示例 3：把证据交给模型，并检查引用

检索对了，最后一步是让模型**只依据证据回答、每个事实句带引用**。下面脚本在本地 BM25 检索出 top-3 后，拼成带 `[chunk_id]` 标签的上下文，调用 OpenAI 兼容的 `/chat/completions`，最后用正则检查回答里引用的 ID 是否真的来自本次检索结果。

```python
# 03_rag_answer.py —— 检索 → 把证据交给模型 → 检查引用是否真的来自证据
# 依赖：只用 Python 标准库（Python 3.11+）
# 环境变量：API_KEY / BASE_URL / MODEL（沿用本项目统一约定）
# 运行：python 03_rag_answer.py "MCP 2026-07-28 为什么取消会话？"
# 说明：本脚本只用本地小型 BM25 演示流程；作者用本地 mock 接口验证过请求与引用检查，未用真实模型跑过。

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
    """用最小 BM25 从 CHUNKS 里找证据（生产环境替换成你的混合检索）。"""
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

**环境变量**（全项目统一约定，见 [code/README.md](../../code/README.md)）：

- `API_KEY`：模型服务密钥；
- `BASE_URL`：OpenAI 兼容地址，默认 `https://api.openai.com/v1`；
- `MODEL`：模型名，默认 `gpt-6.2-sol`。

运行方式：

```bash
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"
export MODEL="gpt-6.2-sol"
python 03_rag_answer.py "MCP 2026-07-28 为什么取消会话？"
```

**验证边界**：作者没有用真实模型跑过这个脚本，只用本地 mock HTTP 服务模拟 `/chat/completions` 返回了一个带 `[mcp-2026#01]` 的回答，确认脚本能正确发送上下文、解析回答并输出“引用检查：通过”。接真实模型时如果回答没带引用或引用了不存在的 ID，脚本会以非零状态退出——这正是给你的人工排查信号，不要静默吞掉。

---

## 16.7 评估：检索和生成必须分开看

如果只看“最终回答像不像对的”，你无法知道问题出在检索还是生成。RAGAS 论文提出用检索增强生成的多个维度做自动评估（[arXiv:2309.15217](https://arxiv.org/abs/2309.15217)）；工程上可以先落四个指标：

| 层 | 指标 | 怎么算（小规模人工/半自动即可） |
|----|------|----------------------------------|
| 检索 | **Hit@k / MRR** | 每个问题标 1–2 个应命中的 `chunk_id`；看 top-k 是否包含，以及排在第几 |
| 检索 | **上下文精确率** | 请人（或裁判模型）判断召回块中真正相关的比例 |
| 生成 | **忠实度** | 回答中的每个断言能否在给定证据里找到支撑；**没有证据支撑就算不忠实** |
| 生成 | **答案相关性** | 回答是否解决了用户的问题，而不是复述了几段无关资料 |
| 端到端 | **引用正确率** | 回答里的 `[chunk_id]` 是否真实存在且支持对应句子 |

做评估集的最低要求：

1. **问题来自真实用户**，不要只抄文档里的标题；至少包含“文档里没有答案”的问题，检验模型会不会胡编；
2. **每条样本标出应命中的 `chunk_id`**，文档更新后同步维护；
3. **保留失败案例**：改切块、改 embedding、换模型时用同一套样本回归；
4. **不要把评估样本放进提示词**，也不要用同一个模型既生成答案又当唯一裁判。

第13章讲过的 pass@k / pass^k、轨迹检查与裁判校准，在 RAG 里同样适用；第17章会把检索评估、引用审计和生成评估组合成一个毕业项目。

---

## 16.8 踩坑记录

1. **切块把答案切两半**：例如“不支持”在上一块、“退款”在下一块，结果查询“支持退款吗”命中不到。加重叠、按标题/段落切块，或给块加标题前缀。
2. **只看向量、不看关键词**：错误码 `E1024` 被 embedding 模糊掉。用 BM25 + 向量混合检索，并对精确词项做加权。
3. **把 top-k 调得越大越安心**：把 20 个块塞进提示词，成本涨、中间块被忽略（Lost in the Middle），引用也可能指向矛盾旧版。用评估集选 k，配合 rerank。
4. **块没有元数据**：出了问题找不到原文，也无法按部门权限过滤。每个块至少带 `doc_id`、位置、标题路径、版本/日期；权限必须在检索层过滤，不能只靠提示词。
5. **索引更新没有版本**：文档改了，旧向量还在；检索到过期内容还自信引用。重建索引要原子切换，保留版本号。
6. **回答没有引用，或引用造假**：让模型“自己写参考链接”是不可靠的。引用必须由程序从检索结果校验，见示例 3。
7. **拿厂商博客的数字当承诺**：Contextual Retrieval 的 49%/67% 是特定实验的结果，不是你的数据。任何优化都用自己的评估集复测。
8. **把 RAG 当“背锅侠”**：模型回答不好时先拆开看是检索召回失败、证据冲突，还是生成不听话；不要一味换更大的模型。

---

## 16.9 动手练习

1. 把 `01_chunker.py` 的 `max_chars` 改成 60、`overlap` 改成 12，观察块数和重叠区域变化；再尝试“按 Markdown 标题切块”，对比同一问题的 Hit@3。
2. 给 `02_bm25_retriever.py` 增加 3 条你的业务问题作为黄金样本，手工标注应命中的 `chunk_id`，计算 Hit@3 和 MRR。
3. 在 `03_rag_answer.py` 的语料里加入一条与问题矛盾但更旧的资料，给证据带上日期，要求在提示词中优先使用更新版本，并在引用审计里检查是否仍引用了旧块。

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：块变小则块数变多、重叠占比上升；按标题切块保住语义边界，用同一组黄金问题对比 Hit@3。
- **练习2**：标注的是“应命中哪些块”，不是“答案对不对”；MRR 看第一个正确命中的排名倒数。
- **练习3**：日期写进证据文本与提示词；审计除了查 ID 存在，还要查引用的是不是最新版本。

</details>


---

## 16.10 小结

| 知识点 | 核心内容 |
|--------|---------|
| RAG 的本质 | 在正确时间把正确证据放到模型面前；不是“建个向量库” |
| 切块 | 句/段落对齐 + 元数据 + 适量重叠；必要时做 Contextual Retrieval |
| 检索 | 先 BM25 基线，再考虑向量、混合检索（RRF）与 rerank |
| 生成 | 只依据证据回答，强制 `[chunk_id]` 引用，再用程序校验引用 |
| 评估 | 检索看 Hit@k / MRR / 精确率，生成看忠实度 / 答案相关性，分开归因 |
| 边界 | 厂商实验数据不是你的效果承诺；大小、语言、权限不同，结果不同 |

一句话总结：

> **RAG 做得好不好，不看回答有多流畅，而看你能否指出“这句话来自哪一块证据”，以及换一批问题后它还能不能找对。**

---

## 接下来学什么

- 回看[第9章 MCP](../09-mcp/README.md) 与[第18章 MCP 实战](../18-mcp-practice/README.md)：把本章的 `search` 工具封装成 MCP Server，让任意 Host 接入；
- 回看[第13章 评估与可观测性](../13-agent-evals/README.md)：把 Hit@k、忠实度、引用正确率纳入回归；
- 下一章：[第17章 毕业项目：智能研究助手](../17-capstone/README.md) —— 把检索、引用审计、重试循环和评估组装成一个完整项目。

---

> 上一章：[第15章：Dify 与低代码平台](../15-dify/README.md)
>
> 下一章：[第17章：智能研究助手](../17-capstone/README.md)
>
> 返回：[项目首页](../../README.md)

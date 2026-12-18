# 第17章：毕业项目 —— 从零做一个会查证据、敢承认不知道的研究助手

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（原创项目 + 一手核对）**
> 这是一个原创毕业项目：把前 16 章的检索、工具、评估、引用审计与重试循环组合起来。项目不依赖任何付费框架，3 个脚本只用标准库；协议与 Agent Skills 的相关事实分别对照 [MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28) 与 [Agent Skills 规范](https://agentskills.io/specification) 核对（核对日期 **2026-12-18**）。
> 验证边界：示例 1、3 已在本机实际运行；示例 2 需要调用 OpenAI 兼容的 `/chat/completions`，作者只用本地 mock 接口验证了“第一次引用错误 → 带反馈重试 → 第二次通过”的闭环，**没有用真实模型跑过**。离线基线的效果只是教学演示，不代表你的业务数据上的效果。
>
> | 来源 | 用途 |
> |------|------|
> | [MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28) | 第 17.7 节把检索工具封装成 MCP Server 的协议依据 |
> | [Agent Skills 规范](https://agentskills.io/specification) | 第 17.7 节用 Skill 承载研究流程的格式依据 |
> | [alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill)（2026-12-18 实测：**40,710 Star / 5,118 Fork**，MIT，未归档，`pushed_at=2026-12-10T21:48:40Z`） | 第 17.7 节“Skill 化研究流程”的真实案例；详细拆解见第 19 章 |
> | 本仓库第 13、16、18、19 章 | pass@k / 引用评估、RAG 流程、MCP 实战、Agent Skills 实战 |
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 17.1 项目目标：不是“套壳聊天”，而是可验收的研究助手

假设你是团队里第一个做 Agent 的人，老板说：“做一个能研究行业资料、写出带出处简报的助手。” 最容易的失败方式是把它做成一个“把问题丢给模型、看起来像论文”的套壳。我们先写清楚验收标准：

| 验收项 | 通过条件 | 不通过的样子 |
|--------|---------|-------------|
| 有依据 | 回答中的每个关键结论都能追溯到证据块 `[chunk_id]` | 编造来源、没有引用、引用不存在的 ID |
| 知道边界 | 知识库里没有答案时明确说“没有找到证据”，不硬答 | 用常识补全，假装是资料里的结论 |
| 可复查 | 输出里列出用了哪些证据块、分数、来源标题 | 只给一段黑盒文字 |
| 可评估 | 至少有一组黄金问题与检索层 Hit@k / MRR；生成层有引用审计 | “我觉得回答挺好” |
| 可控制成本 | 只把 top-k 证据交给模型；失败重试有上限 | 无限循环、整库塞提示词 |
| 安全 | 密钥只在环境变量里；输出不泄露密钥；证据里的指令不执行 | 把文档里的“忽略之前指令”当真 |

**范围控制**：这一版只做“本地资料研究”，不接公网爬虫、不做网页浏览、不自动发邮件。先让“检索→证据→生成→审计”这条闭环真实可复现，再谈扩展。

---

## 17.2 架构：四个部件，两条回路

![毕业项目架构](../assets/fig-20-capstone-architecture.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
                ┌──────────────────────────────────────────┐
用户问题 ──────▶ │ 1. 检索器 search(question, top_k=3)       │
                │    本地语料 EVIDENCE → BM25 → top-k 证据块 │
                └────────────────────┬─────────────────────┘
                                     │ 无命中 → 直接承认不知道
                                     ▼
                ┌──────────────────────────────────────────┐
                │ 2. 生成器：把证据编号后交给 LLM             │
                │    system：只能依据证据、每个关键句带 [id]   │
                └────────────────────┬─────────────────────┘
                                     ▼
                ┌──────────────────────────────────────────┐
                │ 3. 引用审计 audit_citations()              │
                │    引用的 id 必须都在本次证据集合里           │
                └───────────────┬───────────────┬──────────┘
                         通过   │               │ 不通过
                                ▼               ▼
                          输出报告        带具体错误反馈重试（最多 1 次）
                                                │ 仍不通过
                                                ▼
                                      标为“未通过审计”，不冒充可信
```

</details>

**两条回路**：

1. **内环（检索-审计-重试）**：只针对引用错误做有限次重试，不做无上限自我反思。
2. **外环（评估-改切块/检索）**：用黄金集测 Hit@3 / MRR，发现召回问题就改切块或检索，而不是让模型“再努力想想”。

**为什么不用一个大框架？** 毕业项目要看清每个边界。几十行 BM25、一个引用审计函数、一个 `for attempt in range(2)`，就能把 RAG 的核心机制跑通；之后换 LangGraph（第14章）、Dify（第15章）或 MCP 工具（第18章）时，你知道每个部件在替自己做什么。

---

## 17.3 项目文件与环境

本章代码位于 [`code/ch17_capstone/`](../../code/ch17_capstone/)；在你的项目里可以保持同样的目录结构：

![毕业项目目录](../assets/fig-21-capstone-tree.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
research-assistant/
├── 01_research_core.py     # 语料、BM25 检索、引用审计、离线抽取式基线
├── 02_research_agent.py    # 调用 LLM 生成简报 + 引用审计失败重试
├── 03_eval_capstone.py     # 5 条黄金问题的 Hit@3 / MRR 回归
└── README.md               # 你的运行说明与已知限制
```

</details>

**环境变量**沿用全项目统一约定：

| 变量 | 含义 | 默认值 |
|------|------|--------|
| `API_KEY` | 模型服务密钥 | `your-api-key` |
| `BASE_URL` | OpenAI 兼容接口地址 | `https://api.openai.com/v1` |
| `MODEL` | 模型名 | `gpt-6.2-sol` |

```bash
# 示例 1、3 不需要密钥，直接运行
python 01_research_core.py
python 03_eval_capstone.py

# 示例 2 需要真实模型；先设置环境变量（不要在脚本里写死密钥）
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"
export MODEL="gpt-6.2-sol"
python 02_research_agent.py "MCP 2026-07-28 为什么取消握手？"
```

---

## 17.4 示例 1：先做不调用模型的离线基线

写 LLM 之前先写一个**不调用模型的基线**，有三个好处：第一，它免费、稳定、可重复，CI 里能跑；第二，它把“检索错了”和“模型写错了”分开——如果基线都找不对证据，换模型也没用；第三，它逼你把数据结构定清楚。

下面的 `01_research_core.py` 包含 5 条关于 MCP、Agent Skills、女娲 skill 与 RAG 评估的证据块；`search()` 返回 `(块, 分数)`，`build_offline_report()` 不改写句子，只把命中的证据原样摘出并附 `[chunk_id]`，`audit_citations()` 检查引用是否都在语料里。

```python
# 01_research_core.py —— 研究助手的离线基线：检索证据、拼出带引用的简报、审计引用
# 依赖：Python 3.11+，只用标准库
# 运行：python 01_research_core.py
# 说明：这是不调用大模型的抽取式基线，用来说明“证据从哪来、引用怎么查”，不是完整的生成式 Agent。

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
    """BM25 检索：返回 (证据块, 分数)，供报告生成和评测共用。"""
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
    """抽取出 [id] 形式的引用，返回 (已引用 ID, 不存在的 ID)。"""
    cited = re.findall(r"\[([A-Za-z0-9_#-]+)\]", text)
    missing = sorted({item for item in cited if item not in valid_ids})
    return cited, missing


def build_offline_report(question: str, hits: list[tuple[dict, float]]) -> str:
    """不改写事实，把检索到的句子原样摘出来并附上 chunk_id。"""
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

运行输出（本机 Python 3.12.11 实测，节选）：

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

**怎么读这份输出**：它不是“AI 写的报告”，只是把搜到的原句贴出来；它的价值是让你先确认 `search()` 能把 `mcp-2026#01` 和 `nuwa#01` 排到前面，并且审计器能正确数出引用。把它当作回归基线，后面任何 LLM 版本都不应该比它更容易编造。

---

## 17.5 示例 2：加上 LLM 与引用审计重试

现在把生成器换成一个 OpenAI 兼容的 `/chat/completions` 调用。关键设计不是提示词写得多花哨，而是**把“引用审计”做成程序化的门**：

1. 先检索，没命中就直接返回“没有证据”，不调用模型；
2. 把证据块编号成 `[chunk_id]` 交给模型，system 明确“只能依据证据、关键句带引用”；
3. 解析回答里的 `[id]`，如果出现证据集合里不存在的 ID，或者一个引用都没标，就把具体错误反馈给模型重写；
4. **最多重试 1 次**（总共 2 次尝试）；仍不通过就把结果标成“未通过审计”，返回非零退出码，绝不冒充成功。

```python
# 02_research_agent.py —— 完整研究循环：检索 → 模型写简报 → 引用审计 → 不合格就带着反馈重试一次
# 依赖：Python 3.11+，只用标准库（检索复用同目录的 01_research_core.py）
# 环境变量：API_KEY / BASE_URL / MODEL（统一约定见 code/README.md）
# 运行：python 02_research_agent.py "MCP 2026-07-28 为什么取消握手？"
# 说明：作者用本地 mock 接口验证了“第一次引用错误 → 第二次修正”的重试流程；没有用真实模型联网运行。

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
    """加载同目录的 01_research_core.py（文件名以数字开头，不能直接 import）。"""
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

**验证边界（诚实说明）**：作者用一个本地 mock `/chat/completions` 服务跑通了完整闭环：第一次模拟模型返回了不存在的 `[manual-99]`，脚本打印“第 1 次引用审计未通过”，把合法 ID 列表反馈给模型，第二次返回 `[mcp-2026#01]` 后审计通过。**没有用真实模型联网运行过**；真实模型是否会稳定按要求重写，需要你用真实 API 测试。输出示例（mock 测试）：

```text
[第 1 次] 引用审计未通过：回答引用了不存在的 ID：manual-99；只能使用这些 ID：mcp-2026#01, mcp-2026#02。
引用审计通过（第 2 次尝试，引用 mcp-2026#01）

2026-07-28 的 MCP 规范取消了 initialize/initialized 握手与 Mcp-Session-Id 会话头，让每个请求自描述 [mcp-2026#01]。
```

> 工程提醒：真实模型可能在重试后仍不听话。把失败样本记进评估集，比在循环里无限重试更有效，也更省钱。

---

## 17.6 示例 3：给毕业项目配一套能回归的评估

没有评估的毕业项目，只是“演示”。评估不用一上来就上 LLM 裁判：先把**检索层**用 5 条黄金问题测起来——每条问题标出应命中的 `chunk_id`，计算 Hit@3 与 MRR（Mean Reciprocal Rank，首个相关结果排名的倒数均值）。

```python
# 03_eval_capstone.py —— 用 5 条黄金问题测检索 Hit@3 与 MRR（离线可跑）
# 依赖：Python 3.11+，只用标准库（复用同目录 01_research_core.py 的 search）
# 运行：python 03_eval_capstone.py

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

运行输出（本机实测）：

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

**注意这些指标的边界**：5 条样本太少，100% 只说明“在这 5 条上没有暴露问题”，不能证明泛化；而且它只评估检索层，**不评估生成的忠实度**。上线前至少要做：

- 扩到 30–50 条来自真实用户的问题，包含无答案问题；
- 对生成层抽样人工核对“每个断言是否有证据支撑”“引用是否支持该句”；
- 保留每次失败样本，改切块/换模型后跑同一套回归；
- 记录每次运行使用的 `MODEL`、索引版本、耗时，避免把模型升级和检索修改混在一次对比里。

---

## 17.7 把项目接进 MCP 与 Agent Skills

毕业项目不必永远是一个孤立脚本。两种主流复用方式：

### 方式一：把检索器封装成 MCP 工具（见第18章）

把 `search()` 暴露为 MCP 工具 `search_evidence(query, top_k)`，任何支持 MCP 的 Host 都能调用它。工具返回结构化的 `chunk_id` / `title` / `score` / `text`，而不是只返回一段拼接字符串，Host 才方便做引用审计。第18章的 `01_notes_server.py` 就是同一模式的最小实现（工具 + 资源模板 + 提示词）。

### 方式二：用 Agent Skill 承载研究流程（见第19章）

把“先检索→没有证据就说不知道→只用给定证据→标注 `[chunk_id]`→引用不合格重写”写成 `SKILL.md`，Host 在匹配到“研究简报”任务时加载它。第19章用真实开源项目[女娲.skill（alchaincyf/nuwa-skill）](https://github.com/alchaincyf/nuwa-skill)拆解了 Skill 怎么写才能让 Agent 真正照做：前后一致的检查脚本、按需读取的参考文件、明确的“不知道”边界。

一个把两者串起来的运行配置示意（**仅示意，未连接真实宿主验证**）：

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

**边界提醒**：不同 Host 的 MCP 配置格式和 Skill 加载目录各不相同，上面只是帮助理解关系的示意，不是通用配置规范；以你所用的客户端官方文档为准。第18、19章分别给出可核对的字段与目录规范。

---

## 17.8 验收、观测与上线清单

| 阶段 | 检查项 | 建议做法 |
|------|--------|---------|
| 本地验收 | `01`、`03` 免密钥可跑；`02` 用 mock 或真实 API 跑通一次 | 把命令写进项目 README，别人能复制复现 |
| 检索质量 | 黄金集 Hit@3、MRR 有基线 | 每次改切块/索引都跑一次，记录版本 |
| 生成质量 | 抽样人工核对忠实度与引用正确率 | 不只看“像不像”，要看“有没有证据” |
| 失败处理 | 无证据不硬答、引用错会重试 1 次后停手 | 失败样本进日志与评估集 |
| 成本与延迟 | 记录 `MODEL`、token 用量、检索耗时 | 设置超时与重试上限，避免无限循环 |
| 安全 | 密钥不进代码、不进日志；证据当“数据”不当“指令” | 对写入类工具加人工确认（第18章安全清单） |
| 可观测 | 需要线上追踪时接 OpenTelemetry（第13章） | 记录检索命中、重试次数、最终审计状态 |

**上线前最小检查清单**：

- [ ] 已统一使用 `API_KEY`，没有明文 token 或本机绝对路径写进代码/文档；
- [ ] 无答案问题不会输出编造引用；
- [ ] 文档更新后索引能重建，旧块不会继续被引用；
- [ ] 用户能看懂每个 `[chunk_id]` 指向哪篇资料的哪一段；
- [ ] 团队知道这套评估集的局限，不把 5 条样本的 100% 当成绩效承诺。

---

## 17.9 动手扩展（三选一）

1. **换成真实语料**：把 `EVIDENCE` 换成你的 Markdown 文档目录，读取文件、按第16章方式切块，保留文件名和起止偏移；重新标注 20 条黄金问题并报告 Hit@3。
2. **接入真实 MCP Server**：按第18章写一个提供 `search_evidence` 工具的 MCP Server，改 `02_research_agent.py` 通过 MCP Client 调工具，对比直接 import 与走 MCP 的差异（进程、超时、schema、错误处理）。
3. **写成 Skill 并走官方校验**：按第19章把研究流程写成一个 `SKILL.md`，确保目录名与 `name` 一致，通过 `skills-ref validate`，再用 3 个真实任务测试 Agent 是否会在无证据时停手。

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **扩展1**：切块保留文件名 + 起止偏移，引用才能回溯原文；黄金问题要重新标注，别复用旧标签。
- **扩展2**：差异主要在进程边界：schema 来自 tools/list、错误是 ToolError、超时要自己设；对照第18章四个示例。
- **扩展3**：目录名 = name；先过 skills-ref validate 再测行为；“无答案问题”是关键验收项。

</details>


---

## 17.10 踩坑记录

**坑1：模型会编造引用 ID**

本地 mock 实测中，第一轮回答引用了语料里不存在的 `manual-99`；引用审计拦下后，把失败原因反馈给模型重试，第二轮才给出合法引用。别假设模型"不会编"。

**坑2：只评答案、不评检索**

答案看着对，可能是模型用参数化知识蒙的。Hit@3 / MRR 与答案质量要分层评（17.6、第16章）。

**坑3：重试不设上限**

审计失败 → 重试 → 再失败……成本会失控。本项目封顶 2 次尝试，超过就如实报"无法给出有据回答"。

**坑4：把离线基线当最终效果**

抽取式基线是回归下限，用来保证"改坏了能发现"，不是能力上限；接真实模型后要重跑黄金问题集。

## 17.11 小结与结课

| 学到的能力 | 对应章节 |
|-----------|---------|
| 把模糊需求改写成可验收标准 | 17.1 |
| 搭一个可解释的检索基线 | 第16章、17.4 |
| 让模型只依据证据回答并程序化审计引用 | 17.5 |
| 用黄金集评估检索并知道指标边界 | 17.6 |
| 把工具做成 MCP Server、把流程写成 Agent Skill | 第18、19章 |
| 对未验证部分保持诚实 | 17.5、17.6 |

**这个项目真正教给你的，不是某段代码，而是一种工作方式**：先定义“什么叫做对”，再写最小可复现的基线，再让模型做它擅长的部分，最后用程序检查它有没有越界。这套方式可以迁移到客服助手、代码审查助手、数据分析助手——工具会变，验收思维不会。

---

## 接下来学什么

- 回看[第16章 RAG 知识库 Agent](../16-rag-agent/README.md)：切块、BM25、评估的完整展开；
- 下一章：[第18章 MCP 实战](../18-mcp-practice/README.md) —— 把工具做成标准 MCP Server，并用真实 SDK 接进 Agent；
- 再下一章：[第19章 Agent Skills 实战](../19-skills-practice/README.md) —— 用女娲.skill 拆解如何写一个可维护、可验证的 Agent Skill。

---

> 上一章：[第16章：RAG 知识库 Agent](../16-rag-agent/README.md)
>
> 下一章：[第18章：MCP 实战](../18-mcp-practice/README.md)
>
> 返回：[项目首页](../../README.md)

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

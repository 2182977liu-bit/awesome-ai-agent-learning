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

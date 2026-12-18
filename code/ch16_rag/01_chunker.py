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

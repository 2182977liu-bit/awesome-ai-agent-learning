# 01_notes_server.py —— 一个可用的项目笔记 MCP Server（mcp 2.x）
from __future__ import annotations

import argparse
import re

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError

NOTES = {
    "mcp-2026-07-28": {
        "title": "MCP 2026-07-28 规范要点",
        "text": "2026-07-28 规范把 MCP 改成无状态内核：取消 initialize/initialized 握手和 Mcp-Session-Id，每个请求自带协议版本与客户端能力；Streamable HTTP 请求带 Mcp-Method 和 Mcp-Name 头。",
    },
    "skills-progressive-disclosure": {
        "title": "Agent Skills 的渐进式披露",
        "text": "Agent Skills 用 SKILL.md 的 name 与 description 做发现，激活时加载完整 SKILL.md，需要时再读 scripts/、references/、assets/；规范建议 SKILL.md 正文少于 5000 token。",
    },
    "rag-eval": {
        "title": "RAG 评估要先分层",
        "text": "RAG 评估至少拆成检索与生成两段：检索看召回率和上下文精确率，生成看忠实度与答案相关性；只测最终答案会把两类错误混在一起。",
    },
}

mcp = MCPServer(
    "notes-server",
    instructions="项目笔记服务器：先用 search_notes 找 note_id，再用 get_note 读取全文。",
)


def _tokens(text: str) -> set[str]:
    text = text.lower()
    words = set(re.findall(r"[a-z0-9_]+", text))
    chars = re.findall(r"[\u4e00-\u9fff]", text)
    words.update(chars)
    words.update("".join(chars[i:i + 2]) for i in range(len(chars) - 1))
    return words


def _search(query: str, limit: int) -> list[dict]:
    q = _tokens(query)
    scored = []
    for note_id, note in NOTES.items():
        haystack = _tokens(note["title"] + "\n" + note["text"])
        score = len(q & haystack)
        if score:
            scored.append((score, note_id, note))
    scored.sort(key=lambda row: (-row[0], row[1]))
    return [
        {
            "note_id": note_id,
            "title": note["title"],
            "score": score,
            "snippet": note["text"][:48] + "…",
        }
        for score, note_id, note in scored[:limit]
    ]


@mcp.tool()
def search_notes(query: str, limit: int = 3) -> list[dict]:
    """Search project notes by keyword and return matching note IDs, titles and snippets."""
    if not query.strip():
        raise ToolError("query 不能为空")
    safe_limit = max(1, min(limit, 10))
    return _search(query, safe_limit)


@mcp.tool()
def get_note(note_id: str) -> dict:
    """Read one project note by its exact note_id."""
    if note_id not in NOTES:
        raise ToolError(f"没有 note_id={note_id!r}，请先调用 search_notes 查可用 ID。")
    note = NOTES[note_id]
    return {"note_id": note_id, "title": note["title"], "text": note["text"]}


@mcp.resource("note://{note_id}")
def note_resource(note_id: str) -> str:
    """Read a project note as Markdown, addressed by note://{note_id}."""
    if note_id not in NOTES:
        raise ResourceNotFoundError(f"Unknown note: {note_id}")
    note = NOTES[note_id]
    return f"# {note['title']}\n\n{note['text']}\n"


@mcp.prompt()
def research_brief(topic: str) -> str:
    """Draft a research brief prompt using the most relevant local notes."""
    hits = _search(topic, 3)
    if not hits:
        return f"请围绕「{topic}」写一份研究简报，并明确说明本地笔记中没有相关资料。"
    lines = [f"- [{hit['note_id']}] {hit['title']}" for hit in hits]
    return (
        f"请围绕「{topic}」写一份不超过 300 字的研究简报。\n"
        "只使用下列资料，引用时标注 [note_id]：\n" + "\n".join(lines)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="项目笔记 MCP Server")
    parser.add_argument("--http", action="store_true", help="用 Streamable HTTP 启动（默认 stdio）")
    parser.add_argument("--port", type=int, default=8000, help="HTTP 监听端口（默认 8000）")
    args = parser.parse_args()
    if args.http:
        mcp.run(transport="streamable-http", host="127.0.0.1", port=args.port)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

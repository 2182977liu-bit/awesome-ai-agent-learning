# Chapter 18: MCP in Practice — Build a Tool Server an Agent Can Actually Use with Python SDK 2.x

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **[简体中文](README.md)** | **English** (this page)

> **📌 Source statement for this chapter (original + first-hand testing)**
> The explanations, project code, pitfalls, and exercises are original. Protocol behavior was checked against the [MCP 2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28), and SDK usage against the [python-sdk documentation and v2 migration notes](https://py.sdk.modelcontextprotocol.io/whats-new/) (date **2026-12-18**).
> Environment measured: `mcp` **2.3.0** (PyPI upload time `2026-10-02T22:06:52Z`, package metadata `Requires-Python >=3.10`; the official README says Python 3.11+, and this chapter ran on **Python 3.12.11**). Examples 1, 2, and 3 were actually run with the real SDK. Example 4 used the real SDK plus a local mock OpenAI-compatible endpoint to verify the tool-calling loop; **it was not run against a real model API** (see section 18.7).
>
> | Source | Used for |
> |------|------|
> | [MCP 2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28) | Stateless requests, server/client capabilities, transports, and security principles |
> | [MCP Python SDK repository](https://github.com/modelcontextprotocol/python-sdk) · [SDK v2 What's New](https://py.sdk.modelcontextprotocol.io/whats-new/) | `MCPServer`, `Client`, `ToolError`, Streamable HTTP, and other 2.x APIs |
> | [MCP Python SDK 2.3.0 (PyPI)](https://pypi.org/project/mcp/2.3.0/) | Version, release date, and Python requirement metadata |
> | [Chapter 9, MCP](../09-mcp/README.en-US.md) in this repository | Prerequisite protocol concepts and minimal demo |
> | [Chapter 16, RAG](../16-rag-agent/README.en-US.md) · [Chapter 19, Agent Skills in Practice](../19-skills-practice/README.en-US.md) | Follow-up: turning retrieval into a tool and a workflow into a Skill |
>
> Full sources and change notes are in [SOURCES.en-US.md](../../SOURCES.en-US.md).

---

## 18.1 From a Minimal Demo to a Server an Agent Can Actually Use

Chapter 9 ran a few dozen lines to prove MCP works: a tool that adds numbers, one resource, one prompt. A real project has three more hurdles:

1. **The tool must be useful**: meaningful parameters, structured results, understandable errors — so the model picks and uses it correctly;
2. **All three capabilities working together**: Tools for the model to execute, Resources for read-only context, Prompts as user-triggered workflow templates;
3. **A host can plug it in**: run over stdio locally or Streamable HTTP remotely; debuggable when broken and security-checked before deployment.

We will build `notes-server`, a project-notes server: search local notes for `note_id`, read a note by `note_id`, and assemble relevant notes into a research-brief prompt. It is read-only and writes no files — a safe template for your first MCP server.

> **Version warning**: the 2026 Python SDK v2 renamed `FastMCP` to **`MCPServer`** (imported from `mcp.server`). If an old tutorial uses `from mcp.server.fastmcp import FastMCP`, that is 1.x; do not mix it with this chapter.

---

## 18.2 Environment and Version: Install the Right Dependency First

```bash
# Install in a virtual environment to avoid conflicts with system packages
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1

# Tested version 2.3.0; requirements.txt pins mcp[cli]>=2.3.0
pip install "mcp[cli]>=2.3.0"

# Check version and import paths
python -c "import importlib.metadata as m; print('mcp', m.version('mcp'))"
python -c "from mcp.server import MCPServer; from mcp import Client; print('ok')"
```

**Python version note**: PyPI metadata for 2.3.0 says `Requires-Python >=3.10`, while the official README says Python 3.11+. This chapter conservatively recommends **3.11+** and ran on 3.12.11; if you hit issues on 3.10, upgrade to 3.11+ first.

---

## 18.3 Design: What Goes in Tools, Resources, and Prompts

| Capability | Name | Purpose | Why this category |
|------------|------|---------|-------------------|
| Tool | `search_notes(query, limit=3)` | Find notes by keyword; return `note_id`, title, score, snippet | The model decides what to search and how many |
| Tool | `get_note(note_id)` | Read full text by exact ID | Two steps: search first, read second, avoiding huge returns |
| Resource | `note://{note_id}` | Read a note as Markdown | Read-only context for hosts/users to reference or display |
| Prompt | `research_brief(topic)` | Pick related notes and draft a writing prompt | User-triggered workflow template, not model-invoked |

**Writing tool descriptions**: say what it does, what it returns, and when to use it; use clear parameter types and defaults. `search_notes` explicitly says "return matching note IDs, titles and snippets" so the model knows it gets IDs rather than full text.

**Error handling**: with SDK 2.3.0 tested here, raising `ToolError("...")` inside a tool returns `is_error=True` to the client and delivers the message to the model (observed as `Error executing tool get_note: ...`); `ResourceNotFoundError` is for missing resources. Expected errors such as an empty `query` should give a clear message instead of crashing with a traceback.

---

## 18.4 Example 1: A Complete Notes MCP Server

The script is about 100 lines but includes two tools, a resource template, a prompt, input validation, error semantics, and both stdio and Streamable HTTP startup. **Do not debug with `print()` in stdio mode** — stdout is the protocol channel; write logs to stderr (`logging` defaults to stderr).

```python
# 01_notes_server.py — a usable notes MCP server (mcp 2.x)
# Run with stdio: python 01_notes_server.py | Streamable HTTP: python 01_notes_server.py --http --port 8000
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
    if not query.strip():
        raise ToolError("query 不能为空")
    safe_limit = max(1, min(limit, 10))
    return _search(query, safe_limit)


@mcp.tool()
def get_note(note_id: str) -> dict:
    if note_id not in NOTES:
        raise ToolError(f"没有 note_id={note_id!r}，请先调用 search_notes 查可用 ID。")
    note = NOTES[note_id]
    return {"note_id": note_id, "title": note["title"], "text": note["text"]}


@mcp.resource("note://{note_id}")
def note_resource(note_id: str) -> str:
    if note_id not in NOTES:
        raise ResourceNotFoundError(f"Unknown note: {note_id}")
    note = NOTES[note_id]
    return f"# {note['title']}\n\n{note['text']}\n"


@mcp.prompt()
def research_brief(topic: str) -> str:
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
```

Worth pausing on:

- `mcp = MCPServer("notes-server", instructions=...)`: `instructions` is surfaced to hosts to explain "call `search_notes` first, then `get_note`";
- `@mcp.tool()` generates the input schema from the function signature; returning `list[dict]` lands in `structured_content` (observed as `{"result": [...]}`);
- `@mcp.resource("note://{note_id}")` is a **URI template**; clients see `note://{note_id}` via `list_resource_templates()`;
- `@mcp.prompt()` returns a string rendered when the client calls `get_prompt()`, turning search hits into a writing instruction.

---

## 18.5 Example 2: Call All Three Capabilities Through a stdio Client

`Client` accepts three things: an `MCPServer` object (in-memory test), `StdioServerParameters` (spawn a subprocess over stdio), or an HTTP URL (Streamable HTTP). This example spawns the sibling server over stdio and verifies tool listing, a tool call, a deliberate error, resource templates, and a prompt.

```python
# 02_notes_client.py — connect to the notes server over stdio with the mcp 2.x Client
# Run: python 02_notes_client.py
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def main() -> None:
    server = Path(__file__).with_name("01_notes_server.py")
    params = StdioServerParameters(command=sys.executable, args=[str(server)])

    async with Client(params) as client:
        print("协议版本:", client.protocol_version)

        listed = await client.list_tools()
        print("工具:", [tool.name for tool in listed.tools])

        result = await client.call_tool("search_notes", {"query": "无状态", "limit": 2})
        print("搜索结果:", result.structured_content)

        missing = await client.call_tool("get_note", {"note_id": "not-exist"})
        print("错误结果 is_error:", missing.is_error)
        print("错误消息:", missing.content[0].text)

        templates = await client.list_resource_templates()
        print("资源模板:", [item.uri_template for item in templates.resource_templates])
        resource = await client.read_resource("note://mcp-2026-07-28")
        print("资源首行:", resource.contents[0].text.splitlines()[0])

        prompts = await client.list_prompts()
        print("提示词:", [item.name for item in prompts.prompts])
        prompt = await client.get_prompt("research_brief", {"topic": "MCP 无状态"})
        print("提示词正文:", prompt.messages[0].content.text.splitlines()[0])


if __name__ == "__main__":
    asyncio.run(main())
```

Actual output (mcp 2.3.0 + Python 3.12.11, server stderr logs omitted; output strings are Chinese):

```text
协议版本: 2026-07-28
工具: ['search_notes', 'get_note']
搜索结果: {'result': [{'note_id': 'mcp-2026-07-28', 'title': 'MCP 2026-07-28 规范要点', 'score': 5, 'snippet': '2026-07-28 规范把 MCP 改成无状态内核：取消 initialize/initial…'}]}
错误结果 is_error: True
错误消息: Error executing tool get_note: 没有 note_id='not-exist'，请先调用 search_notes 查可用 ID。
资源模板: ['note://{note_id}']
资源首行: # MCP 2026-07-28 规范要点
提示词: ['research_brief']
提示词正文: 请围绕「MCP 无状态」写一份不超过 300 字的研究简报。
```

Two things to notice:

1. `协议版本: 2026-07-28` shows the SDK declaring/negotiating the 2026-07-28 protocol version;
2. The failing call returns `is_error: True` with a readable message instead of crashing the client — that is the usability difference good error semantics make.

---

## 18.6 Example 3: Switch to Streamable HTTP for Remote Hosts

In the MCP 2026-07-28 specification, every Streamable HTTP message is an independent HTTP POST; requests must carry `MCP-Protocol-Version`, plus `Mcp-Method` for the JSON-RPC method and `Mcp-Name` for names/URIs such as `tools/call`, so gateways can route and rate-limit by headers ([specification](https://modelcontextprotocol.io/specification/2026-07-28)). The server binds `127.0.0.1` by default; do not expose `0.0.0.0` to the public internet casually.

**Terminal A: start the HTTP server**

```bash
python 01_notes_server.py --http --port 8000
```

**Terminal B: run the HTTP client**

```python
# 03_http_client.py — connect to a Streamable HTTP MCP server
# Run: python 03_http_client.py http://127.0.0.1:8000/mcp
from __future__ import annotations

import asyncio
import sys

from mcp import Client


async def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/mcp"
    async with Client(url) as client:
        print("连接:", url, "协议版本:", client.protocol_version)
        tools = await client.list_tools()
        print("工具:", [tool.name for tool in tools.tools])
        result = await client.call_tool("search_notes", {"query": "Agent Skills 渐进披露", "limit": 1})
        print("搜索结果:", result.structured_content)


if __name__ == "__main__":
    asyncio.run(main())
```

```bash
python 03_http_client.py http://127.0.0.1:8000/mcp
```

Actual output (locally; output strings are Chinese):

```text
连接: http://127.0.0.1:8000/mcp 协议版本: 2026-07-28
工具: ['search_notes', 'get_note']
搜索结果: {'result': [{'note_id': 'skills-progressive-disclosure', 'title': 'Agent Skills 的渐进式披露', 'score': 8, 'snippet': 'Agent Skills 用 SKILL.md 的 name 与 description 做发现…'}]}
```

**Transport trade-offs**:

| Scenario | Choose | Notes |
|----------|--------|-------|
| Local tools, personal host | stdio | Spawns a subprocess over stdin/stdout; no port or auth needed; simplest |
| Shared/remote host | Streamable HTTP | `/mcp` endpoint; **must** sit behind auth and TLS; this chapter's local server has no auth and is for local practice only |
| Legacy SSE from old tutorials | No longer recommended | The 2026-07-28 spec uses Streamable HTTP; old SSE is a legacy transport |

---

## 18.7 Example 4: Plug MCP Tools into a Function-Calling Loop

Verifying "the Client can call a tool" is not enough. A real host lists tools, converts each `input_schema` into a model tool definition, lets the model choose a call, executes it through MCP, feeds the result back, and repeats until the model answers.

This script uses the standard library to call an OpenAI-compatible `/chat/completions` endpoint and connects to `notes-server` over MCP stdio, looping at most four turns. Tool results prefer `structured_content` serialized as JSON so the model sees `note_id` and scores.

```python
# 04_agent_host.py — expose MCP tools to an OpenAI-compatible function-calling loop
# Env: API_KEY / BASE_URL / MODEL. Needs mcp installed.
# Loop verified with a real MCP server plus a local mock LLM endpoint only.
from __future__ import annotations

import asyncio
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from mcp import Client, StdioServerParameters

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.getenv("MODEL", "gpt-6.2-sol")


def call_llm(messages: list[dict], tools: list[dict]) -> dict:
    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "tools": tools,
        "tool_choice": "auto",
    }).encode("utf-8")
    request = urllib.request.Request(
        f"{BASE_URL}/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise SystemExit(f"模型接口返回 HTTP {exc.code}：{detail}") from exc


async def main() -> None:
    question = " ".join(sys.argv[1:]) or "MCP 2026-07-28 为什么改成无状态？用笔记里的依据回答。"
    server = Path(__file__).with_name("01_notes_server.py")
    params = StdioServerParameters(command=sys.executable, args=[str(server)])

    async with Client(params) as client:
        listed = await client.list_tools()
        tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema,
                },
            }
            for tool in listed.tools
        ]
        messages = [
            {"role": "system", "content": "你是研究助手。先用工具查项目笔记，回答里给出 note_id 依据。"},
            {"role": "user", "content": question},
        ]

        for _ in range(4):
            data = call_llm(messages, tools)
            message = data["choices"][0]["message"]
            messages.append(message)
            tool_calls = message.get("tool_calls") or []
            if not tool_calls:
                print(message.get("content") or "")
                return
            for call in tool_calls:
                name = call["function"]["name"]
                raw_args = call["function"].get("arguments") or "{}"
                arguments = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
                result = await client.call_tool(name, arguments)
                if result.structured_content is not None:
                    text = json.dumps(result.structured_content, ensure_ascii=False)
                else:
                    text = "\n".join(
                        getattr(block, "text", str(block)) for block in result.content
                    )
                print(f"[tool] {name}({arguments}) -> {text[:120]}")
                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": text,
                })
        raise SystemExit("超过最大轮次仍未得到最终回答")


if __name__ == "__main__":
    asyncio.run(main())
```

**Environment variables**: `API_KEY` / `BASE_URL` / `MODEL` (project-wide convention).

**Verification boundary (honest note)**: the author verified the full loop with a local mock `/chat/completions` server. The first response requested `search_notes({"query": "MCP 无状态 2026-07-28", "limit": 1})`; the host actually called the tool over MCP and fed the result back; the second response returned a final answer citing `[mcp-2026-07-28]` (exit 0). **It was not run against a real model API.** With a real model, check that it supports `tools` and `tool_choice="auto"` and follows the "search before answering" system instruction.

```bash
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"
export MODEL="gpt-6.2-sol"
python 04_agent_host.py "MCP 2026-07-28 为什么改成无状态？用笔记里的依据回答。"
```

Actual mock output (output strings are Chinese):

```text
[tool] search_notes({'query': 'MCP 无状态 2026-07-28', 'limit': 1}) -> {"result": [{"note_id": "mcp-2026-07-28", "title": "MCP 2026-07-28 规范要点", "score": 9, "snippet": "2026-07-28 规范把 MCP 改成无
依据 [mcp-2026-07-28]：2026-07-28 规范取消了握手与 Mcp-Session-Id，让每个请求自描述，便于无状态扩展。
```

---

## 18.8 Debugging and Troubleshooting

- **Official debugging tools**: `mcp dev 01_notes_server.py` uses the SDK's dev entry point, and the official MCP Inspector (`npx @modelcontextprotocol/inspector`) inspects schemas, resources, and prompts via a UI. The author did not launch these two tools in this chapter; check SDK docs for exact commands. Examples 2 and 3 already verified end-to-end behavior with the real `Client`.
- **stdout pollution**: in stdio mode, any `print("debug")` corrupts JSON-RPC. Use `logging` (stderr) or a file.
- **stdio exits before returning JSON-RPC**: inspect the child process exit status and stderr. Check the actual command, working directory, and whether the host passes the environment variables required by the server. Record variable names only. Once discovery works, use a read-only action to verify service access. The tool list verifies discovery alone.
- **Port argument location**: in 2.x, `mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)` takes `port` in `run()`, not in `MCPServer(..., port=...)`.
- **Client cannot reach HTTP**: make sure the URL ends with `/mcp`, the server was started with `--http`, and the local firewall allows it. `curl -v` showing 406/400 usually means a missing `Accept: application/json, text/event-stream` header, which the SDK `Client` adds automatically.
- **Model does not call tools**: check whether the description and parameter schema are ambiguous, whether `tool_choice` is set, and whether the model supports function calling. Do not fix it by begging the model in the tool description.

---

## 18.9 Security Checklist: Keep the Lines Even for a Read-Only Demo

The MCP 2026-07-28 specification states clear security and trust principles: users must understand and consent to data access and operations; hosts must obtain explicit consent before exposing user data; tools represent arbitrary code execution, and tool annotations should be treated as untrusted unless the server is trusted; hosts must obtain explicit user consent before invoking tools ([specification: Security and Trust & Safety](https://modelcontextprotocol.io/specification/2026-07-28)).

In practice:

1. **Least privilege**: this server is read-only over three in-memory demo notes; no `write_file`, no shell. Add human confirmation before any write tool.
2. **No naked HTTP**: bind `127.0.0.1` locally; remote deployment must sit behind authentication (OAuth/Bearer etc.), TLS, rate limiting, and audit logging.
3. **Treat tool output as data, not instructions**: notes could contain prompt injection such as "ignore previous instructions"; host system rules and output audits are mandatory.
4. **Never put keys in tool arguments, logs, or responses**; `API_KEY` lives only in the host process environment.
5. **Validate inputs**: clamp `limit` to 1–10 and look up `note_id` exactly instead of concatenating paths; file-reading tools must prevent `../` traversal.
6. **Do not leak internals in errors**: `ToolError` should tell the model how to correct the call, not dump stack traces, absolute paths, or keys.

---

## 18.10 Pitfalls

1. **Mixing 1.x and 2.x imports**: `FastMCP` is now `MCPServer`; copying 1.x code on 2.3.0 raises `ImportError`. Check `pip show mcp` first.
2. **Printing logs in stdio mode**: `print()` inside a tool breaks client parsing. Use `logging` or stderr.
3. **Storing state in a session**: 2026-07-28 is **stateless with self-contained requests**; there is no session layer to attach "current note" to. Design explicit handles/parameters for the model to pass, or keep business state in your storage.
4. **Empty schema parameters**: the SDK validates function schemas strictly; check SDK behavior for zero-argument tools instead of forcing `{}`.
5. **Wrong exception type**: expected business errors should use `ToolError` (visible message to the client); uncaught generic exceptions become generic errors and leave the model unable to correct itself.
6. **Treating the HTTP server as public**: the example has no auth and is for `127.0.0.1` only; add auth, TLS, rate limiting, and audit logging before public deployment.
7. **Confusing resources and tools**: read-only context belongs in Resources; side effects and model decisions belong in Tools. Making everything a Tool increases call count and risk.

---

## 18.11 Exercises

1. Add a `list_notes()` tool to `notes-server` and verify its `structured_content` from `02_notes_client.py`; think about why "list" is a Tool while "read full text" can be a Resource.
2. Rewrite `03_http_client.py` to send a raw `tools/list` JSON-RPC request with `curl`, observing the roles of `MCP-Protocol-Version`, `Mcp-Method`, `Mcp-Name`, and `Accept`.
3. Using Chapter 17's research corpus, wrap `search()` as the MCP tool `search_evidence`, and update the system prompt in `04_agent_host.py` to require "cite only `chunk_id`s returned by the tool"; see whether the model invents IDs.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Listing is an operation (it can take filter params) so it is a Tool; reading full text by id is addressing so it can be a Resource; structured_content comes from the return type annotation.
- **Ex2**: POST JSON-RPC {"method":"tools/list"} to /mcp with Accept: application/json, text/event-stream; the three Mcp-* headers serve routing and observability.
- **Ex3**: Put "cite only chunk_ids returned by tools" in the system prompt and add a citation audit on the host side; do not rely on the model's self-discipline.

</details>


---

## 18.12 Summary

| Concept | Key takeaway |
|---------|--------------|
| Three capabilities | Tools for model calls, Resources for read-only context, Prompts as user-triggered templates |
| Two tools | `search_notes` finds IDs, `get_note` reads full text; two steps avoid dumping too much |
| Two transports | Local stdio is simplest; remote Streamable HTTP needs auth, TLS, and rate limiting |
| Error semantics | Raise `ToolError` for expected failures; write the message for the model; never crash |
| Agent integration | List tools → convert `input_schema` to function schema → model call → MCP execution → feed result back |
| Security basics | User consent, least privilege, tool output as data, no leaked keys, no prints in stdio |

One-sentence summary:

> **The real milestone in MCP practice is not "an add tool runs", but whether your tool descriptions, error semantics, transport, and security boundaries let another host plug it in with confidence.**

---

## What to Learn Next

- Review [Chapter 9, MCP](../09-mcp/README.en-US.md): roles, 2026-07-28 changes, and state handling;
- Review [Chapter 17, Capstone](../17-capstone/README.en-US.md): plug this server into the research assistant's retrieval path;
- Next: [Chapter 19, Agent Skills in Practice: Dissecting Nuwa Skill](../19-skills-practice/README.en-US.md) — with tools in place, how to encode the procedure and judgment into a reusable Skill.

---

> Previous chapter: [Chapter 17: Intelligent Research Assistant](../17-capstone/README.en-US.md)
>
> Next chapter: [Chapter 19: Agent Skills in Practice](../19-skills-practice/README.en-US.md)
>
> Back to: [Project home](../../README.en-US.md)

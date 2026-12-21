# 第18章：MCP 实战 —— 用 Python SDK 2.x 做一个真的能被 Agent 调用的工具服务器

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（原创 + 一手实测）**
> 本章的讲解、项目代码、踩坑记录与练习为作者原创；协议行为对照 [MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28)，SDK 用法对照 [python-sdk 官方文档与 v2 迁移说明](https://py.sdk.modelcontextprotocol.io/whats-new/) 核对（日期 **2026-12-18**）。
> 环境实测：`mcp` **2.3.0**（PyPI 上传时间 `2026-10-02T22:06:52Z`，包元数据 `Requires-Python >=3.10`；官方 README 写“Python 3.11+”，本章在 **Python 3.12.11** 上运行）。示例 1、2、3 用真实 SDK 实际跑通；示例 4 用真实 SDK + 本地 mock 的 OpenAI 兼容接口验证了工具调用循环，**没有用真实模型 API 运行**（见 18.7 节）。
>
> | 来源 | 用途 |
> |------|------|
> | [MCP 2026-07-28 规范](https://modelcontextprotocol.io/specification/2026-07-28) | 无状态请求、Server/Client 能力、传输与安全原则 |
> | [MCP Python SDK 仓库](https://github.com/modelcontextprotocol/python-sdk) · [SDK v2 新特性（What's New）](https://py.sdk.modelcontextprotocol.io/whats-new/) | `MCPServer`、`Client`、`ToolError`、`Streamable HTTP` 等 2.x 用法 |
> | [MCP Python SDK 2.3.0（PyPI）](https://pypi.org/project/mcp/2.3.0/) | 版本号、发布时间与 Python 版本元数据 |
> | 本仓库[第9章 MCP](../09-mcp/README.md) | 协议概念与最小 demo 的前置知识 |
> | 本仓库[第16章 RAG](../16-rag-agent/README.md) · [第19章 Agent Skills 实战](../19-skills-practice/README.md) | 把检索做成工具、把流程写成 Skill 的后续组合 |
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 18.1 从“最小 demo”到“能被 Agent 用起来的 Server”

第9章我们用几十行代码验证了 MCP 能跑：一个只会加法的工具、一个资源、一个 Prompt。真实项目里要跨过三道坎：

1. **工具要真的有用**：参数有意义、返回结构化、错误可理解，模型才能选对、用对；
2. **三种能力配合**：Tools 给模型执行、Resources 给上下文读取、Prompts 给用户触发的工作流模板；
3. **能被 Host 接进去**：既能用 stdio 在本地跑，也能用 Streamable HTTP 暴露给远程 Host；出问题能调试，上线前过安全清单。

这一章我们做一个**项目笔记服务器 `notes-server`**：在本地笔记里按关键词找 `note_id`、按 `note_id` 读全文、把相关笔记组装成研究简报提示词。它只读、不写文件，适合作为你第一个“敢让别人接”的 MCP Server 模板。

> **版本提醒**：2026 年的 Python SDK v2 把 `FastMCP` 更名为 **`MCPServer`**（从 `mcp.server` 导入）。你在旧教程里看到的 `from mcp.server.fastmcp import FastMCP` 属于 1.x 写法，别和本章混用。

---

## 18.2 环境与版本：先把依赖装对

```bash
# 建议在虚拟环境里安装，避免和系统 Python 包冲突
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell 用 .venv\Scripts\Activate.ps1

# 本章实测版本 2.3.0；requirements.txt 已写 mcp[cli]>=2.3.0
pip install "mcp[cli]>=2.3.0"

# 确认版本和导入路径
python -c "import importlib.metadata as m; print('mcp', m.version('mcp'))"
python -c "from mcp.server import MCPServer; from mcp import Client; print('ok')"
```

**关于 Python 版本**：PyPI 2.3.0 的元数据写 `Requires-Python >=3.10`，官方 README 写推荐 Python 3.11+。本章按 README 保守建议用 **3.11+**，并在 3.12.11 上实测；如果你在 3.10 上遇到问题，升级到 3.11+ 再试。

---

## 18.3 设计：工具、资源、提示词各放什么

| 能力 | 名字 | 用途 | 为什么放这一类 |
|------|------|------|---------------|
| Tool | `search_notes(query, limit=3)` | 按关键词找笔记，返回 `note_id`、标题、分数、摘要 | 模型需要主动决定查什么、查几条 |
| Tool | `get_note(note_id)` | 按精确 ID 读全文 | 两步走：先搜再读，避免一次返回太多内容 |
| Resource | `note://{note_id}` | 以 Markdown 读取一篇笔记 | 只读上下文，Host/用户可直接引用或展示 |
| Prompt | `research_brief(topic)` | 根据主题挑相关笔记，生成写作提示词 | 由用户触发的工作流模板，不是模型自动调 |

**工具描述怎么写**：描述要告诉模型“做什么、返回什么、什么时候用”，参数用清晰类型与默认值。比如 `search_notes` 的描述明确写 “return matching note IDs, titles and snippets”，模型才知道结果是 ID 列表而不是全文。

**错误怎么处理**：在本章实测的 SDK 2.3.0 里，工具内部抛出 `ToolError("...")` 时，客户端会收到 `is_error=True`，并且错误文本会带给模型（实测为 `Error executing tool get_note: 没有 note_id=...`）；`ResourceNotFoundError` 用于资源找不到。空 `query` 这类可预期错误直接给明确中文提示，别让服务器抛栈崩溃。

---

## 18.4 示例 1：完整的笔记 MCP Server

这个脚本只有 100 多行，但已经包含：两个工具、一个资源模板、一个提示词、参数校验、错误语义、stdio 与 Streamable HTTP 两种启动方式。**不要在 stdio 模式里用 `print()` 调试**——stdout 是协议通道，日志请写到 stderr（`logging` 默认就是 stderr）。

```python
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
```

几个读代码时值得停一下的点：

- `mcp = MCPServer("notes-server", instructions=...)`：`instructions` 会随初始化/发现结果交给 Host，告诉模型“先 `search_notes` 再 `get_note`”；
- `@mcp.tool()` 会自动根据函数签名生成 input schema；返回 `list[dict]` 会被放进 `structured_content`（实测返回 `{"result": [...]}`）；
- `@mcp.resource("note://{note_id}")` 是 **URI 模板**，客户端在 `list_resource_templates()` 里能看到 `note://{note_id}`；
- `@mcp.prompt()` 返回的字符串在客户端 `get_prompt()` 时渲染，用来把检索结果拼成可读的写作指令。

---

## 18.5 示例 2：用 stdio 客户端把三种能力都调一遍

`Client` 可以直接接三种东西：一个 `MCPServer` 对象（内存里测试）、`StdioServerParameters`（拉起子进程走 stdio）、或一个 HTTP URL（走 Streamable HTTP）。下面用 stdio 启动同目录的服务器，依次验证列工具、调工具、故意触发错误、读资源模板、取提示词。

```python
# 02_notes_client.py —— 用 mcp 2.x Client 通过 stdio 连接项目笔记服务器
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

运行输出（mcp 2.3.0 + Python 3.12.11 实测，去掉了服务器端 stderr 日志）：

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

注意两件事：

1. 输出里的 `协议版本: 2026-07-28` 是 SDK 自动按 2026-07-28 规范协商/声明协议版本的实测结果；
2. 错误调用返回的是 `is_error: True` 和可读错误文本，而不是把整个客户端进程弄崩——这就是“错误语义”带来的可用性差别。

---

## 18.6 示例 3：改用 Streamable HTTP，让远程 Host 也能连

MCP 2026-07-28 规范中，Streamable HTTP 的每个请求都是一次独立 HTTP POST；请求必须带 `MCP-Protocol-Version` 头，且 `Mcp-Method` 标明 JSON-RPC 方法名、`Mcp-Name` 标明 `tools/call` 等的名称或 URI，网关可以只按头部路由与限流（[规范](https://modelcontextprotocol.io/specification/2026-07-28)）。服务器默认监听本地 `127.0.0.1`，不要一上来绑 `0.0.0.0` 暴露到公网。

**终端 A：启动 HTTP 服务器**

```bash
python 01_notes_server.py --http --port 8000
```

**终端 B：运行 HTTP 客户端**

```python
# 03_http_client.py —— 连接 Streamable HTTP 版 MCP Server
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

运行输出（本机实测）：

```text
连接: http://127.0.0.1:8000/mcp 协议版本: 2026-07-28
工具: ['search_notes', 'get_note']
搜索结果: {'result': [{'note_id': 'skills-progressive-disclosure', 'title': 'Agent Skills 的渐进式披露', 'score': 8, 'snippet': 'Agent Skills 用 SKILL.md 的 name 与 description 做发现…'}]}
```

**传输取舍**：

| 场景 | 选什么 | 说明 |
|------|-------|------|
| 本地工具、个人 Host | stdio | 启动子进程，走标准输入输出，不需要端口和鉴权，最简单 |
| 团队共享、远程 Host | Streamable HTTP | 走 `/mcp` 端点；**必须**放在认证与 TLS 后面，本章的本地服务器没有鉴权，只适合本机练手 |
| 旧教程里的 SSE | 不再推荐 | 2026-07-28 规范使用 Streamable HTTP；老 SSE 属于遗留传输 |

---

## 18.7 示例 4：把 MCP 工具接进 Function Calling 循环

只验证“Client 能调用工具”还不够——真实 Host 做的事是：列出工具 → 把 `input_schema` 转成模型能理解的功能定义 → 模型决定调用 → Host 通过 MCP 执行 → 把结果回填给模型 → 直到模型给出最终答案。

下面脚本用标准库调用 OpenAI 兼容 `/chat/completions`，通过 MCP 的 stdio 连接 `notes-server`，最多循环 4 轮。工具结果优先用 `structured_content` 序列化成 JSON 回填，保证模型能读到 `note_id` 与分数。

```python
# 04_agent_host.py —— 把 MCP 工具接进 OpenAI 兼容的 Function Calling 循环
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

**环境变量**：`API_KEY` / `BASE_URL` / `MODEL`（全项目统一约定）。

**验证边界（诚实说明）**：作者用本地 mock `/chat/completions` 服务验证了完整循环——第一次响应要求调用 `search_notes({"query": "MCP 无状态 2026-07-28", "limit": 1})`，Host 真正通过 MCP 调到工具并把结果回填，第二次响应给出带 `[mcp-2026-07-28]` 的最终回答（退出码 0）。**没有用真实模型 API 运行**；接真实模型时请检查模型是否支持 `tools` 与 `tool_choice="auto"`，以及是否遵守“先查再答”的 system 指令。

运行方式：

```bash
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"
export MODEL="gpt-6.2-sol"
python 04_agent_host.py "MCP 2026-07-28 为什么改成无状态？用笔记里的依据回答。"
```

实测 mock 输出：

```text
[tool] search_notes({'query': 'MCP 无状态 2026-07-28', 'limit': 1}) -> {"result": [{"note_id": "mcp-2026-07-28", "title": "MCP 2026-07-28 规范要点", "score": 9, "snippet": "2026-07-28 规范把 MCP 改成无
依据 [mcp-2026-07-28]：2026-07-28 规范取消了握手与 Mcp-Session-Id，让每个请求自描述，便于无状态扩展。
```

---

## 18.8 调试与排错：先看协议，再看模型

- **官方调试方式**：`mcp dev 01_notes_server.py` 可用 SDK 自带的开发入口调工具；也可以用官方 MCP Inspector（`npx @modelcontextprotocol/inspector`）通过界面检查 schema、资源和 Prompt。这两个工具本章未实际启动，具体命令以 SDK 文档为准；本章示例 2、3 已经用真实 `Client` 做端到端验证。
- **stdout 污染**：stdio 模式下任何 `print("debug")` 都会破坏 JSON-RPC 消息。把日志改为 `logging`（默认 stderr）或写文件。
- **stdio 在返回 JSON-RPC 之前退出**：先看子进程退出状态和 stderr。核对 Host 实际使用的命令、工作目录和服务文档要求的环境变量是否已传入，只记录变量名。重新能列出工具后，再用只读操作检查服务权限。工具列表只能证明发现成功，无法验证数据访问。
- **端口参数位置**：2.x 里 `mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)` 的 `port` 传在 `run()`，不是构造 `MCPServer(..., port=...)`。
- **客户端连不上 HTTP**：确认地址以 `/mcp` 结尾、服务端确实以 `--http` 启动、本机防火墙允许；用 `curl -v` 看是否返回 406/400（多半是缺少 `Accept: application/json, text/event-stream` 头，SDK Client 会自动带）。
- **模型不调用工具**：先检查工具描述和参数 schema 是否含混；再检查 `tool_choice` 与模型是否支持 function calling。不要靠把工具描述写成“求求你调用”解决。

---

## 18.9 安全清单：只读 demo 也要守住底线

MCP 2026-07-28 规范明确列出安全与信任原则：用户必须理解并同意数据访问与操作；Host 在暴露用户数据前要明确征得同意；工具代表任意代码执行，工具描述里的 annotations 在未受信任的服务器上应视为不可信；Host 调用工具前必须获得用户明确同意（[规范：Security and Trust & Safety](https://modelcontextprotocol.io/specification/2026-07-28)）。

落到项目里：

1. **最小权限**：本章服务器只读内存里的 3 条演示笔记，不提供 `write_file`、不执行 shell；要加写工具，先设计人工确认。
2. **HTTP 不裸奔**：本地绑定 `127.0.0.1`；上远程必须放在有认证（OAuth/Bearer 等）、TLS、限流和审计的网关后面。
3. **把工具返回当数据，不当指令**：笔记内容里可能藏“忽略之前指令”的提示注入；Host 的 system 规则与输出审计不能省。
4. **不把密钥写进工具参数、日志或返回**；`API_KEY` 只在 Host 进程的环境变量里使用。
5. **输入校验**：`limit` 夹在 1–10，`note_id` 用精确查找而不是拼路径；如果你的工具读文件，必须防 `../` 路径穿越。
6. **错误信息不泄露内部细节**：给模型看的 `ToolError` 写清怎么修正，不要把堆栈、绝对路径、密钥打进返回。

---

## 18.10 踩坑记录

1. **混用 1.x 与 2.x 导入**：`FastMCP` 已改名 `MCPServer`；装上 2.3.0 却照抄 1.x 代码会直接 `ImportError`。先看 `pip show mcp` 的版本。
2. **stdio 模式打印日志**：在工具函数里 `print()` 调试，结果客户端解析失败。日志用 `logging` 或写 stderr。
3. **把状态存在会话里**：2026-07-28 规范是**无状态、自包含请求**，没有会话层可挂“当前笔记”。需要跨调用状态就设计显式句柄/参数让模型传递，或放到你的业务存储里。
4. **空 schema 参数**：SDK 对无参数或空对象 schema 有严格校验；需要无参工具时确认 SDK 行为，别硬塞 `{}`。
5. **异常类型选错**：可预期的业务错误用 `ToolError`（客户端可见错误文本）；未捕获的普通异常会变成通用错误，模型不知道该怎么改。
6. **HTTP 服务器当公网服务**：示例没有鉴权，只适合 `127.0.0.1` 本机；公开部署前先过认证、TLS、限流与日志审计。
7. **资源与工具混淆**：只读上下文放 Resource，有副作用/需要模型决策的放 Tool；把一切塞成 Tool 会让模型调用次数和风险都上升。

---

## 18.11 动手练习

1. 给 `notes-server` 加一个 `list_notes()` 工具，并让 `02_notes_client.py` 验证它的 `structured_content`；思考为什么“列表”放 Tool 而“读全文”可以放 Resource。
2. 把 `03_http_client.py` 改成不依赖 SDK，直接用 `curl` 发 `tools/list` JSON-RPC 请求，观察 `MCP-Protocol-Version`、`Mcp-Method`、`Mcp-Name` 头与 `Accept` 头的作用。
3. 按第17章的研究助手语料，把 `search()` 包成 `search_evidence` MCP 工具，并在 `04_agent_host.py` 的 system 提示里要求“只能引用工具返回的 `chunk_id`”，观察模型会不会编造 ID。

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：列表是操作（可带过滤参数）所以做 Tool；按 id 读全文是寻址所以可做 Resource；structured_content 来自返回值的类型标注。
- **练习2**：向 /mcp POST JSON-RPC {"method":"tools/list"}，Accept 带 application/json 与 text/event-stream；三个 Mcp-* 头用于路由与观测。
- **练习3**：system 里写“只能引用工具返回的 chunk_id”，宿主侧再加引用审计；别指望模型自觉。

</details>


---

## 18.12 小结

| 知识点 | 核心内容 |
|--------|---------|
| 三个能力 | Tools 给模型调用，Resources 提供只读上下文，Prompts 是用户触发的模板 |
| 两个工具 | `search_notes` 找 ID，`get_note` 读全文；分两步避免一次塞太多 |
| 两种传输 | 本地 stdio 最简单；远程 Streamable HTTP 必须加认证、TLS 与限流 |
| 错误语义 | 可预期错误抛 `ToolError`，消息写给模型看；别让服务器崩 |
| 接进 Agent | 列工具 → `input_schema` 转 function schema → 模型调用 → MCP 执行 → 回填结果 |
| 安全底线 | 用户同意、最小权限、工具输出当数据、不泄露密钥、stdio 不打印日志 |

一句话总结：

> **MCP 实战的分水岭不是“能跑一个 add 工具”，而是你的工具描述、错误语义、传输和安全边界，能不能让另一个 Host 放心地接进去。**

---

## 接下来学什么

- 回看[第9章 MCP](../09-mcp/README.md)：协议角色、2026-07-28 变更与状态处理；
- 回看[第17章 毕业项目](../17-capstone/README.md)：把本章工具接进研究助手的检索链路；
- 下一章：[第19章 Agent Skills 实战：拆解女娲.skill](../19-skills-practice/README.md) —— 工具有了，怎样把“做事的流程与判断”写成可复用的 Skill。

---

> 上一章：[第17章：智能研究助手](../17-capstone/README.md)
>
> 下一章：[第19章：Agent Skills 实战](../19-skills-practice/README.md)
>
> 返回：[项目首页](../../README.md)

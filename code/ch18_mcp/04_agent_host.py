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

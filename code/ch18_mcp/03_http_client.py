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

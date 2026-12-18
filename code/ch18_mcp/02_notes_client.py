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

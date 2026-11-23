# client.py —— 用 MCP 客户端调用远程工具
import asyncio

from mcp import Client


async def main() -> None:
    # 传 URL 就是走 Streamable HTTP（生产部署用的传输方式）
    # async with 负责连接的建立和释放，不用手动管
    async with Client("http://localhost:8000/mcp") as client:
        # call_tool(工具名, 参数字典)
        result = await client.call_tool("add", {"a": 1, "b": 2})
        print(result.structured_content)  # {'result': 3}


asyncio.run(main())

# bridge.py —— MCP 工具 → OpenAI Function Calling 格式
import asyncio
import json
import os

from openai import OpenAI
from mcp import Client

llm = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-4o-mini")


async def run(user_question: str) -> str:
    async with Client("http://localhost:8000/mcp") as mcp_client:
        # 1) 从 MCP Server 拉取工具清单
        mcp_tools = await mcp_client.list_tools()

        # 2) 翻译成 LLM 认识的格式（这一步是唯一的胶水代码）
        llm_tools = [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description or "",
                    "parameters": t.inputSchema,
                },
            }
            for t in mcp_tools.tools
        ]

        messages = [{"role": "user", "content": user_question}]

        # 3) 熟悉的 ReAct 循环，和第4章一模一样
        for _ in range(10):
            resp = llm.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=llm_tools,
            )
            msg = resp.choices[0].message
            messages.append(msg)

            if not msg.tool_calls:
                return msg.content  # 没有工具调用 = 得出最终答案

            for call in msg.tool_calls:
                # 4) 唯一的区别：执行不再查本地映射表，而是转发给 MCP Server
                result = await mcp_client.call_tool(
                    call.function.name,
                    json.loads(call.function.arguments),
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": str(result.structured_content),
                    }
                )

        return "达到最大轮次，未能得出结论"


print(asyncio.run(run("1234 加 5678 等于多少？")))

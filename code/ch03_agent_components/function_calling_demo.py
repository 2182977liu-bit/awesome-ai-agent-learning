"""
Function Calling 基本流程演示
"""
import os
import json
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

# 第1步：定义工具（告诉 LLM 有什么工具可用）
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的当前天气",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，如：北京、上海",
                    }
                },
                "required": ["city"],
            },
        },
    }
]

# 第2步：用户提问
user_question = "北京天气怎么样？"

# 第3步：LLM 决定是否调用工具
response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "system", "content": "你是一个助手，可以查询天气。"},
        {"role": "user", "content": user_question},
    ],
    tools=tools,       # 传入工具定义
    tool_choice="auto", # 让 LLM 自己决定是否调用
)

# 第4步：检查 LLM 的决定
message = response.choices[0].message

if message.tool_calls:
    # LLM 想调用工具
    tool_call = message.tool_calls[0]
    print(f"LLM 要调用: {tool_call.function.name}")
    print(f"参数: {tool_call.function.arguments}")

    # 第5步：你的代码实际执行工具
    args = json.loads(tool_call.function.arguments)
    city = args["city"]
    result = f"{city}今天晴，25度"  # 模拟结果

    # 第6步：把结果返回给 LLM
    final_response = client.chat.completions.create(
        model=os.getenv("MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": "你是一个助手。"},
            {"role": "user", "content": user_question},
            message,  # LLM 之前要求调用工具的消息
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            },
        ],
    )
    print(f"最终回答: {final_response.choices[0].message.content}")
else:
    # LLM 直接回答，不需要工具
    print(f"回答: {message.content}")

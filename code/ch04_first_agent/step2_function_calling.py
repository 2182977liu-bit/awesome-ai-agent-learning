# step2_function_calling.py
"""
第二步：给 LLM 装上工具
演示 Function Calling 的基本用法
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ============================================
# 1. 定义工具（用 JSON Schema 描述）
# ============================================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，例如：北京、上海",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算数学表达式",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，例如：32 * 15",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]

# ============================================
# 2. 定义工具的实际执行逻辑
# ============================================
def get_weather(city: str) -> str:
    """模拟获取天气信息（实际项目中接入真实天气 API）"""
    # 这里用模拟数据，实际可以调用和风天气、OpenWeather 等 API
    weather_data = {
        "北京": {"temperature": 35, "weather": "晴天", "humidity": 40},
        "上海": {"temperature": 28, "weather": "多云", "humidity": 65},
        "广州": {"temperature": 32, "weather": "阵雨", "humidity": 80},
    }
    data = weather_data.get(city, {"temperature": 25, "weather": "未知", "humidity": 50})
    return f"{city}的天气：{data['weather']}，温度：{data['temperature']}度，湿度：{data['humidity']}%"


def calculate(expression: str) -> str:
    """计算数学表达式"""
    try:
        # 安全计算：只允许数字和基本运算符
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return "错误：表达式包含不允许的字符"
        result = eval(expression)
        return f"计算结果：{expression} = {result}"
    except Exception as e:
        return f"计算错误：{e}"


# 工具名称到函数的映射
tool_map = {
    "get_weather": get_weather,
    "calculate": calculate,
}

# ============================================
# 3. 发送请求，让 LLM 决定是否调用工具
# ============================================
user_message = "北京天气怎么样？"

response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {"role": "system", "content": "你是一个有用的助手，可以查询天气和进行数学计算。"},
        {"role": "user", "content": user_message},
    ],
    tools=tools,  # 把工具定义传给 LLM
    tool_choice="auto",  # 让 LLM 自己决定是否调用工具
)

# ============================================
# 4. 处理 LLM 的响应
# ============================================
message = response.choices[0].message

# 检查 LLM 是否想要调用工具
if message.tool_calls:
    print(f"用户：{user_message}")
    print(f"LLM 想调用工具：{message.tool_calls[0].function.name}\n")

    for tool_call in message.tool_calls:
        # 获取函数名和参数
        function_name = tool_call.function.name
        function_args = json.loads(tool_call.function.arguments)

        print(f"  函数名：{function_name}")
        print(f"  参数：{function_args}")

        # 执行函数
        result = tool_map[function_name](**function_args)
        print(f"  执行结果：{result}\n")

        # 把工具执行结果返回给 LLM，让它生成最终回答
        final_response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {"role": "system", "content": "你是一个有用的助手。"},
                {"role": "user", "content": user_message},
                message,  # LLM 之前要求调用工具的消息
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                },
            ],
        )
        print(f"最终回答：{final_response.choices[0].message.content}")
else:
    # LLM 没有调用工具，直接回答
    print(f"回答：{message.content}")

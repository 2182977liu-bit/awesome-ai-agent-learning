# step3_react_loop.py
"""
第三步：实现 ReAct 循环
这是 Agent 的核心！理解这个，你就理解了所有 Agent 框架的本质。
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
# 1. 定义工具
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
# 2. 工具执行函数
# ============================================
def get_weather(city: str) -> str:
    """获取天气信息（模拟数据）"""
    weather_data = {
        "北京": {"temperature": 35, "weather": "晴天", "humidity": 40},
        "上海": {"temperature": 28, "weather": "多云", "humidity": 65},
        "广州": {"temperature": 32, "weather": "阵雨", "humidity": 80},
    }
    data = weather_data.get(city, {"temperature": 25, "weather": "未知", "humidity": 50})
    return json.dumps(data, ensure_ascii=False)


def calculate(expression: str) -> str:
    """计算数学表达式"""
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": "表达式包含不允许的字符"})
        result = eval(expression)
        return json.dumps({"expression": expression, "result": result})
    except Exception as e:
        return json.dumps({"error": str(e)})


tool_map = {
    "get_weather": get_weather,
    "calculate": calculate,
}


# ============================================
# 3. ReAct 循环（核心逻辑）
# ============================================
def run_agent(user_message: str, max_rounds: int = 5) -> str:
    """
    运行 Agent 的 ReAct 循环

    参数：
        user_message: 用户的问题
        max_rounds: 最大循环轮数（防止死循环）

    返回：
        Agent 的最终回答
    """
    # 维护对话历史
    messages = [
        {
            "role": "system",
            "content": (
                "你是一个智能助手，可以查询天气和进行数学计算。\n"
                "请根据用户的问题，选择合适的工具来获取信息。\n"
                "如果需要多步操作，请一步步来。\n"
                "获取到足够信息后，给出最终回答。"
            ),
        },
        {"role": "user", "content": user_message},
    ]

    print(f"{'='*60}")
    print(f"用户：{user_message}")
    print(f"{'='*60}\n")

    # ReAct 循环
    for round_num in range(1, max_rounds + 1):
        print(f"--- 第 {round_num} 轮 ---")

        # 调用 LLM
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )

        message = response.choices[0].message

        # 情况1：LLM 没有调用工具 → 任务完成
        if not message.tool_calls:
            print(f"Agent 回答：{message.content}\n")
            return message.content

        # 情况2：LLM 想调用工具 → 执行工具并继续循环
        # 把 LLM 的消息加入历史
        messages.append(message)

        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"  思考：需要调用 {function_name}，参数：{function_args}")

            # 执行工具
            result = tool_map[function_name](**function_args)
            print(f"  观察：{result}")

            # 把工具结果加入历史
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

        print()  # 空行分隔

    return "达到最大循环轮数，Agent 未能完成任务。"


# ============================================
# 4. 运行测试
# ============================================
if __name__ == "__main__":
    # 测试1：简单问题（只需要一个工具）
    print("\n【测试1：简单问题】")
    run_agent("北京天气怎么样？")

    # 测试2：复杂问题（需要多个工具，多步推理）
    print("\n【测试2：复杂问题】")
    run_agent("北京天气怎么样？如果温度超过30度，帮我算一下32*15")

    # 测试3：不需要工具的问题
    print("\n【测试3：不需要工具】")
    run_agent("你好，你叫什么名字？")

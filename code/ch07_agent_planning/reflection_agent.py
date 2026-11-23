# reflection_agent.py
"""
带反思机制的 Agent
执行完任务后自我检查和纠错
作者：青松与桑叶
"""
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ==================== 工具定义 ====================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称"},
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
                    "expression": {"type": "string", "description": "数学表达式"},
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search",
            "description": "搜索互联网信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "搜索关键词"},
                },
                "required": ["query"],
            },
        },
    },
]


def get_weather(city: str) -> str:
    data = {
        "北京": {"temperature": 35, "weather": "晴天", "humidity": 40},
        "上海": {"temperature": 28, "weather": "多云", "humidity": 65},
        "广州": {"temperature": 32, "weather": "阵雨", "humidity": 80},
    }
    result = data.get(city, {"temperature": 25, "weather": "未知", "humidity": 50})
    return json.dumps(result, ensure_ascii=False)


def calculate(expression: str) -> str:
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": "不允许的字符"})
        return json.dumps({"result": eval(expression)})
    except Exception as e:
        return json.dumps({"error": str(e)})


def search(query: str) -> str:
    mock = {
        "Python": "Python 是一种高级编程语言，广泛用于 Web 开发、数据分析和 AI。",
        "JavaScript": "JavaScript 是一种脚本语言，主要用于 Web 前端开发。",
    }
    for key, value in mock.items():
        if key.lower() in query.lower():
            return value
    return f"关于 '{query}' 的搜索结果：暂无详细信息。"


TOOL_MAP = {
    "get_weather": get_weather,
    "calculate": calculate,
    "search": search,
}


# ==================== ReAct 执行 ====================

def react_execute(user_message: str, max_rounds: int = 5) -> str:
    """使用 ReAct 模式执行任务"""
    messages = [
        {
            "role": "system",
            "content": (
                "你是一个智能助手，可以查询天气、进行计算和搜索信息。\n"
                "请根据用户的问题，选择合适的工具来完成任务。"
            ),
        },
        {"role": "user", "content": user_message},
    ]

    for _ in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return msg.content

        messages.append(msg)
        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [工具] {name}({json.dumps(args, ensure_ascii=False)})")
            result = TOOL_MAP[name](**args)
            print(f"  [结果] {result}")
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "执行超时。"


# ==================== 反思机制 ====================

def reflect(user_message: str, initial_answer: str) -> dict:
    """
    让 LLM 反思自己的回答

    返回：
        {
            "is_correct": True/False,
            "issues": "发现的问题",
            "improved_answer": "改进后的回答"
        }
    """
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一个质量检查专家。请检查以下 Agent 的回答是否正确、完整。\n"
                    "检查要点：\n"
                    "1. 回答是否准确（数据、计算结果是否正确）\n"
                    "2. 回答是否完整（有没有遗漏用户的问题）\n"
                    "3. 逻辑是否合理\n"
                    "4. 是否存在事实错误\n\n"
                    "请用 JSON 格式返回：\n"
                    '{"is_correct": true/false, "issues": "问题描述（如果正确则为空）", '
                    '"improved_answer": "改进后的回答（如果正确则为原回答）"}\n'
                    "只返回 JSON，不要其他文字。"
                ),
            },
            {
                "role": "user",
                "content": (
                    f"用户问题：{user_message}\n\n"
                    f"Agent 的回答：{initial_answer}"
                ),
            },
        ],
        temperature=0.1,
    )

    content = response.choices[0].message.content.strip()
    try:
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(content)
    except json.JSONDecodeError:
        return {"is_correct": True, "issues": "", "improved_answer": initial_answer}


# ==================== 主流程 ====================

def run_with_reflection(user_message: str, max_reflections: int = 2):
    """
    带反思的 Agent 主流程

    参数：
        user_message: 用户的问题
        max_reflections: 最大反思次数（防止无限反思）
    """
    print(f"{'='*60}")
    print(f"用户：{user_message}")
    print(f"{'='*60}\n")

    # 第1步：正常执行
    print("【执行阶段】")
    answer = react_execute(user_message)
    print(f"\n初始回答：{answer}\n")

    # 第2步：反思
    for i in range(max_reflections):
        print(f"【反思阶段（第 {i+1} 次）】")
        reflection = reflect(user_message, answer)

        is_correct = reflection.get("is_correct", True)
        issues = reflection.get("issues", "")
        improved = reflection.get("improved_answer", answer)

        if is_correct:
            print(f"  检查结果：回答正确，无需修改。")
            break
        else:
            print(f"  发现问题：{issues}")
            print(f"  改进回答：{improved}")
            answer = improved
            print()

    print(f"\n{'='*60}")
    print(f"最终回答：{answer}")
    print(f"{'='*60}")
    return answer


# ==================== 交互入口 ====================
if __name__ == "__main__":
    print("Reflection Agent 已启动！输入 'quit' 退出\n")

    while True:
        user_input = input("你：").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("再见！")
            break
        if not user_input:
            continue
        run_with_reflection(user_input)
        print()

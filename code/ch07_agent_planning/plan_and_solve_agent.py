# plan_and_solve_agent.py
"""
Plan-and-Solve Agent
先制定计划，再按计划执行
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
            "name": "search",
            "description": "搜索互联网信息，适用于查找实时数据、最新资讯",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "搜索关键词"},
                },
                "required": ["query"],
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
]


def get_weather(city: str) -> str:
    data = {
        "北京": {"temperature": 35, "weather": "晴天", "humidity": 40},
        "上海": {"temperature": 28, "weather": "多云", "humidity": 65},
        "广州": {"temperature": 32, "weather": "阵雨", "humidity": 80},
    }
    result = data.get(city, {"temperature": 25, "weather": "未知", "humidity": 50})
    return json.dumps(result, ensure_ascii=False)


def search(query: str) -> str:
    # 模拟搜索结果
    mock_results = {
        "北京景点": "北京热门景点：故宫（门票60元）、长城（门票40元）、颐和园（门票30元）、天坛（门票15元）",
        "北京美食": "北京特色美食：烤鸭（人均150元）、炸酱面（人均30元）、豆汁焦圈（人均20元）",
        "北京住宿": "北京住宿推荐：经济型酒店200-300元/晚，快捷酒店150-200元/晚",
    }
    for key, value in mock_results.items():
        if key in query:
            return value
    return f"关于 '{query}' 的搜索结果：暂无详细信息。"


def calculate(expression: str) -> str:
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return "错误：不允许的字符"
        return str(eval(expression))
    except Exception as e:
        return f"错误：{e}"


TOOL_MAP = {
    "get_weather": get_weather,
    "search": search,
    "calculate": calculate,
}

# ==================== 计划制定 ====================

def make_plan(user_task: str) -> list[str]:
    """
    让 LLM 为用户任务制定执行计划

    返回：步骤列表，例如 ["步骤1：...", "步骤2：...", ...]
    """
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一个任务规划专家。用户会给你一个任务，"
                    "请把它分解成多个具体的执行步骤。\n"
                    "要求：\n"
                    "1. 每个步骤应该具体、可执行\n"
                    "2. 步骤之间有逻辑顺序\n"
                    "3. 标注哪些步骤需要使用工具（搜索、计算等）\n"
                    "4. 用 JSON 数组格式返回，每个元素是一个步骤描述\n"
                    "5. 不要超过 6 个步骤\n\n"
                    "只返回 JSON 数组，不要其他文字。"
                ),
            },
            {"role": "user", "content": user_task},
        ],
        temperature=0.3,
    )

    content = response.choices[0].message.content.strip()

    # 尝试解析 JSON
    try:
        # 去掉可能的 markdown 代码块标记
        if content.startswith("```"):
            content = content.split("\n", 1)[1]
            content = content.rsplit("```", 1)[0]
        plan = json.loads(content)
        if isinstance(plan, list):
            return plan
    except json.JSONDecodeError:
        pass

    # 如果 JSON 解析失败，按行分割
    lines = [l.strip().lstrip("0123456789.-) ") for l in content.split("\n") if l.strip()]
    return lines if lines else [content]


# ==================== 步骤执行 ====================

def execute_step(step: str) -> str:
    """
    执行单个步骤（使用 ReAct 模式）
    """
    messages = [
        {
            "role": "system",
            "content": (
                "你是一个任务执行助手。请完成以下步骤。\n"
                "如果需要信息，请使用搜索或计算工具。\n"
                "完成后给出简洁的结果摘要。"
            ),
        },
        {"role": "user", "content": f"请完成这个步骤：{step}"},
    ]

    for _ in range(3):  # 每个步骤最多3轮工具调用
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
            print(f"    [工具] {name}({json.dumps(args, ensure_ascii=False)})")

            result = TOOL_MAP[name](**args)
            print(f"    [结果] {result}")

            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "步骤执行超时。"


# ==================== 主流程 ====================

def run_plan_and_solve(user_task: str):
    """
    Plan-and-Solve 主流程
    """
    print(f"{'='*60}")
    print(f"用户任务：{user_task}")
    print(f"{'='*60}\n")

    # 第1步：制定计划
    print("【阶段1：制定计划】")
    plan = make_plan(user_task)
    print(f"执行计划（共 {len(plan)} 步）：")
    for i, step in enumerate(plan, 1):
        print(f"  步骤{i}：{step}")
    print()

    # 第2步：逐步执行
    print("【阶段2：执行计划】")
    results = []
    for i, step in enumerate(plan, 1):
        print(f"\n--- 执行步骤 {i}/{len(plan)}：{step} ---")
        result = execute_step(step)
        print(f"  结果：{result}")
        results.append(f"步骤{i}（{step}）：{result}")

    # 第3步：汇总
    print(f"\n【阶段3：汇总结果】")
    all_info = "\n".join(results)
    summary_response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一个任务汇总助手。用户有一个任务，Agent 已经按计划执行完毕。"
                    "请根据各步骤的执行结果，生成一份完整的最终回答。"
                    "回答应该条理清晰、信息完整。"
                ),
            },
            {"role": "user", "content": f"原始任务：{user_task}\n\n执行结果：\n{all_info}"},
        ],
    )
    final_answer = summary_response.choices[0].message.content
    print(f"\n最终回答：\n{final_answer}")
    return final_answer


# ==================== 交互入口 ====================
if __name__ == "__main__":
    print("Plan-and-Solve Agent 已启动！输入 'quit' 退出\n")

    while True:
        user_input = input("你：").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("再见！")
            break
        if not user_input:
            continue
        run_plan_and_solve(user_input)
        print("\n" + "="*60 + "\n")

# agent_with_long_memory.py
"""
带长期记忆的 ReAct Agent
使用文件存储跨会话的用户信息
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

# ==================== 长期记忆 ====================
MEMORY_FILE = "user_memory.json"


class LongTermMemory:
    """基于文件的长期记忆"""

    def __init__(self, filepath: str = MEMORY_FILE):
        self.filepath = filepath
        self.data = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.filepath):
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"user_info": {}, "history": []}

    def _save(self):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def save_info(self, key: str, value: str):
        self.data["user_info"][key] = value
        self._save()

    def get_context(self) -> str:
        """获取长期记忆上下文（拼接到 system prompt）"""
        if not self.data["user_info"]:
            return ""
        lines = [f"- {k}：{v}" for k, v in self.data["user_info"].items()]
        return "\n\n你已知关于用户的信息：\n" + "\n".join(lines)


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
            "name": "save_user_info",
            "description": "保存用户的个人信息到长期记忆中",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "信息类别，如：姓名、职业、城市"},
                    "value": {"type": "string", "description": "信息内容"},
                },
                "required": ["key", "value"],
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


def save_user_info(key: str, value: str) -> str:
    """保存用户信息到长期记忆"""
    long_memory.save_info(key, value)
    return f"已保存：{key} = {value}"


TOOL_MAP = {
    "get_weather": get_weather,
    "save_user_info": save_user_info,
}

# 全局长期记忆实例
long_memory = LongTermMemory()

# ==================== Agent 核心 ====================
def build_system_prompt() -> str:
    """构建系统提示词（包含长期记忆上下文）"""
    base = (
        "你是一个智能助手，可以查询天气。\n"
        "当用户告诉你关于他自己的信息时（如姓名、职业、喜好等），"
        "请主动使用 save_user_info 工具保存这些信息。\n"
        "在回答问题时，利用你已知的信息提供个性化的回复。"
    )
    memory_context = long_memory.get_context()
    return base + memory_context


def run_agent(messages: list, max_rounds: int = 5) -> str:
    """运行 Agent"""
    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            messages.append({"role": "assistant", "content": msg.content})
            return msg.content

        messages.append(msg)

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [调用工具] {name}({args})")

            result = TOOL_MAP[name](**args)
            print(f"  [工具结果] {result}")

            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "Agent 达到最大循环次数。"


# ==================== 交互入口 ====================
if __name__ == "__main__":
    print("Agent 已启动（带长期记忆）！输入 'quit' 退出\n")

    while True:
        user_input = input("你：").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("再见！")
            break
        if not user_input:
            continue

        messages = [
            {"role": "system", "content": build_system_prompt()},
            {"role": "user", "content": user_input},
        ]

        print()
        answer = run_agent(messages)
        print(f"\nAgent：{answer}\n")

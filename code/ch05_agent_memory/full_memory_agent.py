# full_memory_agent.py
"""
完整的带记忆 Agent —— 整合短期记忆 + 长期记忆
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

# ==================== 长期记忆（文件存储） ====================
MEMORY_FILE = "user_memory.json"


class LongTermMemory:
    """基于文件的长期记忆管理"""

    def __init__(self, filepath: str = MEMORY_FILE):
        self.filepath = filepath
        self.data = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.filepath):
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"user_info": {}}

    def _save(self):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def save_info(self, key: str, value: str):
        self.data["user_info"][key] = value
        self._save()

    def get_context(self) -> str:
        if not self.data["user_info"]:
            return ""
        lines = [f"- {k}：{v}" for k, v in self.data["user_info"].items()]
        return "\n\n你已知关于用户的信息（来自长期记忆）：\n" + "\n".join(lines)


# ==================== 短期记忆（消息列表） ====================
class ShortTermMemory:
    """对话短期记忆管理"""

    def __init__(self, system_prompt: str, max_messages: int = 30):
        self.messages = [{"role": "system", "content": system_prompt}]
        self.max_messages = max_messages

    def add(self, message: dict):
        self.messages.append(message)
        self._trim()

    def get(self) -> list:
        return self.messages

    def clear(self):
        self.messages = [self.messages[0]]

    def _trim(self):
        if len(self.messages) > self.max_messages:
            self.messages = [self.messages[0]] + self.messages[-(self.max_messages - 1):]


# ==================== 工具 ====================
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
            "name": "save_user_info",
            "description": "保存用户的个人信息到长期记忆",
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


def calculate(expression: str) -> str:
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": "不允许的字符"})
        return json.dumps({"result": eval(expression)})
    except Exception as e:
        return json.dumps({"error": str(e)})


def save_user_info(key: str, value: str) -> str:
    long_memory.save_info(key, value)
    return f"已保存到长期记忆：{key} = {value}"


TOOL_MAP = {
    "get_weather": get_weather,
    "calculate": calculate,
    "save_user_info": save_user_info,
}

# ==================== 初始化 ====================
long_memory = LongTermMemory()

SYSTEM_PROMPT = (
    "你是一个智能助手，可以查询天气和进行数学计算。\n"
    "当用户告诉你关于他自己的信息时（姓名、职业、喜好等），"
    "请主动使用 save_user_info 工具保存。\n"
    "利用已知信息提供个性化回复。"
)


def run_agent(short_memory: ShortTermMemory, max_rounds: int = 5) -> str:
    """运行 Agent"""
    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=short_memory.get(),
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            short_memory.add({"role": "assistant", "content": msg.content})
            return msg.content

        short_memory.add(msg)
        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [调用工具] {name}({args})")
            result = TOOL_MAP[name](**args)
            print(f"  [工具结果] {result}")
            short_memory.add({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "Agent 达到最大循环次数。"


# ==================== 交互入口 ====================
if __name__ == "__main__":
    # 构建包含长期记忆的 system prompt
    full_prompt = SYSTEM_PROMPT + long_memory.get_context()
    short_memory = ShortTermMemory(full_prompt)

    print("Agent 已启动（短期记忆 + 长期记忆）！")
    print("输入 'quit' 退出，'clear' 清空短期记忆\n")

    while True:
        user_input = input("你：").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("再见！")
            break
        if user_input.lower() == "clear":
            short_memory.clear()
            print("短期记忆已清空（长期记忆仍在）\n")
            continue
        if not user_input:
            continue

        short_memory.add({"role": "user", "content": user_input})
        print()
        answer = run_agent(short_memory)
        print(f"\nAgent：{answer}\n")

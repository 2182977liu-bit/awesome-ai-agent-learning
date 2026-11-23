# agent_with_short_memory.py
"""
带短期记忆的 ReAct Agent
在第4章基础上添加消息历史管理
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
]

# ==================== 工具实现 ====================
def get_weather(city: str) -> str:
    """获取天气（模拟数据）"""
    data = {
        "北京": {"temperature": 35, "weather": "晴天", "humidity": 40},
        "上海": {"temperature": 28, "weather": "多云", "humidity": 65},
        "广州": {"temperature": 32, "weather": "阵雨", "humidity": 80},
    }
    result = data.get(city, {"temperature": 25, "weather": "未知", "humidity": 50})
    return json.dumps(result, ensure_ascii=False)


def calculate(expression: str) -> str:
    """安全计算数学表达式"""
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": "不允许的字符"})
        return json.dumps({"result": eval(expression)})
    except Exception as e:
        return json.dumps({"error": str(e)})


TOOL_MAP = {"get_weather": get_weather, "calculate": calculate}

# ==================== 记忆管理 ====================
class ConversationMemory:
    """
    对话记忆管理器
    负责维护消息列表，处理上下文窗口限制
    """

    def __init__(self, system_prompt: str, max_messages: int = 30):
        """
        初始化记忆

        参数：
            system_prompt: 系统提示词
            max_messages: 最大消息数量（防止超出上下文窗口）
        """
        self.messages = [{"role": "system", "content": system_prompt}]
        self.max_messages = max_messages

    def add_user_message(self, content: str):
        """添加用户消息"""
        self.messages.append({"role": "user", "content": content})
        self._trim()

    def add_assistant_message(self, content: str):
        """添加助手消息"""
        self.messages.append({"role": "assistant", "content": content})
        self._trim()

    def add_tool_message(self, tool_call_id: str, content: str):
        """添加工具返回消息"""
        self.messages.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": content,
        })
        self._trim()

    def add_assistant_tool_calls(self, message):
        """
        添加包含 tool_calls 的助手消息
        （需要把整个 message 对象存起来，因为里面有 tool_call_id）
        """
        self.messages.append(message)
        self._trim()

    def get_messages(self) -> list:
        """获取当前所有消息"""
        return self.messages

    def _trim(self):
        """裁剪消息列表，保留 system 消息 + 最近的消息"""
        if len(self.messages) > self.max_messages:
            self.messages = [self.messages[0]] + self.messages[-(self.max_messages - 1):]

    def clear(self):
        """清空对话历史（保留 system 消息）"""
        self.messages = [self.messages[0]]


# ==================== Agent 核心 ====================
SYSTEM_PROMPT = (
    "你是一个智能助手，可以查询天气和进行数学计算。\n"
    "请根据用户的问题，合理选择工具，一步步解决问题。\n"
    "获取到足够信息后，用自然语言给出最终回答。\n"
    "重要：请记住用户在对话中提到的个人信息。"
)


def run_agent(memory: ConversationMemory, max_rounds: int = 5) -> str:
    """
    运行 Agent（带记忆版本）

    参数：
        memory: 对话记忆管理器
        max_rounds: 最大循环轮数
    """
    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=memory.get_messages(),
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        # 情况1：LLM 没有调用工具 → 任务完成
        if not msg.tool_calls:
            memory.add_assistant_message(msg.content)
            return msg.content

        # 情况2：LLM 想调用工具
        memory.add_assistant_tool_calls(msg)

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [调用工具] {name}({args})")

            result = TOOL_MAP[name](**args)
            print(f"  [工具结果] {result}")

            memory.add_tool_message(tc.id, result)

    return "Agent 达到最大循环次数，未能完成任务。"


# ==================== 交互入口 ====================
if __name__ == "__main__":
    memory = ConversationMemory(SYSTEM_PROMPT)
    print("Agent 已启动（带短期记忆）！输入 'quit' 退出，'clear' 清空记忆\n")

    while True:
        user_input = input("你：").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("再见！")
            break
        if user_input.lower() == "clear":
            memory.clear()
            print("记忆已清空！\n")
            continue
        if not user_input:
            continue

        memory.add_user_message(user_input)
        print()
        answer = run_agent(memory)
        print(f"\nAgent：{answer}\n")

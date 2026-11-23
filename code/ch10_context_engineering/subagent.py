# subagent.py —— 子代理隔离
import os

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-4o-mini")

# 子代理的系统提示：最重要的是"输出形状"的硬约束
WORKER_SYSTEM = """你是一个只读研究助手。工作到能回答问题为止，然后停下。

严格按以下格式回复：
FINDINGS:
- 每条发现一行，附上来源文件或命令
UNCERTAIN:
- 无法确认的事项

硬性限制：
- 全文不超过 400 字
- 禁止粘贴文件原文
- 禁止反问，缺信息就写进 UNCERTAIN
"""


def run_subagent(task_spec: str, tools: list, tool_executor, max_turns: int = 12) -> str:
    """
    在独立上下文里跑一个子任务，只把结论带回主代理。

    注意 messages 是函数内的局部变量 —— 这就是"隔离"的物理实现。
    主代理的消息列表完全不受影响。
    """
    messages = [{"role": "user", "content": task_spec}]   # 全新上下文

    for _ in range(max_turns):
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": WORKER_SYSTEM}] + messages,
            tools=tools,
        )
        msg = resp.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            return msg.content   # 只返回这段浓缩结论

        for call in msg.tool_calls:
            result = tool_executor(call.function.name, call.function.arguments)
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": str(result)}
            )

    return "UNCERTAIN: 子代理达到轮次上限，未能得出确定结论"

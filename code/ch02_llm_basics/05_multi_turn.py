"""
示例：多轮对话
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

# 维护一个消息列表，保存完整的对话历史
messages = [
    {"role": "system", "content": "你是一个编程导师，擅长用简单的语言解释技术概念。"},
]

# 第一轮对话
messages.append({"role": "user", "content": "什么是函数？"})
response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=messages,
)
assistant_reply = response.choices[0].message.content
print(f"AI: {assistant_reply}\n")

# 把 AI 的回复也加入消息列表（重要！）
messages.append({"role": "assistant", "content": assistant_reply})

# 第二轮对话 —— AI 能记住之前讨论的内容
messages.append({"role": "user", "content": "能给我举一个生活中的例子吗？"})
response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=messages,
)
print(f"AI: {response.choices[0].message.content}")

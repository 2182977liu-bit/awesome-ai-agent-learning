"""
示例：通过 System Prompt 设定角色
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

# 没有角色设定的回答
response_normal = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "user", "content": "Python 和 JavaScript 有什么区别？"},
    ],
)
print("【普通回答】")
print(response_normal.choices[0].message.content)
print()

# 有角色设定的回答 —— 设定为资深后端工程师
response_expert = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {
            "role": "system",
            "content": "你是一位有20年经验的资深软件架构师。"
                       "回答时请从技术架构的角度分析，"
                       "使用专业但易懂的语言，并给出实际建议。",
        },
        {"role": "user", "content": "Python 和 JavaScript 有什么区别？"},
    ],
)
print("【专家回答】")
print(response_expert.choices[0].message.content)

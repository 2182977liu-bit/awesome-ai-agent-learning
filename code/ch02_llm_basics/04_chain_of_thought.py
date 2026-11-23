"""
示例：思维链（Chain of Thought）
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

question = (
    "一个商店打8折促销，某商品原价250元。小明有该商店的会员卡，"
    "可以额外享受折上9折。请问小明买这件商品需要付多少钱？"
)

# 不使用思维链 —— 直接回答
response_direct = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "user", "content": question + "\n请直接给出答案。"},
    ],
)
print("【直接回答】")
print(response_direct.choices[0].message.content)
print()

# 使用思维链 —— 一步一步推理
response_cot = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {
            "role": "user",
            "content": question + "\n请一步一步地思考，展示计算过程。",
        },
    ],
)
print("【思维链回答】")
print(response_cot.choices[0].message.content)

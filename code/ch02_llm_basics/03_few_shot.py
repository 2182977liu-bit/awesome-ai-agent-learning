"""
示例：少样本提示（Few-shot）
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {
            "role": "system",
            "content": "你是一个情感分析助手。请判断用户评论的情感倾向，"
                       "只回复「正面」或「负面」。",
        },
        # 提供几个示例（Few-shot）
        {"role": "user", "content": "这个产品太好用了，强烈推荐！"},
        {"role": "assistant", "content": "正面"},
        {"role": "user", "content": "质量很差，退货了，再也不买。"},
        {"role": "assistant", "content": "负面"},
        {"role": "user", "content": "还行吧，中规中矩。"},
        {"role": "assistant", "content": "正面"},
        # 现在让 LLM 判断一条新的评论
        {"role": "user", "content": "包装破损，客服态度也不好，差评！"},
    ],
)

print(response.choices[0].message.content)
# 预期输出：负面

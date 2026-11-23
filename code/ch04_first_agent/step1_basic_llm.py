# step1_basic_llm.py
"""
第一步：最基础的 LLM 调用
这是构建 Agent 的地基，务必理解每一行
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

# 创建 OpenAI 客户端（兼容任何 OpenAI 格式的 API）
client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# 调用 LLM
response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {"role": "system", "content": "你是一个有用的助手。"},
        {"role": "user", "content": "你好，请用一句话介绍你自己。"},
    ],
)

# 打印回复
print(response.choices[0].message.content)

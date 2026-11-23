"""
第2章示例：调用 LLM API
支持 OpenAI / DeepSeek / 通义千问 等兼容接口
"""
import os
from openai import OpenAI

# ============================================================
# 第一步：配置 API 客户端
# ============================================================
# 从环境变量读取配置，如果没有设置则使用默认值
# 你可以通过以下方式设置环境变量：
#   方式1（临时）：export API_KEY="your-api-key"
#   方式2（代码中）：直接替换下面的默认值
client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),       # 替换为你的 API Key
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),  # API 地址
)

# ============================================================
# 第二步：构建对话消息
# ============================================================
# messages 是一个列表，每个元素是一个字典，包含 role 和 content
# role 有三种：
#   - "system"：系统提示，设定 AI 的角色和行为规则
#   - "user"：用户的消息
#   - "assistant"：AI 的回复（用于多轮对话时提供上下文）
messages = [
    {"role": "system", "content": "你是一个有帮助的AI助手。"},
    {"role": "user", "content": "什么是AI Agent？用一句话解释。"},
]

# ============================================================
# 第三步：调用 LLM
# ============================================================
response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),  # 模型名称
    messages=messages,                          # 对话消息列表
    temperature=0.7,                            # 创造性程度（0-2，越高越有创意）
)

# ============================================================
# 第四步：获取并打印结果
# ============================================================
# response.choices 是一个列表，每个元素代表一个可能的回复
# 我们通常只取第一个（choices[0]）
answer = response.choices[0].message.content
print(answer)

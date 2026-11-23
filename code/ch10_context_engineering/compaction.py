# compaction.py —— 上下文压缩
import os

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-4o-mini")

# 压缩提示词：注意它是"替换"默认总结逻辑，不是补充
COMPACT_PROMPT = """请把下面这段 Agent 工作轨迹压缩成一份交接摘要。
下一个 Agent 将只读到这份摘要，然后继续工作，所以摘要必须能独立支撑后续决策。

必须保留：
1. 用户的原始目标，以及所有明确约束（例如"不要修改某文件"）
2. 已经做出的架构决策，以及做这个决策的理由
3. 已完成的工作清单（具体到文件名 / 函数名）
4. 未解决的问题、已知 bug、待办事项
5. 关键的量化事实（数字、路径、ID、版本号），必须逐字保留

必须丢弃：
1. 工具的原始输出（文件全文、长列表、日志）
2. 已经被推翻的中间设想
3. 寒暄和重复表述

输出格式：
## 目标与约束
## 已完成
## 关键决策
## 待办与风险
## 关键事实
"""


def compact(messages: list, keep_recent: int = 6) -> list:
    """
    压缩历史，保留最近 keep_recent 条消息的原文。

    保留最近几条的原因：模型往往正在一个多步动作中间，
    把最后几步也压掉会让它"断片"。
    """
    if len(messages) <= keep_recent + 2:
        return messages  # 太短，不值得压缩

    system_msgs = [m for m in messages if m.get("role") == "system"]
    history = [m for m in messages if m.get("role") != "system"][:-keep_recent]
    recent = [m for m in messages if m.get("role") != "system"][-keep_recent:]

    # 把历史铺平成纯文本交给模型总结
    transcript = "\n".join(
        f"[{m.get('role')}] {str(m.get('content') or '')[:4000]}" for m in history
    )

    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": COMPACT_PROMPT},
            {"role": "user", "content": transcript},
        ],
    )
    summary = resp.choices[0].message.content

    # 用一条 user 消息承载摘要，避免污染 system 角色
    return system_msgs + [
        {"role": "user", "content": f"【前序工作交接摘要】\n{summary}\n\n请在此基础上继续。"}
    ] + recent

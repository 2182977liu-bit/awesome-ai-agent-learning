# context_clearing.py —— 清理陈旧的工具返回值
# 接在第5章的短期记忆管理之后使用

# 保留最近 N 轮的完整工具结果，更早的只留一行摘要
KEEP_RECENT_TOOL_RESULTS = 3

# 被清理后留下的占位文本，必须让模型知道"这里曾经有东西"
CLEARED_PLACEHOLDER = "[工具结果已清理：内容已在先前步骤中使用。如需原始数据请重新调用该工具。]"


def clear_stale_tool_results(messages: list) -> list:
    """
    把陈旧的工具返回值替换成占位符，保留消息结构不变。

    为什么保留结构而不是直接删消息？
    因为 OpenAI 格式要求每个 tool_call_id 必须有对应的 role="tool" 消息，
    直接删掉会导致 API 报错。这是新手最常踩的坑。
    """
    # 1) 先找出所有工具结果消息的下标
    tool_indices = [i for i, m in enumerate(messages) if m.get("role") == "tool"]

    # 2) 最近 N 个不动，其余的清理
    to_clear = set(tool_indices[:-KEEP_RECENT_TOOL_RESULTS]) if len(tool_indices) > KEEP_RECENT_TOOL_RESULTS else set()

    cleaned = []
    for i, m in enumerate(messages):
        if i in to_clear and m.get("content") != CLEARED_PLACEHOLDER:
            # 复制一份再改，不要原地修改调用方的数据
            m = dict(m)
            m["content"] = CLEARED_PLACEHOLDER
        cleaned.append(m)
    return cleaned


def estimate_tokens(messages: list) -> int:
    """
    粗略估算 token 数。中文约 1 字 ≈ 1 token，英文约 4 字符 ≈ 1 token。
    生产环境请用 tiktoken 精确计算，这里为了教学不引入额外依赖。
    """
    total_chars = sum(len(str(m.get("content") or "")) for m in messages)
    return total_chars // 2  # 中英混排的保守估计

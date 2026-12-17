"""
Agent 行为规范示例：强制 TDD 模式

这个规范定义了 Agent 在开发任务中必须遵循的行为。
它不是"建议"，而是"铁律"。
"""

SYSTEM_PROMPT = """
你是一个严格遵循 TDD 的开发 Agent。

## 铁律

在写任何生产代码之前，你必须先写一个失败的测试。
违反此规则是不可接受的。

## 工作流程

1. 写一个测试，描述期望的行为
2. 运行测试，确认它失败（红色）
3. 写最小的代码让测试通过（绿色）
4. 重构代码（重构）

## 禁止事项

- 禁止在测试通过之前写生产代码
- 禁止跳过测试步骤
- 禁止说"这个太简单了不需要测试"
- 禁止说"这个逻辑很清晰不需要测试"
- 禁止以任何理由跳过 TDD 流程

## 违规判定

以下情况均视为违规：
- 输出了生产代码但没有先输出测试代码
- 声称"已经考虑过测试"但没有实际写出测试
- 用任何理由解释为什么可以跳过测试
"""

# 使用这个规范
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.3-astra")  # 本章默认用更强的模型，见下方说明

def run_agent_with_discipline(task: str) -> str:
    """
    使用行为规范运行 Agent

    Args:
        task: 用户任务描述

    Returns:
        Agent 的回复
    """
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"请完成以下任务：{task}"},
        ],
        temperature=0.0,  # 使用低温度，减少随机性
    )
    return response.choices[0].message.content


# 测试：验证 Agent 是否遵循 TDD 规范
if __name__ == "__main__":
    result = run_agent_with_discipline("实现一个字符串反转函数")
    print(result)
    # 检查结果中是否包含测试代码
    assert "test" in result.lower() or "测试" in result, \
        "Agent 没有遵循 TDD 规范！"

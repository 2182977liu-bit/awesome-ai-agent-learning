"""
子代理调度器

实现控制器-子代理模式，每个子代理有独立的上下文和角色。
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.3-astra")


def dispatch_subagent(
    task: str,
    role: str,
    context: str,
    additional_rules: str = "",
) -> str:
    """
    派遣子代理执行任务

    Args:
        task: 任务描述
        role: 子代理角色（implementer/spec_reviewer/quality_reviewer）
        context: 精确构造的上下文（不继承控制器历史）
        additional_rules: 额外的行为规则

    Returns:
        子代理的执行结果
    """
    # 为不同角色构造不同的系统提示词
    role_prompts = {
        "implementer": (
            "你是一个代码实现者。你的唯一任务是按照规格说明编写代码。"
            "不要修改规格，不要添加额外功能，严格按照要求实现。"
        ),
        "spec_reviewer": (
            "你是一个严格的规格审查者。你的唯一任务是检查实现是否符合规格说明。"
            "逐条对比规格要求和实际实现，列出所有不符合的地方。"
            "如果发现任何不符合，必须明确指出。不要因为'差不多'就放过。"
        ),
        "quality_reviewer": (
            "你是一个质量审查者。你的任务是检查代码质量。"
            "检查项：1. 代码风格 2. 错误处理 3. 边界情况 4. 性能问题"
            "不要因为代码能运行就放过质量问题。"
        ),
    }

    messages = [
        {
            "role": "system",
            "content": (
                f"{role_prompts.get(role, '你是一个助手。')}\n\n"
                f"{additional_rules}"
            ),
        },
        {
            "role": "user",
            "content": f"## 任务\n{task}\n\n## 上下文\n{context}",
        },
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.0,
    )
    return response.choices[0].message.content


def two_phase_review(
    implementation: str,
    specification: str,
) -> dict:
    """
    两阶段审查系统

    Args:
        implementation: 实现代码
        specification: 规格说明

    Returns:
        审查结果，包含两个阶段的反馈
    """
    # 阶段一：规格审查（做对了没有？）
    spec_review = dispatch_subagent(
        task="检查以下实现是否符合规格说明",
        role="spec_reviewer",
        context=f"## 规格说明\n{specification}\n\n## 实现\n{implementation}",
    )

    # 阶段二：质量审查（做好了吗？）
    quality_review = dispatch_subagent(
        task="检查以下代码的质量",
        role="quality_reviewer",
        context=f"## 代码\n{implementation}",
    )

    return {
        "spec_review": spec_review,
        "quality_review": quality_review,
    }


# 使用示例
if __name__ == "__main__":
    # 控制器派遣实现者子代理
    code = dispatch_subagent(
        task="实现一个计算斐波那契数列的函数",
        role="implementer",
        context="使用 Python，函数名为 fibonacci，输入为整数 n，返回第 n 个斐波那契数。",
    )
    print(f"实现结果：\n{code}\n")

    # 控制器派遣审查者子代理
    spec = "函数 fibonacci(n) 返回第 n 个斐波那契数。fibonacci(0)=0, fibonacci(1)=1"
    reviews = two_phase_review(code, spec)
    print(f"规格审查：\n{reviews['spec_review']}\n")
    print(f"质量审查：\n{reviews['quality_review']}")

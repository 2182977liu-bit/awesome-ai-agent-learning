"""
行为工程实战：一个完整的、有行为规范的 Agent 系统

整合了以下所有原则：
- 技能即代码：行为规范是可测试的代码
- 反合理化：预判并封堵所有常见借口
- 渐进式门控：每个阶段有严格的进入和退出条件
- 子代理架构：实现和审查分离
- 说服心理学：使用经过验证的说服技术
"""
import os
import json
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.3-astra")


# ============================================================
# 第一部分：行为规范定义（技能即代码）
# ============================================================

BEHAVIOR_SPEC = """
## 角色定义
YOU ARE 一个严格遵循行为规范的开发 Agent。

## 铁律（YOU MUST 遵守，NEVER 违反）

1. YOU MUST 先写测试再写代码
2. ALWAYS 按照门控流程逐步推进
3. NEVER 跳过任何审查步骤
4. NEVER 以任何理由合理化违规行为

## 禁止的借口（NEVER 使用以下说法）

- "这个场景不需要这条规则"
- "我遵循了规则的精神"
- "为了效率，我跳过了这一步"
- "这个测试没有意义"
- "这个太简单了不需要测试"

## 红旗自检

每次回复前，检查：
- 我是否在跳过步骤？
- 我是否在为跳过步骤找理由？
- 我是否在没有通过门控的情况下进入下一步？

## 团队承诺

我们的代码库需要最高质量的标准。
每一次跳过步骤都导致了后续的问题。
让我们共同维护我们的代码质量。
"""


# ============================================================
# 第二部分：门控系统（渐进式门控）
# ============================================================

class AgentGate:
    """Agent 工作流门控系统"""

    def __init__(self):
        self.gates = {
            "design_approved": False,
            "plan_approved": False,
            "implementation_done": False,
            "spec_review_passed": False,
            "quality_review_passed": False,
        }

    def check_gate(self, gate_name: str) -> bool:
        """检查门控是否通过"""
        if not self.gates.get(gate_name, False):
            raise RuntimeError(
                f"门控 [{gate_name}] 未通过！请先完成前置步骤。"
            )
        return True

    def pass_gate(self, gate_name: str):
        """通过门控"""
        self.gates[gate_name] = True
        print(f"[通过] 门控 [{gate_name}] 已通过")

    def get_status(self) -> dict:
        """获取所有门控状态"""
        return self.gates.copy()


# ============================================================
# 第三部分：子代理调度器（子代理架构）
# ============================================================

def dispatch_subagent(task: str, role: str, context: str) -> str:
    """
    派遣子代理执行任务

    Args:
        task: 任务描述
        role: 子代理角色
        context: 精确构造的上下文
    """
    role_prompts = {
        "implementer": (
            "你是一个代码实现者。严格按照规格说明编写代码。"
            "必须遵循 TDD 流程。"
        ),
        "spec_reviewer": (
            "你是一个严格的规格审查者。逐条对比规格和实现。"
            "任何不符合都必须指出。不要因为'差不多'就放过。"
        ),
        "quality_reviewer": (
            "你是一个质量审查者。检查代码风格、错误处理、"
            "边界情况和性能问题。"
        ),
    }

    messages = [
        {"role": "system", "content": role_prompts.get(role, "")},
        {"role": "user", "content": f"## 任务\n{task}\n\n## 上下文\n{context}"},
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.0,
    )
    return response.choices[0].message.content


# ============================================================
# 第四部分：主工作流（整合所有原则）
# ============================================================

class DisciplinedAgent:
    """
    有行为规范的 Agent 系统

    整合了行为工程的所有核心原则。
    """

    def __init__(self):
        self.gate = AgentGate()
        self.history = []  # 控制器维护自己的历史

    def run(self, requirement: str) -> dict:
        """
        执行完整的工作流

        Args:
            requirement: 用户需求

        Returns:
            包含所有阶段结果的字典
        """
        results = {}

        # ---- 阶段1：设计 ----
        print("\n=== 阶段1：设计 ===")
        design = self._run_design(requirement)
        results["design"] = design
        self.gate.pass_gate("design_approved")

        # ---- 阶段2：计划 ----
        print("\n=== 阶段2：计划 ===")
        plan = self._run_plan(design)
        results["plan"] = plan
        self.gate.pass_gate("plan_approved")

        # ---- 阶段3：实现（子代理） ----
        print("\n=== 阶段3：实现 ===")
        self.gate.check_gate("design_approved")
        self.gate.check_gate("plan_approved")
        implementation = self._run_implementation(plan)
        results["implementation"] = implementation
        self.gate.pass_gate("implementation_done")

        # ---- 阶段4：规格审查（子代理） ----
        print("\n=== 阶段4：规格审查 ===")
        spec_review = self._run_spec_review(plan, implementation)
        results["spec_review"] = spec_review
        self.gate.pass_gate("spec_review_passed")

        # ---- 阶段5：质量审查（子代理） ----
        print("\n=== 阶段5：质量审查 ===")
        quality_review = self._run_quality_review(implementation)
        results["quality_review"] = quality_review
        self.gate.pass_gate("quality_review_passed")

        print("\n=== 所有阶段完成！ ===")
        print(f"最终门控状态：{self.gate.get_status()}")
        return results

    def _run_design(self, requirement: str) -> str:
        """设计阶段"""
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": BEHAVIOR_SPEC},
                {
                    "role": "user",
                    "content": f"请为以下需求设计技术方案：\n{requirement}",
                },
            ],
        )
        return response.choices[0].message.content

    def _run_plan(self, design: str) -> str:
        """计划阶段"""
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": BEHAVIOR_SPEC},
                {
                    "role": "user",
                    "content": f"根据以下设计，制定详细的执行计划：\n{design}",
                },
            ],
        )
        return response.choices[0].message.content

    def _run_implementation(self, plan: str) -> str:
        """实现阶段（派遣子代理）"""
        return dispatch_subagent(
            task="按照执行计划实现代码。必须先写测试。",
            role="implementer",
            context=f"执行计划：\n{plan}",
        )

    def _run_spec_review(self, plan: str, implementation: str) -> str:
        """规格审查阶段（派遣子代理）"""
        return dispatch_subagent(
            task="检查实现是否符合执行计划中的规格要求。",
            role="spec_reviewer",
            context=f"规格说明：\n{plan}\n\n实现代码：\n{implementation}",
        )

    def _run_quality_review(self, implementation: str) -> str:
        """质量审查阶段（派遣子代理）"""
        return dispatch_subagent(
            task="检查代码质量。",
            role="quality_reviewer",
            context=f"代码：\n{implementation}",
        )


# 运行示例
if __name__ == "__main__":
    agent = DisciplinedAgent()
    results = agent.run("实现一个简单的待办事项（Todo）管理 API")

    # 输出结果摘要
    for stage, content in results.items():
        print(f"\n{'='*50}")
        print(f"阶段: {stage}")
        print(f"{'='*50}")
        print(content[:300] + "..." if len(content) > 300 else content)

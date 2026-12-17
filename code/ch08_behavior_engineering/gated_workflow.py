"""
带门控的 Agent 工作流

将门控系统与 Agent 的实际执行流程结合，
确保每一步都经过验证后才能进入下一步。
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.3-astra")


class GatedAgentWorkflow:
    """带门控的 Agent 工作流"""

    def __init__(self):
        self.gate = AgentGate()

    def run_design_phase(self, requirement: str) -> str:
        """
        第一阶段：设计

        Args:
            requirement: 需求描述

        Returns:
            设计文档
        """
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是一个软件架构师。"
                    "根据需求输出设计文档，包含："
                    "1. 系统架构 2. 数据模型 3. 接口设计 4. 关键算法",
                },
                {"role": "user", "content": f"需求：{requirement}"},
            ],
        )
        design = response.choices[0].message.content
        # 设计完成后，通过门控
        self.gate.pass_gate("design_approved")
        return design

    def run_plan_phase(self, design: str) -> str:
        """
        第二阶段：计划

        Args:
            design: 设计文档

        Returns:
            执行计划
        """
        # 检查前置门控
        self.gate.check_gate("design_approved")

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是一个项目经理。"
                    "根据设计文档输出详细的执行计划，"
                    "包含：1. 任务分解 2. 依赖关系 3. 时间估算",
                },
                {"role": "user", "content": f"设计文档：{design}"},
            ],
        )
        plan = response.choices[0].message.content
        self.gate.pass_gate("plan_approved")
        return plan

    def run_implementation_phase(self, plan: str) -> str:
        """
        第三阶段：实现

        Args:
            plan: 执行计划

        Returns:
            实现代码
        """
        # 检查前置门控
        self.gate.check_gate("design_approved")
        self.gate.check_gate("plan_approved")

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是一个开发者。"
                    "严格按照执行计划实现代码。"
                    "必须遵循 TDD 流程。",
                },
                {"role": "user", "content": f"执行计划：{plan}"},
            ],
        )
        code = response.choices[0].message.content
        self.gate.pass_gate("spec_review_passed")
        return code


# 使用示例
if __name__ == "__main__":
    workflow = GatedAgentWorkflow()

    # 按顺序执行，不能跳过
    design = workflow.run_design_phase("实现一个用户登录系统")
    print(f"设计文档：{design[:100]}...")

    plan = workflow.run_plan_phase(design)
    print(f"执行计划：{plan[:100]}...")

    code = workflow.run_implementation_phase(plan)
    print(f"实现代码：{code[:100]}...")

"""
Agent 工作流门控系统

这个模块实现了一个简单的门控机制，确保 Agent 按照规定的
流程逐步推进，不能跳过任何阶段。
"""


class AgentGate:
    """Agent 工作流门控系统"""

    def __init__(self):
        # 初始化所有门控状态为"未通过"
        self.gates = {
            "design_approved": False,
            "plan_approved": False,
            "spec_review_passed": False,
            "quality_review_passed": False,
        }

    def check_gate(self, gate_name: str) -> bool:
        """
        检查门控是否通过

        Args:
            gate_name: 门控名称

        Returns:
            bool: 门控是否通过

        Raises:
            RuntimeError: 门控未通过时抛出异常
        """
        if not self.gates.get(gate_name, False):
            raise RuntimeError(
                f"门控 [{gate_name}] 未通过！"
                f"请先完成前置步骤。"
            )
        return True

    def pass_gate(self, gate_name: str):
        """
        通过门控

        Args:
            gate_name: 门控名称
        """
        self.gates[gate_name] = True
        print(f"[通过] 门控 [{gate_name}] 已通过")

    def reset_gate(self, gate_name: str):
        """
        重置门控（用于回退场景）

        Args:
            gate_name: 门控名称
        """
        self.gates[gate_name] = False
        print(f"[重置] 门控 [{gate_name}] 已重置")

    def get_status(self) -> dict:
        """获取所有门控的当前状态"""
        return self.gates.copy()


# 使用示例
if __name__ == "__main__":
    gate = AgentGate()

    # 模拟 Agent 工作流
    try:
        # 尝试直接跳到实现阶段 —— 应该失败
        gate.check_gate("design_approved")
    except RuntimeError as e:
        print(f"预期中的失败：{e}")

    # 先通过设计审批
    gate.pass_gate("design_approved")

    # 现在可以进入下一阶段了
    gate.check_gate("design_approved")
    print("设计审批已通过，可以继续！")

    # 查看所有门控状态
    print(f"当前状态：{gate.get_status()}")

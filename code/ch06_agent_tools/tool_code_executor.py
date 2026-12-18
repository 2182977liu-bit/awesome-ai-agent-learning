# tool_code_executor.py
"""
代码执行器工具
让 Agent 能运行 Python 代码
"""
import subprocess
import json


def execute_python_code(code: str) -> str:
    """
    执行 Python 代码（子进程 + 30 秒超时；注意：这不是安全沙箱，见 6.10 踩坑记录）

    参数：
        code: Python 代码字符串

    返回：
        执行结果（stdout）或错误信息（stderr）
    """
    try:
        # 使用 subprocess 执行代码，设置超时时间
        result = subprocess.run(
            ["python3", "-c", code],
            capture_output=True,
            text=True,
            timeout=30,  # 最多执行30秒
        )

        output = result.stdout.strip()
        error = result.stderr.strip()

        if error:
            return f"执行错误：\n{error}"
        if output:
            return f"执行结果：\n{output}"
        return "代码执行成功，没有输出。"

    except subprocess.TimeoutExpired:
        return "执行超时（超过30秒），代码可能存在死循环。"
    except Exception as e:
        return f"执行异常：{e}"


# 对应的工具定义
code_executor_tool = {
    "type": "function",
    "function": {
        "name": "execute_python",
        "description": (
            "执行 Python 代码并返回结果。"
            "适用于数学计算、数据处理、字符串操作等任务。"
            "代码应该使用 print() 输出结果。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "要执行的 Python 代码",
                },
            },
            "required": ["code"],
        },
    },
}

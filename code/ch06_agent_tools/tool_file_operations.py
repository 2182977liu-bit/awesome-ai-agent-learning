# tool_file_operations.py
"""
文件操作工具
让 Agent 能读写文件
"""
import os


def read_file(filepath: str) -> str:
    """读取文件内容"""
    try:
        if not os.path.exists(filepath):
            return f"错误：文件 '{filepath}' 不存在"
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        # 限制返回内容长度，避免超出上下文窗口
        if len(content) > 5000:
            return content[:5000] + "\n\n...（内容过长，已截断）"
        return content
    except Exception as e:
        return f"读取文件错误：{e}"


def write_file(filepath: str, content: str) -> str:
    """写入文件"""
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"成功写入文件：{filepath}（{len(content)} 字符）"
    except Exception as e:
        return f"写入文件错误：{e}"


def list_files(directory: str = ".") -> str:
    """列出目录中的文件"""
    try:
        files = os.listdir(directory)
        if not files:
            return f"目录 '{directory}' 为空"
        result = []
        for f in sorted(files)[:50]:  # 最多显示50个
            full_path = os.path.join(directory, f)
            if os.path.isdir(full_path):
                result.append(f"[目录] {f}")
            else:
                size = os.path.getsize(full_path)
                result.append(f"[文件] {f} ({size} 字节)")
        return "\n".join(result)
    except Exception as e:
        return f"列出文件错误：{e}"


# 对应的工具定义
file_tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取指定文件的内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "文件路径"},
                },
                "required": ["filepath"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "将内容写入指定文件（会覆盖已有内容）",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "文件路径"},
                    "content": {"type": "string", "description": "要写入的内容"},
                },
                "required": ["filepath", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出指定目录中的文件和子目录",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "目录路径，默认为当前目录"},
                },
                "required": [],
            },
        },
    },
]

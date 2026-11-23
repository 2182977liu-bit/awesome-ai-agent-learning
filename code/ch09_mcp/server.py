# server.py —— 你的第一个 MCP Server
from mcp.server import MCPServer

# 创建一个 Server 实例，"Demo" 是它的名字，会显示在客户端里
mcp = MCPServer("Demo")


# @mcp.tool() 把这个函数注册成一个"工具"
# 注意：你不需要手写 JSON Schema！
# 类型注解 a: int, b: int 就是 Schema，docstring 就是工具描述
@mcp.tool()
def add(a: int, b: int) -> int:
    """把两个整数相加。适用于需要精确算术的场景，不要让模型自己心算。"""
    return a + b


# @mcp.resource() 注册一个"资源"，URI 里的 {name} 是模板参数
@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """按名字生成一句问候语。"""
    return f"你好，{name}！"

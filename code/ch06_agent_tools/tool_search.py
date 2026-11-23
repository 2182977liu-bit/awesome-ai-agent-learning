# tool_search.py
"""
搜索工具
模拟网络搜索（实际项目中可接入真实搜索 API）
"""
import json
import random


def web_search(query: str) -> str:
    """
    模拟网络搜索

    在实际项目中，你可以接入：
    - DuckDuckGo API（免费）
    - SerpAPI（付费，质量高）
    - Bing Search API
    - Tavily（专为 AI Agent 设计的搜索 API）
    """
    # 模拟搜索结果（实际项目中替换为真实 API 调用）
    mock_results = {
        "Python": [
            {"title": "Python 官方文档", "url": "python.org", "snippet": "Python 是一种解释型、面向对象的高级编程语言。"},
            {"title": "Python 教程 - 菜鸟教程", "url": "runoob.com", "snippet": "Python3 教程，适合初学者入门。"},
        ],
        "AI Agent": [
            {"title": "什么是 AI Agent", "url": "example.com", "snippet": "AI Agent 是能自主感知环境、制定决策的 AI 系统。"},
            {"title": "Agent 开发入门", "url": "example.com", "snippet": "从零开始学习 AI Agent 开发。"},
        ],
    }

    # 查找匹配的结果
    results = []
    for keyword, items in mock_results.items():
        if keyword.lower() in query.lower():
            results.extend(items)

    if not results:
        results = [
            {"title": f"关于 '{query}' 的搜索结果", "url": "example.com",
             "snippet": f"这是关于 '{query}' 的模拟搜索结果。实际项目中请接入真实搜索 API。"},
        ]

    return json.dumps(results[:3], ensure_ascii=False, indent=2)


# 对应的工具定义
search_tool = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": (
            "搜索互联网上的信息。"
            "当需要查找实时信息、最新数据、或者你不确定的知识时使用此工具。"
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "搜索关键词"},
            },
            "required": ["query"],
        },
    },
}

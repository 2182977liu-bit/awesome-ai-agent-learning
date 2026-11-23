# check_repos.py —— 核查候选框架的真实状态
# 需要环境变量 GITHUB_TOKEN（可选，不设置也能跑，只是有速率限制）
import json
import os
import urllib.request

REPOS = [
    "langchain-ai/langgraph",
    "langchain-ai/deepagents",
    "openai/openai-agents-python",
    "anthropics/claude-agent-sdk-python",
    "crewAIInc/crewAI",
    "google/adk-python",
    "pydantic/pydantic-ai",
    "microsoft/autogen",          # 对照组：已归档
    "modelcontextprotocol/python-sdk",
]


def fetch(repo: str) -> dict:
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}",
        headers={"User-Agent": "framework-check"},
    )
    token = os.getenv("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


print(f"{'仓库':<42}{'Star':>8}  {'归档':<6}{'最近推送':<12}")
print("-" * 74)
for repo in REPOS:
    try:
        d = fetch(repo)
        flag = "⚠️是" if d["archived"] else "否"
        print(
            f"{d['full_name']:<42}{d['stargazers_count']:>8}  {flag:<6}{d['pushed_at'][:10]:<12}"
        )
    except Exception as exc:
        print(f"{repo:<42}  查询失败：{exc}")

# 01_run_workflow.py —— 用阻塞模式调用已发布的 Dify Workflow 应用
# 依赖：只用 Python 标准库（Python 3.11+ 即可，无需 pip install 任何包）
# 需要环境变量（沿用本项目统一命名，见 code/README.md）：
#   API_KEY  = Dify 应用的 App API Key（在应用「访问 API / API Access」页面创建）
#   BASE_URL = Dify Service API 基础地址；自部署通常是 http://localhost/v1，
#              Dify Cloud 是 https://api.dify.ai/v1
# 注意：本章用不到 MODEL，模型是在 Dify 应用的节点里配置的。
import json
import os
import sys
import urllib.error
import urllib.request

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "http://localhost/v1").rstrip("/")


def run_workflow(query: str, user: str = "chapter15-demo") -> dict:
    """调用 POST {BASE_URL}/workflows/run，阻塞等待工作流跑完。"""
    # 请求体字段来自官方 OpenAPI：inputs 要和应用的「用户输入」节点变量对应；
    # response_mode 可选 blocking / streaming；user 是终端用户标识，由调用方提供。
    payload = {
        "inputs": {"query": query},  # 若你的工作流输入变量不叫 query，改这里
        "response_mode": "blocking",  # 等全部节点跑完后一次性返回 JSON
        "user": user,
    }
    request = urllib.request.Request(
        f"{BASE_URL}/workflows/run",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {API_KEY}",  # 应用 API Key，只放在后端
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # HTTP 错误（如 401 密钥错误、400 请求参数错误，例如工作流未发布）把响应体一并打出来，方便排查
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc


if __name__ == "__main__":
    # 命令行第一个参数作为 query；不传就用默认问题
    question = sys.argv[1] if len(sys.argv) > 1 else "用一句话介绍 Dify"
    result = run_workflow(question)
    data = result.get("data", {})
    print("workflow_run_id：", result.get("workflow_run_id"))
    print("status：", data.get("status"))
    print("outputs：", json.dumps(data.get("outputs", {}), ensure_ascii=False))
    print("elapsed_time：", data.get("elapsed_time"), "秒")
    print("total_tokens：", data.get("total_tokens"))

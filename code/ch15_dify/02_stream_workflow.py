# 02_stream_workflow.py —— 用流式模式调用已发布的 Dify Workflow 应用
# 依赖：只用 Python 标准库（Python 3.11+）
# 环境变量同 01_run_workflow.py：API_KEY = App API Key，BASE_URL = Dify Service API 地址
import json
import os
import sys
import urllib.error
import urllib.request

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "http://localhost/v1").rstrip("/")


def stream_workflow(query: str, user: str = "chapter15-demo") -> None:
    payload = {
        "inputs": {"query": query},
        "response_mode": "streaming",  # 让服务端以 SSE（text/event-stream）逐事件返回
        "user": user,
    }
    request = urllib.request.Request(
        f"{BASE_URL}/workflows/run",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as resp:
            # SSE 每行形如 `data: {...}`；保活帧是 `event: ping`（没有 data: 行），直接跳过
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line.startswith("data: "):
                    continue
                event = json.loads(line[len("data: "):])
                name = event.get("event")
                data = event.get("data") or {}
                if name == "workflow_started":
                    # 官方文档提醒：第一帧是 ping，第一个 data: 事件才算受理；保存 workflow_run_id
                    print("开始运行，workflow_run_id：", event.get("workflow_run_id"))
                elif name in {"node_started", "node_finished"}:
                    # 节点级事件字段较多，这里只打印事件名；排查时可把 event 整个打印出来
                    print("节点事件：", name)
                elif name == "workflow_finished":
                    # Workflow 的输出从 workflow_finished 事件的 data.outputs 读取
                    print("status：", data.get("status"))
                    print("outputs：", json.dumps(data.get("outputs", {}), ensure_ascii=False))
                    print("elapsed_time：", data.get("elapsed_time"), "秒")
                    print("total_tokens：", data.get("total_tokens"))
                elif name == "error":
                    # 流打开后失败时 HTTP 状态码仍是 200，错误通过流内 error 事件给出
                    detail = data if isinstance(data, dict) and data else event
                    print("流内错误：", detail.get("code"), detail.get("message"))
                    return
                else:
                    print("事件：", name)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "用一句话介绍 Dify"
    stream_workflow(question)

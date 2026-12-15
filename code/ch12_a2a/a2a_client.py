# a2a_client.py —— 最小 A2A 客户端（只用标准库 + requests）
import time
import uuid

import requests

TERMINAL_STATES = {
    "TASK_STATE_COMPLETED",
    "TASK_STATE_FAILED",
    "TASK_STATE_CANCELED",
    "TASK_STATE_REJECTED",
}
INTERRUPTED_STATES = {"TASK_STATE_INPUT_REQUIRED", "TASK_STATE_AUTH_REQUIRED"}


class A2AClient:
    def __init__(self, base_url: str, token: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        # JSON-RPC 绑定要求 application/json（规范 §9.1）；协议版本按 §3.6.1 每次请求必带
        self.session.headers["Content-Type"] = "application/json"
        self.session.headers["A2A-Version"] = "1.0"
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self._endpoint = None

    def discover(self) -> dict:
        """第一步永远是读 Agent Card，不要硬编码端点。"""
        card = self.session.get(
            f"{self.base_url}/.well-known/agent-card.json", timeout=15
        ).json()
        # supportedInterfaces 是有序列表，第一个是首选
        self._endpoint = card["supportedInterfaces"][0]["url"]
        return card

    def _rpc(self, method: str, params: dict) -> dict:
        payload = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": method,
            "params": params,
        }
        resp = self.session.post(self._endpoint, json=payload, timeout=60).json()
        if "error" in resp:
            raise RuntimeError(f"A2A 错误：{resp['error']}")
        return resp.get("result", resp)

    def send(self, text: str, task_id: str | None = None, context_id: str | None = None) -> dict:
        message = {"role": "ROLE_USER", "parts": [{"text": text}]}
        # 续接中断态任务时，必须带上同一个 taskId 和 contextId
        if task_id:
            message["taskId"] = task_id
        if context_id:
            message["contextId"] = context_id
        return self._rpc("SendMessage", {"message": message})

    def get_task(self, task_id: str) -> dict:
        result = self._rpc("GetTask", {"id": task_id})
        return result.get("task", result)

    def wait(self, task_id: str, timeout_s: int = 300, interval_s: float = 2.0) -> dict:
        """轮询直到终态或中断态。生产环境更推荐 webhook 推送。"""
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            task = self.get_task(task_id)
            state = task["status"]["state"]
            if state in TERMINAL_STATES or state in INTERRUPTED_STATES:
                return task
            time.sleep(interval_s)
        raise TimeoutError(f"任务 {task_id} 超时未完成")


def extract_text(task: dict) -> str:
    """把所有 artifact 里的文本片段拼起来。"""
    chunks = []
    for artifact in task.get("artifacts", []):
        for part in artifact.get("parts", []):
            if "text" in part:
                chunks.append(part["text"])
    return "\n".join(chunks)


if __name__ == "__main__":
    client = A2AClient("https://agent.example.com")
    card = client.discover()
    print("对方能力：", [s["name"] for s in card.get("skills", [])])

    result = client.send("审核这张报销单：出差3天，住宿每晚600元，一线城市。")
    task = result.get("task", result)

    if task["status"]["state"] not in TERMINAL_STATES:
        task = client.wait(task["id"])

    state = task["status"]["state"]
    if state == "TASK_STATE_INPUT_REQUIRED":
        # 中断态：补信息，用同一个 taskId / contextId 续上
        answer = input("对方需要补充信息：" + extract_text(task) + "\n你的回答：")
        result = client.send(answer, task_id=task["id"], context_id=task.get("contextId"))
        task = client.wait(result.get("task", result)["id"])

    print("最终状态：", task["status"]["state"])
    print("产出：", extract_text(task))

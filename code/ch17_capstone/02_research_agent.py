# 02_research_agent.py —— 完整研究循环：检索 → 模型写简报 → 引用审计 → 不合格就带着反馈重试一次
# 依赖：Python 3.11+，只用标准库（检索复用同目录的 01_research_core.py）
# 环境变量：API_KEY / BASE_URL / MODEL（统一约定见 code/README.md）
# 运行：python 02_research_agent.py "MCP 2026-07-28 为什么取消握手？"
# 说明：作者用本地 mock 接口验证了“第一次引用错误 → 第二次修正”的重试流程；没有用真实模型联网运行。

from __future__ import annotations

import importlib.util
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.getenv("MODEL", "gpt-6.2-sol")


def load_core():
    """加载同目录的 01_research_core.py（文件名以数字开头，不能直接 import）。"""
    path = Path(__file__).with_name("01_research_core.py")
    spec = importlib.util.spec_from_file_location("research_core", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def call_model(messages: list[dict]) -> str:
    payload = json.dumps({"model": MODEL, "messages": messages}).encode("utf-8")
    request = urllib.request.Request(
        f"{BASE_URL}/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.loads(response.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def main() -> int:
    core = load_core()
    question = " ".join(sys.argv[1:]) or "MCP 2026-07-28 为什么取消握手与会话？"
    hits = core.search(question, top_k=3)
    if not hits:
        print("本地资料没有相关证据，停止生成。")
        return 1
    valid_ids = {item["chunk_id"] for item, _ in hits}
    context = "\n\n".join(f"[{item['chunk_id']}] {item['title']}\n{item['text']}" for item, _ in hits)
    messages = [
        {"role": "system", "content": "你是研究助手。只能依据给定证据写 Markdown 简报，每个关键句后用 [chunk_id] 标注来源；没有依据就明确说不知道。"},
        {"role": "user", "content": f"问题：{question}\n\n证据：\n{context}"},
    ]
    feedback = ""
    answer = ""
    for attempt in range(1, 3):
        try:
            answer = call_model(messages)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            print(f"模型接口返回 HTTP {exc.code}：{detail}")
            return 1
        except urllib.error.URLError as exc:
            print(f"无法连接模型接口：{exc.reason}")
            return 1
        cited, missing = core.audit_citations(answer, valid_ids)
        if cited and not missing:
            print(f"引用审计通过（第 {attempt} 次尝试，引用 {', '.join(sorted(set(cited)))}）\n")
            print(answer)
            return 0
        if not cited:
            feedback = "回答里没有任何 [chunk_id] 引用，请为每个关键句补上证据里存在的 chunk_id。"
        else:
            feedback = f"回答引用了不存在的 ID：{', '.join(missing)}；只能使用这些 ID：{', '.join(sorted(valid_ids))}。"
        print(f"[第 {attempt} 次] 引用审计未通过：{feedback}")
        messages.append({"role": "assistant", "content": answer})
        messages.append({"role": "user", "content": f"引用检查未通过：{feedback} 请重写，不要添加证据之外的内容。"})
    print("\n两次尝试都未通过引用审计，最后一次输出如下（未标记为可信）：\n" + answer)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

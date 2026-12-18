# 03_eval_capstone.py —— 用 5 条黄金问题测检索 Hit@3 与 MRR（离线可跑）
# 依赖：Python 3.11+，只用标准库（复用同目录 01_research_core.py 的 search）
# 运行：python 03_eval_capstone.py

from __future__ import annotations

import importlib.util
from pathlib import Path

GOLDEN = [
    ("MCP 2026-07-28 为什么取消握手", {"mcp-2026#01"}),
    ("MCP 网关怎么按请求头路由", {"mcp-2026#02"}),
    ("Agent Skills 怎么做到渐进披露", {"skills#01"}),
    ("女娲 skill 有哪些产物", {"nuwa#01"}),
    ("RAG 评估为什么要分检索和生成", {"rag#01"}),
]


def load_core():
    path = Path(__file__).with_name("01_research_core.py")
    spec = importlib.util.spec_from_file_location("research_core", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def main() -> int:
    core = load_core()
    hit_count = 0
    mrr_total = 0.0
    print(f"{'问题':<32} {'命中':<4} {'首个相关排名':<12} 返回的 top-3")
    print("-" * 88)
    for question, expected in GOLDEN:
        results = core.search(question, top_k=3)
        ids = [item["chunk_id"] for item, _ in results]
        rank = next((i + 1 for i, chunk_id in enumerate(ids) if chunk_id in expected), None)
        hit = rank is not None
        hit_count += int(hit)
        mrr_total += 1 / rank if rank else 0.0
        print(f"{question:<32} {'✓' if hit else '✗':<4} {str(rank or '-'):<12} {ids}")

    total = len(GOLDEN)
    print("-" * 88)
    print(f"Hit@3 = {hit_count}/{total} = {hit_count / total:.2%}")
    print(f"MRR   = {mrr_total / total:.3f}")
    print("注意：这里只评检索层；回答忠实度、引用正确率仍需单独评测。")
    return 0 if hit_count == total else 1


if __name__ == "__main__":
    raise SystemExit(main())

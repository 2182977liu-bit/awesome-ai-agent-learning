# 02_bm25_retriever.py —— 不装向量库，先用 BM25 做可解释的检索（只用标准库）
# 依赖：Python 3.11+，无需安装第三方包
# 运行：python 02_bm25_retriever.py
# 说明：中文按“单字 + 相邻二字”切词，是教学用简化分词，不等于生产级分词器。

from __future__ import annotations

import math
import re
from collections import Counter

CHUNKS = [
    {"chunk_id": "mcp-2026#01", "title": "无状态内核",
     "text": "2026-07-28 的 MCP 规范把协议内核改成无状态：取消 initialize/initialized 握手和 Mcp-Session-Id 头，每个请求在 _meta 中自带协议版本、客户端信息与能力；需要预知能力时调用 server/discover。"},
    {"chunk_id": "mcp-2026#02", "title": "头部路由",
     "text": "2026-07-28 规范要求 Streamable HTTP 请求携带 Mcp-Method 和 Mcp-Name 请求头，网关可以只按头部路由和限流，不必解析 JSON 请求体。"},
    {"chunk_id": "rag-eval#01", "title": "检索与生成分开评",
     "text": "RAG 评估分成检索和生成两段：检索看上下文召回率与上下文精确率，生成看忠实度（是否只依据上下文）与答案相关性。"},
    {"chunk_id": "rag-eval#02", "title": "Contextual Retrieval",
     "text": "Contextual Retrieval 在切块时给每块补一句背景说明，同时建立上下文嵌入和上下文 BM25 索引；Anthropic 报告其失败检索减少 49%，加 rerank 后减少 67%（厂商博客在特定数据集上的结果）。"},
    {"chunk_id": "langgraph#01", "title": "interrupt 从头重跑",
     "text": "LangGraph 的 interrupt() 会把图挂起并依赖 checkpointer 保存状态；恢复时整个节点从头重新执行，所以 interrupt 之前的副作用要幂等。"},
    {"chunk_id": "skills#01", "title": "三级渐进披露",
     "text": "Agent Skills 使用三级渐进披露：启动时只加载 name 和 description，匹配任务后加载完整 SKILL.md，需要时再读 references、scripts 或 assets。"},
]


def tokenize(text: str) -> list[str]:
    """英文数字按词切，中文切成单字和相邻二字，保留词形便于 BM25 计分。"""
    tokens: list[str] = []
    for match in re.finditer(r"[a-z0-9_]+|[\u4e00-\u9fff]+", text.lower()):
        piece = match.group(0)
        if piece[0].isascii():
            tokens.append(piece)
        else:
            tokens.append(piece)
            tokens.extend(piece[i : i + 2] for i in range(len(piece) - 1))
    return tokens


class BM25Index:
    """一个最小可用的 BM25 索引：k1 控制词频饱和，b 控制文档长度惩罚。"""

    def __init__(self, chunks: list[dict], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.tfs = [Counter(tokenize(c["text"])) for c in chunks]
        self.lengths = [sum(tf.values()) for tf in self.tfs]
        self.avg_len = sum(self.lengths) / len(self.lengths)
        self.df = Counter(term for tf in self.tfs for term in tf)

    def search(self, query: str, top_k: int = 3) -> list[tuple[dict, float]]:
        terms = tokenize(query)
        n = len(self.chunks)
        scored: list[tuple[int, float]] = []
        for i, tf in enumerate(self.tfs):
            score = 0.0
            for term in terms:
                freq = tf.get(term, 0)
                if not freq:
                    continue
                # 加 1 的 IDF 写法：即使词出现在多数文档里，分数也不会变成负数
                idf = math.log(1 + (n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                denom = freq + self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avg_len)
                score += idf * freq * (self.k1 + 1) / denom
            if score > 0:
                scored.append((i, score))
        scored.sort(key=lambda row: (-row[1], self.chunks[row[0]]["chunk_id"]))
        return [(self.chunks[i], round(score, 2)) for i, score in scored[:top_k]]


if __name__ == "__main__":
    index = BM25Index(CHUNKS)
    for query in ["MCP 2026-07-28 无状态协议", "RAG 怎么评估检索质量"]:
        print(f"\n问题：{query}")
        for rank, (chunk, score) in enumerate(index.search(query, top_k=3), start=1):
            print(f"  {rank}. {chunk['chunk_id']:14s} score={score:5.2f}  {chunk['title']}")

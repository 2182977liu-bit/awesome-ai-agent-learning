"""文档解析的公共工具。只依赖 Python 标准库。"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = Path(__file__).resolve().parent / "code_manifest.json"

# 同时支持三反引号和四反引号围栏（文档里有些代码块内部含有字面 ```，必须用四反引号）
PYTHON_BLOCK_RE = re.compile(r"^(`{3,4})python\n(.*?)^\1\s*$", re.S | re.M)
ANY_BLOCK_RE = re.compile(r"^(`{3,4})[a-zA-Z]*\n.*?^\1\s*$", re.S | re.M)
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def python_blocks(text: str) -> list[str]:
    """取出文档里所有 python 代码块的内容。"""
    return [m[1] for m in PYTHON_BLOCK_RE.findall(text)]


def prose_only(text: str) -> str:
    """去掉所有代码块，避免把代码里的 [..](..) 当成 Markdown 链接。"""
    return ANY_BLOCK_RE.sub("", text)


def load_manifest() -> list[dict]:
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return data["entries"]


def block_for_entry(entry: dict) -> str:
    """按清单取出指定文档的指定代码块。"""
    text = (ROOT / entry["doc"]).read_text(encoding="utf-8")
    blocks = python_blocks(text)
    index = entry["block"]
    if index >= len(blocks):
        raise IndexError(f"{entry['doc']} 只有 {len(blocks)} 个 python 代码块，清单却要第 {index} 个")
    return blocks[index]


def normalized(code: str) -> str:
    """统一成文件落盘的形式：去掉行尾空白，末尾保留一个换行。"""
    return "\n".join(line.rstrip() for line in code.strip("\n").splitlines()) + "\n"

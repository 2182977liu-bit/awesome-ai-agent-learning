"""文档解析的公共工具。只依赖 Python 标准库。"""

from __future__ import annotations

import json
import re
import unicodedata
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


def heading_slug(text: str) -> str:
    """GitHub 标题锚点规则的近似实现。

    2026-12-18 用 GitHub 官方 /markdown 渲染 API 对全仓库 1191 个标题逐一校准过：
    小写；保留字母、数字（Nd/Nl）、组合标记、下划线、连字符与空格；
    移除其余标点与符号（含中文标点、①②等带圈数字、² 等上标、emoji）；
    空格转连字符（连续空格会产生连续连字符，不合并）。
    重复标题的 -1/-2 后缀由调用方按出现顺序追加。
    """
    text = text.strip().lower()
    out = []
    for ch in text:
        if ch in ("-", " ", "_"):
            out.append(ch)
            continue
        cat = unicodedata.category(ch)
        if cat[0] in ("L", "M") or cat in ("Nd", "Nl", "Pc"):
            out.append(ch)
    return "".join(out).replace(" ", "-")


def heading_anchors(prose: str) -> list[tuple[int, str, str]]:
    """按出现顺序返回 (标题级别, 标题文本, 锚点)；重复标题自动加 -1/-2 后缀。

    传入的应是 prose_only() 去掉代码块后的文本，避免把代码里的 # 注释当标题。
    """
    seen: dict[str, int] = {}
    result: list[tuple[int, str, str]] = []
    for m in re.finditer(r"^(#{1,6})\s+(.+?)\s*$", prose, re.M):
        level, text = len(m.group(1)), m.group(2)
        slug = heading_slug(text)
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        result.append((level, text, slug + (f"-{n}" if n else "")))
    return result

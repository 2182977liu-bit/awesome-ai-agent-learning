#!/usr/bin/env python3
"""仓库自检：链接（含页内锚点）、代码语法、代码与文档同步、写作约定。

本地运行：
    python tools/check_repo.py

CI 里也跑这一个脚本。只依赖 Python 标准库，不需要安装任何依赖。
任何一项不通过都会以非零码退出。
"""

from __future__ import annotations

import ast
import re
import sys

from doc_utils import ROOT, LINK_RE, heading_anchors, load_manifest, prose_only, python_blocks
from extract_code import main as extract_main

# 这些章节尚未撰写，README 中的链接属于"计划"，不算断链。
# 写完对应章节后，请把目录名从这里删掉，让链接检查重新生效。
PLANNED_DIRS = ()

# 全仓库统一的环境变量约定：API_KEY / BASE_URL / MODEL。
# 出现下面这些写法就说明又引入了新的一套配置，属于回归。
BANNED_PATTERNS = (
    ("OPENAI_API_KEY", "请统一使用 API_KEY（见 code/README.md 的配置约定）"),
    ("OPENAI_BASE_URL", "请统一使用 BASE_URL（见 code/README.md 的配置约定）"),
    ("OpenAI()", "禁止无参构造 OpenAI()，它读不到本项目约定的 API_KEY / BASE_URL"),
    ("RichMediaReference", "聊天工具的引用标记不应出现在仓库文档里"),
)


def check_links(errors: list[str]) -> int:
    checked = 0
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        text = prose_only(md.read_text(encoding="utf-8"))
        for _label, target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            path = target.split("#")[0]
            if not path:
                continue
            checked += 1
            if (md.parent / path).resolve().exists():
                continue
            if any(p in target for p in PLANNED_DIRS):
                continue
            errors.append(f"断链：{md.relative_to(ROOT)} -> {target}")
    return checked


def check_anchors(errors: list[str]) -> int:
    """校验页内 #锚点 链接：标题改名后导航不会悄悄断掉。

    锚点规则见 doc_utils.heading_slug（已用 GitHub 官方渲染 API 校准）。
    """
    checked = 0
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        prose = prose_only(md.read_text(encoding="utf-8"))
        anchors = {slug for _level, _text, slug in heading_anchors(prose)}
        for target in re.findall(r"\]\(#([^)]+)\)", prose):
            checked += 1
            if target not in anchors:
                errors.append(f"锚点断链：{md.relative_to(ROOT)} -> #{target}")
    return checked


def check_markdown_code(errors: list[str]) -> int:
    count = 0
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        for index, block in enumerate(python_blocks(md.read_text(encoding="utf-8"))):
            count += 1
            try:
                ast.parse(block)
            except SyntaxError as exc:
                errors.append(
                    f"Markdown 代码语法错误：{md.relative_to(ROOT)} 第 {index} 个 python 块，"
                    f"第 {exc.lineno} 行：{exc.msg}"
                )
    return count


def check_code_files(errors: list[str]) -> int:
    files = sorted((ROOT / "code").rglob("*.py")) if (ROOT / "code").exists() else []
    for path in files:
        try:
            ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            errors.append(f"code/ 语法错误：{path.relative_to(ROOT)} 第 {exc.lineno} 行：{exc.msg}")

    declared = {entry["out"] for entry in load_manifest()}
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        if rel not in declared:
            errors.append(f"code/ 里有没有登记来源的文件：{rel}（请加入 tools/code_manifest.json）")
    return len(files)


# 这两个文件的作用就是解释配置约定，必然会提到被禁止的写法，故豁免。
CONVENTION_ALLOWLIST = {
    "code/README.md",
    "code/README.en-US.md",
    "CONTRIBUTING.md",
    "CONTRIBUTING.en-US.md",
}


def check_conventions(errors: list[str]) -> int:
    scanned = 0
    targets = list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.py"))
    for path in targets:
        if ".git" in path.parts or "tools" in path.parts:
            continue  # 检查脚本自身需要写出这些被禁止的字样
        if path.relative_to(ROOT).as_posix() in CONVENTION_ALLOWLIST:
            continue
        scanned += 1
        text = path.read_text(encoding="utf-8")
        for pattern, hint in BANNED_PATTERNS:
            if pattern in text:
                errors.append(f"约定违规：{path.relative_to(ROOT)} 含 {pattern} —— {hint}")
    return scanned


def main() -> int:
    errors: list[str] = []

    links = check_links(errors)
    anchors = check_anchors(errors)
    md_blocks = check_markdown_code(errors)
    code_files = check_code_files(errors)
    scanned = check_conventions(errors)
    sync_failed = extract_main(check_only=True)

    print("-" * 60)
    print(f"内部链接：{links} 个")
    print(f"页内锚点：{anchors} 个")
    print(f"Markdown Python 代码块：{md_blocks} 个")
    print(f"code/ 下 Python 文件：{code_files} 个")
    print(f"约定扫描文件：{scanned} 个")

    if sync_failed:
        errors.append("code/ 与文档不同步，请运行 python tools/extract_code.py")

    if errors:
        print("\n检查未通过：")
        for err in errors:
            print(f"  ✗ {err}")
        return 1

    print("\n全部检查通过 ✅")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# 01_skill_check.py —— 按 Agent Skills 规范检查一个技能目录（只用标准库）
# 用法：python 01_skill_check.py /path/to/my-skill
# 说明：这是教学用的最小检查器；完整校验请用官方 skills-ref validate。
from __future__ import annotations

import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ABS_PATH_RE = re.compile(r"(/Users/[^\s`)]+/|/home/[^\s`)]+/|\b[A-Za-z]:\\[^\s`)]+)")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, int]:
    """解析开头的 YAML frontmatter，返回 (字段, 正文, 正文起始行号)。"""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not match:
        return {}, text, 1
    data: dict[str, str] = {}
    current: str | None = None
    for line in match.group(1).splitlines():
        top = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if top:
            current = top.group(1)
            value = top.group(2).strip()
            data[current] = "" if value in ("|", ">", "|-", ">-") else value.strip("\"'")
        elif current and line.startswith((" ", "\t")):
            data[current] = (data[current] + " " + line.strip()).strip()
    body = text[match.end():]
    return data, body, text[:match.end()].count("\n") + 1


def main() -> int:
    if len(sys.argv) != 2:
        print("用法：python 01_skill_check.py <skill目录>")
        return 2
    skill_dir = Path(sys.argv[1]).resolve()
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.exists():
        print(f"✗ 缺少 {skill_file}")
        return 1

    text = skill_file.read_text(encoding="utf-8")
    meta, body, body_line = parse_frontmatter(text)
    lines = len(text.splitlines())
    problems: list[str] = []
    warnings: list[str] = []

    name = meta.get("name", "")
    description = meta.get("description", "")
    if not name:
        problems.append("缺少必填字段 name")
    elif len(name) > 64 or not NAME_RE.fullmatch(name):
        problems.append(f"name 不合规（须为小写字母/数字/连字符，≤64 字符）：{name!r}")
    elif name != skill_dir.name:
        problems.append(f"目录名 {skill_dir.name!r} 必须与 frontmatter name {name!r} 一致")
    if not description:
        problems.append("缺少必填字段 description")
    elif len(description) > 1024:
        problems.append(f"description 超长：{len(description)} > 1024")
    if len(meta.get("compatibility", "")) > 500:
        problems.append("compatibility 超过 500 字符")
    if lines > 500:
        warnings.append(f"SKILL.md 有 {lines} 行，规范建议控制在 500 行以内")

    # 只检查正文里的相对链接，跳过锚点和外链
    missing_links = []
    for target in LINK_RE.findall(body):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        path = target.split("#")[0]
        if path and not (skill_dir / path).exists():
            missing_links.append(target)
    if missing_links:
        problems.append("相对链接指向不存在的文件：" + ", ".join(missing_links))

    if ABS_PATH_RE.search(body):
        warnings.append("正文疑似包含本机绝对路径，换机器会失效")

    print(f"技能目录：{skill_dir}")
    print(f"name：{name or '(缺失)'}")
    print(f"description：{len(description)} 字符")
    print(f"SKILL.md：{lines} 行（正文从第 {body_line} 行开始）")
    print("必备件：", "SKILL.md ✓" if meta else "frontmatter ✗")
    for folder in ("scripts", "references", "assets"):
        path = skill_dir / folder
        count = len([p for p in path.rglob("*") if p.is_file()]) if path.exists() else 0
        print(f"  {folder}/：{count} 个文件")

    for message in warnings:
        print("! 提醒：" + message)
    for message in problems:
        print("✗ 错误：" + message)
    if problems:
        print(f"\n未通过：{len(problems)} 项错误，{len(warnings)} 项提醒")
        return 1
    print("\n最小检查通过（名称、描述、目录、链接）；完整规范校验请运行 skills-ref validate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

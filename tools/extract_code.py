#!/usr/bin/env python3
"""把文档里的示例代码抽取到 code/ 目录。

用法：
    python tools/extract_code.py          # 重新生成 code/ 下的所有文件
    python tools/extract_code.py --check  # 只检查是否同步，不写文件（CI 用）

设计意图：文档是唯一的真源。code/ 下的文件全部由本脚本生成，
这样"文档里贴的代码"和"能直接运行的代码"永远不会是两个版本。
"""

from __future__ import annotations

import sys

from doc_utils import ROOT, block_for_entry, load_manifest, normalized


def main(check_only: bool) -> int:
    stale: list[str] = []
    written = 0

    for entry in load_manifest():
        expected = normalized(block_for_entry(entry))
        target = ROOT / entry["out"]

        if check_only:
            current = target.read_text(encoding="utf-8") if target.exists() else None
            if current != expected:
                stale.append(entry["out"])
            continue

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(expected, encoding="utf-8")
        written += 1

    if check_only:
        if stale:
            print("以下文件与文档不同步，请运行 python tools/extract_code.py 重新生成：")
            for path in stale:
                print(f"  - {path}")
            return 1
        print(f"代码同步检查通过：{len(load_manifest())} 个文件均与文档一致")
        return 0

    print(f"已生成 {written} 个文件到 code/")
    return 0


if __name__ == "__main__":
    sys.exit(main(check_only="--check" in sys.argv))

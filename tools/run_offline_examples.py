#!/usr/bin/env python3
"""在干净临时目录中真跑免密钥离线示例（CI 与本地通用，只用标准库）。

用法：
    python3 tools/run_offline_examples.py

设计要点：
- 白名单在 tools/offline_examples.json：只收只用标准库、无密钥、无联网、可独立运行的脚本。
- 每个脚本在独立的临时目录里运行，避免示例写出的文件互相污染，也不弄脏仓库。
- 运行时显式移除 API_KEY / BASE_URL / MODEL 三个环境变量，证明示例确实不需要密钥。
- 任何一个示例失败（非零退出或超时）都会让本脚本以非零码退出，CI 因此变红。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # 仓库根目录
TIMEOUT_SECONDS = 90  # 单个示例的超时上限；离线示例正常都在几秒内跑完

# 需要输入文件的示例所用的夹具：一个符合 Agent Skills 规范的最小技能目录。
# 目录名必须与 frontmatter 的 name 一致，这正是第19章检查器要校验的规则之一。
MINIMAL_SKILL_MD = """---
name: demo-skill
description: A minimal demo skill used by CI to verify the teaching checker in chapter 19. It does nothing beyond existing.
---

# Demo Skill

This fixture exists only so the chapter 19 checker has something valid to validate.
"""


def build_fixture(kind: str, workdir: Path) -> list[str]:
    """按夹具类型在临时目录中准备输入文件，返回要传给脚本的参数列表。"""
    if kind == "minimal_skill":
        skill_dir = workdir / "demo-skill"
        skill_dir.mkdir()
        (skill_dir / "SKILL.md").write_text(MINIMAL_SKILL_MD, encoding="utf-8")
        return [str(skill_dir)]
    raise ValueError(f"未知夹具类型：{kind}")


def run_one(entry: dict) -> bool:
    """运行单个示例，返回是否通过。"""
    script = ROOT / entry["script"]
    if not script.exists():
        print(f"✗ {entry['script']} —— 脚本不存在（白名单与 code/ 不同步？）")
        return False

    with tempfile.TemporaryDirectory(prefix="offline_example_") as tmp:
        workdir = Path(tmp)
        args = build_fixture(entry["fixture"], workdir) if entry.get("fixture") else []

        # 移除密钥相关变量：离线示例若偷偷依赖密钥，会在这里现形。
        env = {k: v for k, v in os.environ.items() if k not in ("API_KEY", "BASE_URL", "MODEL")}

        try:
            proc = subprocess.run(
                [sys.executable, str(script), *args],
                cwd=workdir,
                env=env,
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired:
            print(f"✗ {entry['script']} —— 超时（>{TIMEOUT_SECONDS}s），离线示例不应这么久")
            return False

        if proc.returncode != 0:
            tail = (proc.stdout + proc.stderr).strip().splitlines()[-8:]
            print(f"✗ {entry['script']} —— 退出码 {proc.returncode}")
            for line in tail:
                print(f"    {line}")
            return False

    print(f"✓ {entry['script']}")
    return True


def main() -> int:
    manifest = json.loads((ROOT / "tools" / "offline_examples.json").read_text(encoding="utf-8"))
    examples = manifest["examples"]
    print(f"真跑 {len(examples)} 个免密钥离线示例（独立临时目录、无密钥、无联网）")
    print("-" * 60)

    failed = [entry["script"] for entry in examples if not run_one(entry)]

    print("-" * 60)
    if failed:
        print(f"离线示例运行未通过：{len(failed)} 个失败")
        return 1
    print(f"离线示例全部运行通过 ✅（{len(examples)} 个）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
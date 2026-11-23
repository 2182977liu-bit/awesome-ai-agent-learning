# progress_notes.py —— 结构化记事
from pathlib import Path
from datetime import datetime

PROGRESS_FILE = Path("agent-progress.md")

TEMPLATE = """# Agent 工作进度

## 目标与硬约束
{goal}

## 已完成
{done}

## 进行中
{doing}

## 待办
{todo}

## 关键事实（数字 / 路径 / ID，逐字保留）
{facts}

## 最后更新
{ts}
"""


class ProgressNotes:
    """
    把进度写到磁盘文件，而不是留在上下文里。
    好处：上下文重置后，新 Agent 读一遍文件就能接上。
    """

    def __init__(self, path: Path = PROGRESS_FILE):
        self.path = path
        self.data = {"goal": "", "done": [], "doing": "", "todo": [], "facts": []}
        if path.exists():
            self._load()

    def _load(self):
        """从 markdown 里恢复状态。用简单分节解析，避免引入额外依赖。"""
        text = self.path.read_text(encoding="utf-8")
        section_map = {
            "## 目标与硬约束": "goal",
            "## 已完成": "done",
            "## 进行中": "doing",
            "## 待办": "todo",
            "## 关键事实": "facts",
        }
        current = None
        for line in text.splitlines():
            matched = next((k for k in section_map if line.startswith(k)), None)
            if matched:
                current = section_map[matched]
                continue
            if current and line.strip():
                if current in ("goal", "doing"):
                    self.data[current] += line.strip()
                elif line.strip().startswith("- "):
                    self.data[current].append(line.strip()[2:])

    def save(self):
        self.path.write_text(
            TEMPLATE.format(
                goal=self.data["goal"] or "（未设置）",
                done="\n".join(f"- {x}" for x in self.data["done"]) or "（无）",
                doing=self.data["doing"] or "（无）",
                todo="\n".join(f"- {x}" for x in self.data["todo"]) or "（无）",
                facts="\n".join(f"- {x}" for x in self.data["facts"]) or "（无）",
                ts=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
            encoding="utf-8",
        )

    def brief(self) -> str:
        """
        只把"当前该干什么"注入上下文，而不是整份笔记。
        这是记事模式的关键：写入可以详细，读取必须精简。
        """
        return (
            f"目标：{self.data['goal']}\n"
            f"进行中：{self.data['doing']}\n"
            f"下一步：{self.data['todo'][0] if self.data['todo'] else '（无）'}"
        )

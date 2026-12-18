# 第10章：上下文工程 —— 让 Agent 跑得久还不跑偏

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（转译 + 整合）**
> 本章把下列英文一手资料**重新组织、用中文重写**，代码为适配本教程第4–7章的 Agent 而重写，非原文照搬。
>
> | 来源 | 用途 |
> |------|------|
> | [Anthropic：Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | 注意力预算、压缩、结构化记事、子代理三大手段 |
> | [Anthropic：Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | 初始化 Agent + 进度文件，跨上下文窗口接力 |
> | [Claude 提示词最佳实践](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | 压缩感知提示、子代理过度使用的抑制 |
> | [Agent Skills 规范](https://github.com/agentskills/agentskills) | 渐进式披露的分级加载思路 |
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 10.1 一个你一定会遇到的场景

你让 Agent 重构一个有 30 个文件的项目。前 20 分钟它表现很好，然后：

- 它开始重复读取同一个文件
- 它忘了你说过"不要动 `config.py`"
- 它调用了三轮前已经调过的工具，拿到一模一样的结果
- 最后它宣布"任务完成"，但其实只做了一半

**这不是模型变笨了，是上下文被污染了。**

第5章我们讲了记忆，重点在"怎么记住"。本章讲的是反过来的问题：**怎么忘掉该忘的。**

---

## 10.2 为什么"换个更大窗口的模型"解决不了

直觉上，上下文塞不下就换个大窗口的模型。但这里有个反直觉的事实：

> **模型对上下文的使用是不均匀的。输入越长，准确率越低，而且下降不均匀。**

Anthropic 把这解释为**注意力预算（attention budget）**：Transformer 要构建 token 之间 n² 量级的两两关系，窗口越满，注意力被摊得越薄。你每加一个 token，都在消耗这份预算。（[来源](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）

换个比喻：

> 上下文窗口不是硬盘，是**工作台**。
> 硬盘再大，工作台上同时摊开 200 份文件，你也找不到要的那张。

所以正确的思路不是"扩大工作台"，而是**决定什么留在台面上，什么放回档案柜**。这就是"上下文工程"这个名字的含义 —— 它取代了范围更窄的"提示词工程"。

### 上下文里都有什么在抢地方

| 成分 | 典型体量 | 是否值得常驻 |
|------|---------|-------------|
| 系统提示 / 行为规范 | 几百 ~ 几千 token | ✅ 必须常驻 |
| 工具定义（每个工具的 Schema + 描述） | 几十 ~ 几百 token/个 | ⚠️ 工具越多越贵 |
| 用户指令 | 几十 ~ 几百 token | ✅ 必须常驻 |
| **历史工具返回值** | **几千 ~ 几万 token** | ❌ **最大的浪费源** |
| 模型的中间推理 | 几百 ~ 几千 token | ⚠️ 部分可丢 |

看清楚了：**罪魁祸首通常是历史工具返回值。** 一个 `read_file` 返回 3000 行代码，二十步之后它还在上下文里躺着，而模型早就用完了。

---

## 10.3 手段一：清理陈旧工具结果（最轻、最先做）

这是**性价比最高的一招**，也是 Anthropic 明确推荐的"最轻量的压缩形式"：工具结果清理（tool result clearing）。（[来源](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）

逻辑很简单：

> 一个工具在十五步前被调用过，它的原始输出已经被消化成决策了，为什么还要让模型逐字再看一遍？

### 完整代码

```python
# context_clearing.py —— 清理陈旧的工具返回值
# 接在第5章的短期记忆管理之后使用

# 保留最近 N 轮的完整工具结果，更早的只留一行摘要
KEEP_RECENT_TOOL_RESULTS = 3

# 被清理后留下的占位文本，必须让模型知道"这里曾经有东西"
CLEARED_PLACEHOLDER = "[工具结果已清理：内容已在先前步骤中使用。如需原始数据请重新调用该工具。]"


def clear_stale_tool_results(messages: list) -> list:
    """
    把陈旧的工具返回值替换成占位符，保留消息结构不变。

    为什么保留结构而不是直接删消息？
    因为 OpenAI 格式要求每个 tool_call_id 必须有对应的 role="tool" 消息，
    直接删掉会导致 API 报错。这是新手最常踩的坑。
    """
    # 1) 先找出所有工具结果消息的下标
    tool_indices = [i for i, m in enumerate(messages) if m.get("role") == "tool"]

    # 2) 最近 N 个不动，其余的清理
    to_clear = set(tool_indices[:-KEEP_RECENT_TOOL_RESULTS]) if len(tool_indices) > KEEP_RECENT_TOOL_RESULTS else set()

    cleaned = []
    for i, m in enumerate(messages):
        if i in to_clear and m.get("content") != CLEARED_PLACEHOLDER:
            # 复制一份再改，不要原地修改调用方的数据
            m = dict(m)
            m["content"] = CLEARED_PLACEHOLDER
        cleaned.append(m)
    return cleaned


def estimate_tokens(messages: list) -> int:
    """
    粗略估算 token 数。中文约 1 字 ≈ 1 token，英文约 4 字符 ≈ 1 token。
    生产环境请用 tiktoken 精确计算，这里为了教学不引入额外依赖。
    """
    total_chars = sum(len(str(m.get("content") or "")) for m in messages)
    return total_chars // 2  # 中英混排的保守估计
```

### 效果演示

```python
messages = [
    {"role": "system", "content": "你是代码助手"},
    {"role": "user", "content": "重构这个项目"},
    # ... 中间 20 轮工具调用，每次 read_file 返回 3000 行 ...
]

print("清理前:", estimate_tokens(messages))   # 例如 48000
messages = clear_stale_tool_results(messages)
print("清理后:", estimate_tokens(messages))   # 例如 6500
```

### 三条实践准则

1. **占位符要说明"可以重新取"** —— 否则模型会以为数据不存在，开始瞎编。
2. **不要清理最近几轮** —— 模型可能正在基于它做多步推理。
3. **保留结构** —— `tool_call_id` 的配对关系不能断。

---

## 10.4 手段二：压缩（Compaction）

清理只能扔掉工具输出。当**整段对话**都逼近窗口上限时，就需要压缩：

> 把接近上限的对话总结成一份高保真摘要，然后用这份摘要**开启一个新的上下文窗口**。（[来源](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）

Claude Code 的做法是：保留架构决策、未解决的 bug、实现细节，丢弃冗余的工具输出和消息，然后带着压缩后的上下文 **加上最近访问的 5 个文件** 继续工作。

### 压缩最难的地方：留什么、丢什么

官方给了一条非常具体的调优路径：

> **先最大化召回（recall），再优化精确率（precision）。**
> 先确保压缩提示词能抓住轨迹里每一条相关信息，然后再迭代删掉多余内容。

为什么是这个顺序？因为**过度压缩造成的损失是不可逆的** —— 有些细节当时看着不重要，二十步之后才发现是关键。宁可先啰嗦，再精简。

### 完整代码

```python
# compaction.py —— 上下文压缩
import os

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.2-sol")

# 压缩提示词：注意它是"替换"默认总结逻辑，不是补充
COMPACT_PROMPT = """请把下面这段 Agent 工作轨迹压缩成一份交接摘要。
下一个 Agent 将只读到这份摘要，然后继续工作，所以摘要必须能独立支撑后续决策。

必须保留：
1. 用户的原始目标，以及所有明确约束（例如"不要修改某文件"）
2. 已经做出的架构决策，以及做这个决策的理由
3. 已完成的工作清单（具体到文件名 / 函数名）
4. 未解决的问题、已知 bug、待办事项
5. 关键的量化事实（数字、路径、ID、版本号），必须逐字保留

必须丢弃：
1. 工具的原始输出（文件全文、长列表、日志）
2. 已经被推翻的中间设想
3. 寒暄和重复表述

输出格式：
## 目标与约束
## 已完成
## 关键决策
## 待办与风险
## 关键事实
"""


def compact(messages: list, keep_recent: int = 6) -> list:
    """
    压缩历史，保留最近 keep_recent 条消息的原文。

    保留最近几条的原因：模型往往正在一个多步动作中间，
    把最后几步也压掉会让它"断片"。
    """
    if len(messages) <= keep_recent + 2:
        return messages  # 太短，不值得压缩

    system_msgs = [m for m in messages if m.get("role") == "system"]
    history = [m for m in messages if m.get("role") != "system"][:-keep_recent]
    recent = [m for m in messages if m.get("role") != "system"][-keep_recent:]

    # 把历史铺平成纯文本交给模型总结
    transcript = "\n".join(
        f"[{m.get('role')}] {str(m.get('content') or '')[:4000]}" for m in history
    )

    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": COMPACT_PROMPT},
            {"role": "user", "content": transcript},
        ],
    )
    summary = resp.choices[0].message.content

    # 用一条 user 消息承载摘要，避免污染 system 角色
    return system_msgs + [
        {"role": "user", "content": f"【前序工作交接摘要】\n{summary}\n\n请在此基础上继续。"}
    ] + recent
```

### 什么时候触发压缩？

**不要用一个写死的 token 阈值。** 官方建议按"接近模型上限的程度"来判断，而不是固定数字。

一个比固定阈值更合理的经验规则：

> 当**陈旧工具输出**开始主导最近的对话，而不是新的推理时，就该压缩了。

```python
def should_compact(messages: list, window_limit: int, headroom: float = 0.25) -> bool:
    """
    留出 headroom 比例的余量再触发，避免压到一半就没空间了。
    压缩本身也要消耗一次模型调用和输出空间。
    """
    used = estimate_tokens(messages)
    return used > window_limit * (1 - headroom)
```

### 压缩 vs 清理，别搞混

| | 清理（Clearing） | 压缩（Compaction） |
|---|-----------------|-------------------|
| 动作 | 整块丢弃工具结果 | 把全部内容重写成摘要 |
| 信息 | 没了，要用得重新取 | 实质保留，逐字细节丢失 |
| 成本 | 几乎为零 | 一次额外的模型调用，通常是同步阻塞 |
| 何时用 | **默认先做这个** | 清理之后仍然逼近上限时 |

---

## 10.5 手段三：结构化记事（Structured Note-taking）

前两个手段都在"减法"。记事是**把信息挪到上下文之外**：

> Agent 定期把笔记写到上下文窗口之外的持久存储，之后需要时再取回来。（[来源](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）

Claude Code 的 todo 列表就是这个模式。Anthropic 举过一个很有意思的例子：一个玩宝可梦的 Claude Agent，靠这个模式在数千个游戏步骤、多次上下文重置之间，准确维护了目标、已探索区域和战斗策略的记录。

### 完整代码

```python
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
```

### 把它做成 Agent 的一个工具

```python
@mcp.tool()   # 用第9章的 MCP 写法暴露出去；不用 MCP 就直接注册进第6章的映射表
def update_progress(done: str = "", next_step: str = "", fact: str = "") -> str:
    """
    更新工作进度。每完成一个子任务就调用一次。
    done: 刚完成的事情；next_step: 接下来要做的事；fact: 需要长期记住的关键事实。
    """
    notes = ProgressNotes()
    if done:
        notes.data["done"].append(done)
    if next_step:
        notes.data["doing"] = next_step
    if fact:
        notes.data["facts"].append(fact)
    notes.save()
    return "进度已记录"
```

**写入详细、读取精简** —— 这八个字是记事模式的全部精髓。

---

## 10.6 手段四：子代理隔离（Sub-agent Isolation）

前三个手段都在管理**一个 Agent 自己**的上下文。子代理是釜底抽薪：

> 让专门的子代理在**干净的上下文窗口**里处理聚焦的任务。主代理只管高层计划，子代理去做深度技术工作。
> 子代理可能烧掉几万 token 探索，但**只返回 1000–2000 token 的浓缩摘要**。（[来源](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）

关键区别：

> **压缩是有损的，隔离不是。** 主代理的上下文**从来没装过**那些探索过程，所以不存在"丢失"。

![子代理隔离](../assets/fig-16-subagent-isolation.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
主代理上下文（干净）
├── 计划：先摸清依赖，再改接口，最后补测试
├── 子代理A 返回：「12 个文件引用了旧函数，清单如下…」（800 token）
└── 子代理B 返回：「测试覆盖缺口在 X、Y 两处」（400 token）

子代理A 自己的上下文（用完即弃）
└── 37 次 grep、19 次 read_file，共 42000 token —— 主代理一个都没看见
```

</details>

### 完整代码

```python
# subagent.py —— 子代理隔离
import os

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.2-sol")

# 子代理的系统提示：最重要的是"输出形状"的硬约束
WORKER_SYSTEM = """你是一个只读研究助手。工作到能回答问题为止，然后停下。

严格按以下格式回复：
FINDINGS:
- 每条发现一行，附上来源文件或命令
UNCERTAIN:
- 无法确认的事项

硬性限制：
- 全文不超过 400 字
- 禁止粘贴文件原文
- 禁止反问，缺信息就写进 UNCERTAIN
"""


def run_subagent(task_spec: str, tools: list, tool_executor, max_turns: int = 12) -> str:
    """
    在独立上下文里跑一个子任务，只把结论带回主代理。

    注意 messages 是函数内的局部变量 —— 这就是"隔离"的物理实现。
    主代理的消息列表完全不受影响。
    """
    messages = [{"role": "user", "content": task_spec}]   # 全新上下文

    for _ in range(max_turns):
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": WORKER_SYSTEM}] + messages,
            tools=tools,
        )
        msg = resp.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            return msg.content   # 只返回这段浓缩结论

        for call in msg.tool_calls:
            result = tool_executor(call.function.name, call.function.arguments)
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": str(result)}
            )

    return "UNCERTAIN: 子代理达到轮次上限，未能得出确定结论"
```

### 什么任务适合丢给子代理

| 适合 ✅ | 不适合 ❌ |
|--------|----------|
| "找出所有引用了这个废弃函数的文件" | "结合我们刚才讨论的全部内容，判断这笔退款该不该批" |
| "调研三个候选方案的优缺点" | 需要主代理逐步参与推理的决策 |
| 边界清晰、可独立回答的子问题 | 需要共享大量对话状态的任务 |

判断标准一句话：**这个子问题能不能在不影响主代理逐步推理的前提下，独立回答完？**

### 别忘了抑制"过度分包"

新模型有个反方向的毛病：**太爱开子代理**。官方文档明确提醒，模型可能在本该直接 `grep` 一下的场景里也去开子代理，反而更慢更贵。（[来源](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)）

在系统提示里加一段抑制规则：

```text
子代理使用规则：
- 任务可并行、需要隔离上下文、或属于互不共享状态的独立工作流时，才使用子代理。
- 简单任务、顺序操作、单文件修改、需要跨步骤保持上下文的任务，直接自己做，不要委派。
```

---

## 10.7 进阶：跨上下文窗口接力

压缩解决"一次会话内"的问题。但如果任务要跑几个小时、跨越几十个上下文窗口呢？

Anthropic 在长时运行 Agent 的实践里发现，**光有压缩不够**，会出现两种典型失败：（[来源](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)）

1. **想一口吃成胖子**：试图一次做完整个应用，结果上下文耗尽时功能做了一半、也没记录，下一个会话只能靠猜。
2. **误判已完成**：后来的 Agent 环顾四周，看到已经有进展了，就宣布"任务完成"。

他们的解法是两段式：

| 角色 | 职责 |
|------|------|
| **初始化 Agent** | 第一个会话专门搭环境：生成 `init.sh`、建立 `progress.txt` 进度日志、打一个初始 git commit |
| **编码 Agent** | 之后每个会话只做**增量进展**，并在结束时留下结构化更新，把环境留在"可以合并进主干"的干净状态 |

核心洞察：**让新 Agent 能靠"进度文件 + git 历史"迅速搞清楚现在到哪一步了。** 这和好工程师每天做的事一模一样。

### 落到本教程的实现

```python
# session_bootstrap.py —— 每个新会话的开场提示
BOOTSTRAP_PROMPT = """你正在接手一个进行中的项目，这是一个全新的上下文窗口。

开始工作前，必须依次完成：
1. 读取 agent-progress.md，了解目标、已完成、待办
2. 运行 git log --oneline -10，了解最近的改动
3. 运行测试，确认当前环境是干净的

工作规则：
- 本次会话只推进【一个】待办项，不要试图一次做完全部
- 结束前必须：更新 agent-progress.md、跑通测试、提交一次 git commit
- 不要因为"看起来差不多了"就宣布任务完成，以待办清单为准

关于上下文：你的上下文会在接近上限时自动压缩，你可以持续工作。
不要为了省 token 而提前收工；接近上限时先把进度写入 agent-progress.md。
"""
```

最后那段"关于上下文"的说明不是可有可无的。官方文档专门提醒：**如果不告诉模型上下文会被自动压缩，它可能会在接近上限时自作主张地提前结束任务。**（[来源](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)）

---

## 10.8 四种手段怎么选

| 手段 | 解决什么 | 代价 | 什么时候用 |
|------|---------|------|-----------|
| **工具结果清理** | 陈旧输出占地方 | 几乎为零 | **默认常开** |
| **压缩** | 整段对话逼近上限 | 一次模型调用 + 逐字细节丢失 | 清理后仍然吃紧 |
| **结构化记事** | 跨会话、跨重置的连续性 | 需要维护文件和读写工具 | 有明确里程碑的迭代开发 |
| **子代理隔离** | 探索性任务的上下文爆炸 | 协调复杂度、额外调用 | 边界清晰、可并行的研究/检索 |

官方给的选型直觉：

- **压缩**适合需要大量来回交互的任务，能维持对话流；
- **记事**适合有清晰里程碑的迭代开发；
- **多代理架构**适合并行探索有回报的复杂研究与分析。

（[来源](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)）

### 顺带一提：渐进式披露

同样的思路也用在工具/技能的加载上。Agent Skills 规范采用分级加载：启动时只把每个技能的名字和描述（约 100 token）放进系统提示；任务匹配上了才加载完整的 `SKILL.md`（建议 5000 token 以内）；脚本和参考资料按需再读。（[来源](https://github.com/agentskills/agentskills)）

这和第9章"别把所有东西都做成 Tool"是同一个道理：**上下文是预算，不是仓库。**

---

## 10.9 踩坑记录

**坑1：直接删掉 `role="tool"` 消息，API 报错**

OpenAI 格式要求每个 `tool_call_id` 都有配对的工具消息。要**替换内容**，不要删消息。

**坑2：压缩提示词写得太笼统，关键数字丢了**

"请总结对话"这种提示词会把版本号、路径、ID 全概括掉。必须像 10.4 那样**逐项列出要保留什么**，并强调量化事实逐字保留。

**坑3：压缩太激进，二十步后才发现丢了关键约束**

遵循"先召回、后精确"的调优顺序。宁可摘要长一点。

**坑4：子代理返回了一大坨原文**

必须在子代理的系统提示里写死输出格式和字数上限，并明确"禁止粘贴文件原文"。否则隔离就白做了。

**坑5：模型什么都往子代理丢，反而更慢**

加 10.6 末尾那段抑制规则。

**坑6：新会话的 Agent 看到有进展就宣布完工**

用 10.7 的开场提示，把"完成"的判据绑定到待办清单，而不是模型的主观印象。

---

## 10.10 动手练习

### 练习1：给第5章的 Agent 加上清理（难度：简单）

把 `clear_stale_tool_results` 接进第5章的短期记忆管理，对比清理前后一次 20 轮对话的 token 估算值。

### 练习2：调优压缩提示词（难度：中等）

准备一段包含 5 个关键数字的对话轨迹，分别用"请总结对话"和 10.4 的完整提示词做压缩，统计各保留了几个数字。再自己迭代一版，目标是全部保留且总长度更短。

### 练习3：实现进度接力（难度：困难）

用 `ProgressNotes` + `BOOTSTRAP_PROMPT` 改造第7章的 Plan-and-Solve Agent，让它能在**中途强制重启进程**后，从 `agent-progress.md` 恢复并继续未完成的计划。

验收标准：重启后不重复已完成的步骤，也不跳过未完成的步骤。

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：在每次调 LLM 前调用清理函数；用 len(json.dumps(messages)) 粗估 token，对比清理前后。
- **练习2**：先把 5 个数字写成答案键，再逐条核对两版压缩各保留几个；迭代方向是“逐项列保留清单 + 量化事实逐字保留”。
- **练习3**：每步完成后落盘 ProgressNotes；重启先读 agent-progress.md 并注入 BOOTSTRAP_PROMPT；验收重点是“不重做已完成步骤”。

</details>


---

## 10.11 小结

| 知识点 | 核心内容 |
|--------|---------|
| **注意力预算** | 上下文是工作台不是硬盘，长了会摊薄注意力 |
| **污染主因** | 陈旧的工具返回值，不是用户指令 |
| **清理** | 最轻量，替换内容而非删消息，默认常开 |
| **压缩** | 整段重写为摘要，先保召回再优精确 |
| **记事** | 写入详细、读取精简，落到磁盘文件 |
| **隔离** | 子代理烧几万 token，只回 1–2 千 token |
| **接力** | 初始化 Agent + 进度文件 + git 历史 |

一句话总结本章：

> **上下文工程不是想办法塞进更多东西，而是决定什么东西不配留在台面上。**

---

## 下一章预告

到这里，你已经能徒手搭出一个有工具、有记忆、会规划、能长跑的 Agent 了。

那么问题来了：**既然都懂了，为什么还要用框架？2026 年这么多框架，到底该选哪个？**

在 **第11章：2026 Agent 框架全景与选型** 中，我们将：
- 看清 LangGraph、OpenAI Agents SDK、Claude Agent SDK、Microsoft Agent Framework、Google ADK 等主流框架的定位差异
- 理解 AutoGen 归档这类"生态变动"对你选型的影响
- 给出一套按场景选型的方法，而不是背排行榜

---

> 上一章：[第9章：MCP —— 让工具即插即用](../09-mcp/README.md)
>
> 下一章：[第11章：2026 Agent 框架全景与选型](../11-frameworks-2026/README.md)
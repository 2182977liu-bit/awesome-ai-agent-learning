# 第14章：LangGraph 实战 —— 把 Agent 画成一张可以停下来的图

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（原创 + 一手核对）**
> 本章的讲解、代码、踩坑记录与练习均为作者原创；涉及版本号、API 行为与官方推荐的表述，均已对照 LangGraph 官方文档、GitHub Releases 与 PyPI 包元数据核对，并在 **Python 3.12.11 + langgraph 1.3.4** 上实际运行验证（2026-12-17）。
>
> | 来源 | 用途 |
> |------|------|
> | [LangGraph 官方文档：Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) | State / Node / Edge / Reducer / 超步（super-step）的官方定义 |
> | [LangGraph 官方文档：Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | checkpointer、`thread_id`、`InMemorySaver` 只存内存、生产用 `PostgresSaver` / `SqliteSaver` |
> | [LangGraph 官方文档：Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) | `interrupt()` / `Command(resume=...)`、节点恢复时从头重跑、`version="v2"` 下的 `GraphOutput` 与流式块结构 |
> | [LangGraph Releases](https://github.com/langchain-ai/langgraph/releases) · [PyPI：langgraph](https://pypi.org/project/langgraph/) | 1.3.4 发布（2026-12-16）、`requires_python >= 3.11`、依赖版本；1.3.4 弃用同步路径的 `step_timeout`（[PR #10205](https://github.com/langchain-ai/langgraph/pull/10205)）；1.3.5（2026-12-18）随 prebuilt 1.2.0，ToolNode 把 tool call 名写入 config（[PR #10192](https://github.com/langchain-ai/langgraph/pull/10192)）；1.3.6（2026-12-22）随 checkpoint 4.4.2：TranscriptChannel 每 entry 自带搜索文本（[PR #10282](https://github.com/langchain-ai/langgraph/pull/10282)）、channel 切换保留线程消息（[PR #10221](https://github.com/langchain-ai/langgraph/pull/10221)），checkpoint 下限升至 >=4.4.2 |
> | [LangGraph 迁移指南：Migrating from LangGraph v0](https://docs.langchain.com/oss/python/migrate/langgraph-v1) | `prebuilt.create_react_agent` 已弃用、官方指向 `langchain.agents.create_agent` |
> | [PyPI：langgraph-checkpoint-sqlite](https://pypi.org/project/langgraph-checkpoint-sqlite/) · [langgraph-checkpoint-postgres](https://pypi.org/project/langgraph-checkpoint-postgres/) | 持久化 checkpointer 的独立包名与版本（2026-12-17 实测：3.2.0 / 3.3.0，均要求 Python 3.11+） |
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 14.1 先问一句：手写的循环什么时候不够用

[第4章](../04-first-agent/README.md)里，我们用几十行 Python 手写了一个 ReAct 循环：`while` 里调模型、执行工具、把结果塞回消息列表，直到模型不再要工具。那套代码现在还能跑，而且足够透明。

LangGraph 不是来取代它的，而是来解决手写循环迟早会遇到的四件事：

| 需求 | 手写 `while` 循环（第4章） | LangGraph 给你什么 |
|------|----------------------|------------------|
| 多轮工具调用 | 自己写 `while` 和 `messages` | 循环就是图里的边，流程一眼能画出来 |
| 中途停下来等人批准 | 自己存状态、自己写恢复逻辑 | `interrupt()` + checkpointer |
| 进程重启后接着跑 | 自己把状态序列化到文件/数据库 | checkpointer + `thread_id` |
| 多个分支并行 | 自己开线程/协程再合并 | 同一超步（super-step）内的并行节点 |
| 看清每一步在干什么 | 自己 `print` | `stream(stream_mode=..., version="v2")` |

一句话定位：**LangGraph 是低层编排框架与运行时**——它不替你写 prompt，也不绑死模型提供商，提供的是"**图 + 状态 + 持久化 + 中断 + 流式**"这几块基础设施。

所以判断标准很简单：

- 流程是一条直线、跑完即弃 → 第4章的手写循环更简单，不必上框架；
- 流程里有循环、要暂停等人、要断点续跑、要给多个会话各存一份记忆 → 读下去。

---

## 14.2 环境准备与版本

- **Python 必须 3.11+**。PyPI 元数据实测：`langgraph` 1.3.x 的 `requires_python` 为 `>=3.11`（1.3.0 起移除了 Python 3.10 支持，详见 [第11章 11.3](../11-frameworks-2026/README.md)）。
- **截至 2026-12-24，PyPI 上最新版本是 `langgraph` 1.3.6**（2026-12-22 发布，GitHub Releases 与 PyPI 元数据实测）。它依赖 `langchain-core>=1.4.7`、`langgraph-checkpoint>=4.4.2`、`langgraph-prebuilt>=1.2.0`、`langgraph-sdk>=0.4.16`——与 1.3.5 相比 **checkpoint 下限从 4.4.1 提高到 4.4.2**。1.3.6 随 `langgraph-checkpoint` 4.4.2 一同发布，相对 1.3.5 的变更除发布提交外有两条，均关于 TranscriptChannel（见第11章 11.3）：每个 entry 可自带搜索文本（[PR #10282](https://github.com/langchain-ai/langgraph/pull/10282)，checkpoint 4.4.2 亦含此项）；线程的 channel 切换为 TranscriptChannel 或从它切走时保留该线程的消息（[PR #10221](https://github.com/langchain-ai/langgraph/pull/10221)）。**本章示例仍 pin 1.3.4 且已实测**（见下）；升级到 1.3.6 时注意 checkpoint 下限变为 4.4.2。

```bash
# 示例 1 和示例 2 只需要 langgraph 本体
pip install langgraph==1.3.4

# 示例 3 要接真实模型，再加一个模型客户端（与 OpenAI 兼容接口通用）
pip install langgraph==1.3.4 langchain-openai
```

> **验证说明（诚实交代）**：本章示例 1、示例 2 已在 Python 3.12.11 + langgraph 1.3.4 上实际运行，输出就是下面各节贴的"预期输出"。示例 3 **只用脚本化的假模型替换了 `ChatOpenAI` 后跑通同一张图**，作者**没有用真实模型联网调用**——要跑它，请自行配置 `API_KEY` / `BASE_URL` / `MODEL`（协议见 [code/README.md](../../code/README.md)）。

### 1.3.4 的一个小变化：同步路径的 `step_timeout` 被弃用

[PR #10205](https://github.com/langchain-ai/langgraph/pull/10205)（2026-12-16 合入，随 1.3.4 发布）指出：同步的 `invoke()` / `stream()` 无法中途停掉一个已经在跑的节点（Python 线程启动后不能强行取消），只能等节点返回后才抛 `TimeoutError`。因此 1.3.4 对**设置了 `step_timeout` 的同步 `invoke()` / `stream()`** 发出 `LangGraphDeprecatedSinceV13` 警告，要求改用能取消异步节点的 `ainvoke()` / `astream()`；1.4 起同步路径将直接报错。异步路径不受影响，也不会发这个警告。

---

## 14.3 四个概念：State、Node、Edge、Reducer

### State（状态）：一张强类型的共享便签

State 用 `TypedDict` 定义，每个字段就是一个**通道（channel）**。节点不直接改它，而是返回"要更新的字段"，由运行时按通道规则合并。

### Reducer（归并函数）：决定"新值和旧值怎么合并"

没有 reducer 的字段，默认规则是**后写覆盖**；用 `Annotated[类型, 函数]` 可以换掉规则。最常见的两个：

```python
from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class State(TypedDict):
    messages: Annotated[list, add_messages]            # reducer：追加消息（并把 dict 转成消息对象）
    log: Annotated[list, lambda old, new: old + new]   # reducer：拼接两个列表
    tries: int                                         # 没有 reducer：整值覆盖
```

### Node（节点）：一个普通函数

接收当前状态、返回一个"部分更新"字典；不需要把整个状态都返回。

### Edge（边）：决定下一步去哪

- `add_edge(a, b)`：普通边，执行完 `a` 就去 `b`；
- `add_conditional_edges(a, 路由函数, {...})`：条件边，路由函数只读状态、返回下一个节点名；
- `START` / `END`：两个特殊常量节点，分别代表图的入口和出口。

### 超步（super-step）：并行节点共享一轮

官方文档说得很清楚：LangGraph 采用 Google Pregel 风格的**消息传递**，按离散的**超步**推进——**并行运行的节点共享同一个超步，顺序执行的节点使用不同超步**。

这带来一个很实际的后果：同一超步里两个并行节点如果写了**同一个没有 reducer 的 key**，运行时不知道该听谁的，会直接报错。在 langgraph 1.3.4 上实测：

```text
InvalidUpdateError: At key 'step': Can receive only one value per step. Use an Annotated key to handle multiple values.
```

解决办法只有两个：给这个 key 配一个 reducer（比如 `lambda old, new: old + new`），或者别让两个并行分支写同一个 key。

---

## 14.4 示例 1：第一个图（不用 API Key）

下面这张图模拟"起草 → 检查 → 不满意就打回重写"的小循环，**不调用任何大模型**，只依赖 `langgraph` 本体，直接 `python` 就能跑。

```python
# 01_min_graph.py —— 不调用任何大模型的最小 LangGraph 图
# 依赖：pip install langgraph==1.3.4（要求 Python 3.11+）
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


# 1. 定义状态：每个字段都是一个"通道"（channel）
#    messages 用 add_messages 做 reducer（追加消息）；tries 没有 reducer，默认整值覆盖
class State(TypedDict):
    messages: Annotated[list, add_messages]
    tries: int


# 2. 节点就是普通函数：接收当前状态，返回"要更新的字段"（不需要返回全部字段）
def draft(state: State) -> dict:
    tries = state["tries"] + 1
    return {
        "messages": [{"role": "assistant", "content": f"第 {tries} 版草稿"}],
        "tries": tries,
    }


# 3. 条件边的路由函数：只读状态、返回"下一个节点名"，不修改状态
def check(state: State) -> str:
    return "accept" if state["tries"] >= 2 else "retry"


def accept(state: State) -> dict:
    return {"messages": [{"role": "assistant", "content": "通过"}]}


# 4. 建图：节点 + 边（START / END 是两个特殊节点）
builder = StateGraph(State)
builder.add_node("draft", draft)
builder.add_node("accept", accept)
builder.add_edge(START, "draft")
builder.add_conditional_edges("draft", check, {"retry": "draft", "accept": "accept"})
builder.add_edge("accept", END)

# 5. 编译：不传 checkpointer 时就是一张"跑完就忘"的图
graph = builder.compile()

if __name__ == "__main__":
    inputs = {"messages": [{"role": "user", "content": "写一句口号"}], "tries": 0}

    # 6. 用 version="v2" 的流式格式观察每一步：块是 {"type", "ns", "data"} 三段式
    for chunk in graph.stream(inputs, stream_mode="updates", version="v2"):
        for node, update in chunk["data"].items():
            print(f'[{chunk["type"]}] 节点 {node} 返回的字段：{list(update.keys())}')

    # 7. 再跑一次拿最终状态（没传 version，默认是 v1，invoke 直接返回状态字典）
    final = graph.invoke(inputs)
    print("最终消息：", [m.content for m in final["messages"]])
    print("循环次数 tries：", final["tries"])
```

**预期输出**（langgraph 1.3.4 实测）：

```text
[updates] 节点 draft 返回的字段：['messages', 'tries']
[updates] 节点 draft 返回的字段：['messages', 'tries']
[updates] 节点 accept 返回的字段：['messages']
最终消息： ['写一句口号', '第 1 版草稿', '第 2 版草稿', '通过']
循环次数 tries： 2
```

几个值得停一下的细节：

- `draft` 被调用了**两次**，因为条件边的路由函数 `check` 第一次返回 `"retry"`，把流程绕回了 `draft`。**循环是图的一部分**，不用写 `while`。
- 节点只返回自己改动的字段；`messages` 按 `add_messages` 追加，`tries` 按默认规则覆盖。
- 最后的 `final["messages"]` 里每条都是消息对象（`HumanMessage` / `AIMessage`），所以用 `.content` 取文本——这是从第4章的"字典消息"迁移过来最容易踩的坑，14.9 节还会再说。
- 流式块长成 `{"type": "updates", "ns": (), "data": {...}}`，这就是 `version="v2"` 的统一格式（14.8 节细讲）。

---

## 14.5 持久化：checkpointer 与 `thread_id`

示例 1 的图"跑完就忘"——因为没给 `compile()` 传 checkpointer。想让状态留下来（多轮记忆、断点续跑、中断恢复都靠它），只需要两步：

1. `builder.compile(checkpointer=InMemorySaver())`；
2. 每次调用传 `config={"configurable": {"thread_id": "某个会话 ID"}}`。

`thread_id` 相当于**存档位**：同一个 `thread_id` 会读回同一份状态，换一个 `thread_id` 就是全新的会话。

关于 checkpointer 选型的三个事实（官方 Persistence 文档 + 实测）：

- `InMemorySaver` 和 `MemorySaver` 在 1.3.4 里是**同一个类**（实测 `MemorySaver is InMemorySaver` 为 `True`），日常读写用它最方便；
- 但两者都**存在内存里，进程重启即丢**（官方文档原话："MemorySaver and InMemorySaver store checkpoints in RAM. When the process restarts, all checkpoints are lost."），只适合学习和测试；
- 生产环境换官方提供的持久化实现：`SqliteSaver`（PyPI 包 `langgraph-checkpoint-sqlite`，2026-12-17 实测最新 3.2.0）或 `PostgresSaver`（`langgraph-checkpoint-postgres`，最新 3.3.0），都是独立安装的包，均要求 Python 3.11+。

---

## 14.6 示例 2：人机协作 —— `interrupt()` 与 `Command(resume=...)`

"工具要删文件了，先停下来问人"——这是 Agent 落地时最常见的需求。LangGraph 的做法是：节点里调用 `interrupt(负载)` 把图**挂起**，把人回答的值用 `Command(resume=值)` 送回来，`interrupt()` 的返回值就是那个回答。

```python
# 02_checkpoint_interrupt.py —— 持久化 + 人机协作中断
# 依赖：pip install langgraph==1.3.4（要求 Python 3.11+），不需要 API Key
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command, interrupt


class State(TypedDict):
    messages: Annotated[list, add_messages]
    log: Annotated[list, lambda old, new: old + new]  # 自定义 reducer：拼接两个列表


def draft(state: State) -> dict:
    return {
        "messages": [{"role": "assistant", "content": "草稿：早睡早起身体好。"}],
        "log": ["draft 执行 1 次"],
    }


def review(state: State) -> dict:
    # ⚠️ interrupt() 之前的所有代码，在图恢复时都会重新执行一遍（官方文档："the node re-runs from the beginning on every resume"）
    #    所以这里不要放"发邮件""扣款"这类不能重复的副作用
    print("  [review] 进入节点（首次执行 + 每次恢复都会打印这一行）")
    decision = interrupt({"question": "是否批准这份草稿？", "draft": state["messages"][-1].content})
    return {
        "messages": [{"role": "assistant", "content": f"审批结果：{decision}"}],
        "log": [f"review 收到：{decision}"],
    }


builder = StateGraph(State)
builder.add_node("draft", draft)
builder.add_node("review", review)
builder.add_edge(START, "draft")
builder.add_edge("draft", "review")
builder.add_edge("review", END)

# 关键：必须编译时带上 checkpointer，否则中断后无法恢复
graph = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    # thread_id 是这份会话状态的"存档位"：同一个 thread_id 会读回同一份状态
    config = {"configurable": {"thread_id": "doc-001"}}

    # 第一次运行：走到 interrupt() 停下
    first = graph.invoke(
        {"messages": [{"role": "user", "content": "帮我写一句健康口号"}], "log": []},
        config,
        version="v2",
    )
    # version="v2" 时 invoke 返回 GraphOutput：.value 是状态，.interrupts 是等待人工回答的负载
    print("停在哪个节点：", graph.get_state(config).next)
    print("等待人工回答：", [item.value for item in first.interrupts])

    # 人工回答后恢复：Command(resume=...) 的值会作为 interrupt() 的返回值送回节点
    second = graph.invoke(Command(resume="同意发布"), config, version="v2")
    print("恢复后 log：", second.value["log"])
    print("恢复后状态是否还在中断：", bool(second.interrupts))
```

**预期输出**（langgraph 1.3.4 实测）：

```text
  [review] 进入节点（首次执行 + 每次恢复都会打印这一行）
停在哪个节点： ('review',)
等待人工回答： [{'question': '是否批准这份草稿？', 'draft': '草稿：早睡早起身体好。'}]
  [review] 进入节点（首次执行 + 每次恢复都会打印这一行）
恢复后 log： ['draft 执行 1 次', 'review 收到：同意发布']
恢复后状态是否还在中断： False
```

注意 `[review] 进入节点` 这行**打印了两次**：第一次是真进入节点，第二次是恢复时节点**从头重跑**。这是 `interrupt()` 的官方规则（官方文档原话："the runtime restarts the entire node from the beginning—it does not resume from the exact line where interrupt was called"），也是它和"线程挂起"最大的区别。由此有四条纪律：

1. **必须带 checkpointer**。不带时第一次 `invoke` 也能停下并返回 `__interrupt__`，但恢复时会直接报错（1.3.4 实测：`RuntimeError: Cannot use Command(resume=...) without checkpointer`）。
2. **`interrupt()` 之前的代码会重跑**。打印了一次、发了一封邮件、扣了一笔钱——恢复时都会再来一遍。要么把副作用挪到 `interrupt()` 之后，要么保证它幂等。
3. **`Command(resume=值)` 的值就是 `interrupt()` 的返回值**，恢复后节点从 `interrupt()` 那一行继续往下走。
4. **`version="v2"` 下 `invoke` 返回 `GraphOutput`**：`.value` 是状态字典，`.interrupts` 是等待回答的负载元组（官方 Interrupts 文档明确写了这一点；默认的 v1 接口则是状态字典里的 `__interrupt__` 键）。想查"图停在哪个节点"，用 `graph.get_state(config).next`。

---

## 14.7 示例 3：接入真实模型 —— 用 StateGraph 手搭 ReAct 循环

示例 1、2 都没有模型。现在把第4章的 ReAct 循环用图重新搭一遍：`agent` 节点调模型，`tools` 节点跑工具，条件边决定"回模型"还是"结束"。

```python
# 03_react_graph.py —— 用 StateGraph 手搭一个会调用工具的 ReAct 循环
# 依赖：pip install langgraph==1.3.4 langchain-openai
# 需要环境变量：API_KEY / BASE_URL / MODEL（配置约定见 code/README.md）
import os
from typing import Annotated, TypedDict

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition


class State(TypedDict):
    messages: Annotated[list, add_messages]


@tool
def get_weather(city: str) -> str:
    """查询指定城市今天的天气（教学用固定数据，不联网）。"""
    return f"{city}：晴，22°C，东南风 2 级"


tools = [get_weather]

# 全项目统一的三个环境变量；ChatOpenAI 只是模型客户端，不用无参的 OpenAI 构造
model = ChatOpenAI(
    api_key=os.environ.get("API_KEY", "your-api-key"),
    base_url=os.environ.get("BASE_URL", "https://api.openai.com/v1"),
    model=os.environ.get("MODEL", "gpt-6.2-sol"),
    temperature=0,
).bind_tools(tools)


def call_model(state: State) -> dict:
    # 模型只负责"看消息、决定说还是调工具"，真正的循环由图的边来完成
    return {"messages": [model.invoke(state["messages"])]}


builder = StateGraph(State)
builder.add_node("agent", call_model)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "agent")
# tools_condition：最后一条消息带 tool_calls 时路由到 "tools"，否则路由到 "__end__"
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")  # 工具跑完回到模型，形成 ReAct 循环

# 带 checkpointer：同一个 thread_id 的多轮对话会自动带上历史消息
graph = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "weather-1"}}
    user_input = {"messages": [{"role": "user", "content": "上海今天天气怎么样？"}]}

    for chunk in graph.stream(user_input, config, stream_mode="updates", version="v2"):
        for node, update in chunk["data"].items():
            last = update["messages"][-1]
            tool_calls = getattr(last, "tool_calls", None)
            if tool_calls:
                print(f"节点 {node}：请求调用工具 {[c['name'] for c in tool_calls]}")
            else:
                print(f"节点 {node}：{last.content}")

    print("历史消息条数：", len(graph.get_state(config).values["messages"]))
```

**预期输出**（把 `ChatOpenAI` 换成脚本化假模型后的实测输出；真实模型的措辞会不同）：

```text
节点 agent：请求调用工具 ['get_weather']
节点 tools：上海：晴，22°C，东南风 2 级
节点 agent：上海今天晴，22°C。
历史消息条数： 4
```

跑之前确认三件事：装了 `langgraph` 和 `langchain-openai`；环境变量 `API_KEY` / `BASE_URL` / `MODEL` 已设置；你的模型支持 Function Calling（`bind_tools`）。

**为什么不用 `langgraph.prebuilt.create_react_agent`？** 因为在 langgraph 1.3.4 的源码里它挂着 `@deprecated` 装饰器，一调用就会发出 `LangGraphDeprecatedSinceV10` 警告（实测）：

```text
create_react_agent has been moved to `langchain.agents`. Please update your import to `from langchain.agents import create_agent`. Deprecated in LangGraph V1.0 to be removed in V2.0.
```

官方[迁移指南](https://docs.langchain.com/oss/python/migrate/langgraph-v1)也指向 `langchain.agents.create_agent`。而 `ToolNode` 和 `tools_condition` 这两个零件没有被弃用，本章手搭一遍正是为了让你看得见图里到底发生了什么；以后要用高层封装，按官方文档用 `create_agent` 即可。

---

## 14.8 流式输出：为什么本章示例都写 `version="v2"`

在 langgraph 1.3.4 里读函数签名可以看到：`invoke()` 和 `stream()` 的 `version` 参数**默认值仍是 `"v1"`**。两种格式的差别是实测过的：

| | `version="v1"`（默认） | `version="v2"`（本章示例显式传入） |
|---|---|---|
| `stream(stream_mode="updates")` 每次吐出 | `{"节点名": 更新}` | `{"type": "updates", "ns": (), "data": {"节点名": 更新}}` |
| `invoke()` 返回 | 状态字典；中断负载在 `__interrupt__` 键 | `GraphOutput`：`.value` 是状态、`.interrupts` 是中断负载元组 |
| values 块里的中断 | 无单独字段 | `values` 块带 `interrupts` 字段（官方 Interrupts 文档） |

`ns` 是命名空间元组（根图为空元组 `()`，子图会带上路径），`type` 就是 `stream_mode`（`updates` / `values` / `messages` 等）。**v2 把不同模式统一成同一套三段式结构**，消费流式结果时不用先判断模式再猜字典形状。

至于更老的 **v3 事件流**（`stream_events(version="v3")`）：从 1.3.3 起已经弃用、每次调用都会发出 `LangGraphDeprecatedSinceV13` 警告，官方计划在 1.4.0 移除，替代就是这一节的 `stream()` + `stream_mode` + `version="v2"`（细节见 [第11章 11.3](../11-frameworks-2026/README.md)）。本章不教 v3。

---

## 14.9 踩坑记录

1. **消息字段没配 `add_messages`，追加变覆盖**。直接把字段写成 `messages: list`，节点返回 `{"messages": ["a"]}` 会把旧列表整个替换掉：实测输入 `["seed"]` 连续经过两个节点后只剩 `["b"]`。正确做法是 `Annotated[list, add_messages]`；而且并行分支同时写一个没有 reducer 的 key 还会 `InvalidUpdateError`。
2. **`add_messages` 之后拿到的是消息对象，不是字典**。第4章手写循环里 `state["messages"][-1]["content"]` 是能用的；在 LangGraph 状态里会抛 `TypeError: 'AIMessage' object is not subscriptable`（实测）。改用 `state["messages"][-1].content`。
3. **`interrupt()` 之前放了副作用**。恢复时节点从头重跑，`interrupt()` 上方的代码会执行两次（示例 2 的打印行就是证据）。发通知、写数据库、扣款这类操作要么放到 `interrupt()` 之后，要么做成幂等。
4. **忘了 checkpointer**。第一次 `invoke` 照样能停在中断点，但恢复时直接 `RuntimeError: Cannot use Command(resume=...) without checkpointer`（实测）。别等到"恢复不了"才发现。
5. **不同会话共用 `thread_id`**。状态会串到别人身上；一个用户/一个任务一个 `thread_id`。
6. **照旧文档写了 `from langgraph.prebuilt import create_react_agent`**。1.3.4 会发 `LangGraphDeprecatedSinceV10` 警告，新代码请按官方迁移指南改用 `langchain.agents.create_agent`，或者像示例 3 那样用 `StateGraph` 手搭。
7. **在图上设置了 `step_timeout` 后又调用同步的 `invoke()` / `stream()`**。1.3.4 起发 `LangGraphDeprecatedSinceV13` 警告，官方要求改用 `ainvoke()` / `astream()`，1.4 起同步路径直接报错（PR #10205）。注意 `step_timeout` 不是 `invoke()` 的参数（1.3.4 实测：直接写 `graph.invoke(..., step_timeout=5)` 既不生效也不告警），它是 `Pregel` 的构造参数、在 `StateGraph` 路线下对应编译后图对象的 `step_timeout` 属性。

---

## 14.10 动手练习

### 练习1：改阈值、加分支（难度：简单）

把示例 1 的 `tries >= 2` 改成 `tries >= 3`，确认输出里 `draft` 出现三次；再加一个 `score` 字段（没有 reducer），让 `accept` 给它赋个值，观察最终状态里它是否存在。

### 练习2：连续两次中断（难度：中等）

在示例 2 的 `review` 节点里再调用一次 `interrupt()`，问"发布到哪个渠道？"，然后连续两次 `Command(resume=...)` 恢复，打印每次的返回值。请说明：为什么官方文档提醒不要在单个节点里写 `while True` + `interrupt()` 的循环？

（提示：官方 Interrupts 文档说，因为节点每次恢复都从头重跑，循环里的多次 `interrupt()` 会导致每次恢复都把之前的迭代重放一遍。同一个节点里的多个 `interrupt()` 按调用**先后顺序**与恢复值一一对应。）

### 练习3：把状态存到磁盘（难度：困难）

把示例 3 的 `InMemorySaver` 换成 `langgraph-checkpoint-sqlite` 的 `SqliteSaver`（先 `pip install langgraph-checkpoint-sqlite`）。跑一轮对话后结束进程，再启动一个新进程、用同一个 `thread_id` 问第二个问题，验证模型确实看到了上一轮的历史消息。

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：没有 reducer 的键默认被覆盖；观察 score 是否留在最终状态，体会“默认覆盖”与 Annotated reducer 的差别。
- **练习2**：两个 interrupt 按调用顺序对应两个 resume 值；节点每次恢复都从头重跑，所以 while 循环会重放历史迭代。
- **练习3**：SqliteSaver.from_conn_string("checkpoints.sqlite")；新进程用同一 thread_id；验证方式是看状态里 messages 是否带上了上一轮。

</details>


---

## 14.11 小结

| 知识点 | 核心内容 |
|--------|---------|
| 何时用 LangGraph | 流程有循环、要暂停等人、要断点续跑、要多会话隔离；直线流程手写即可 |
| State / Reducer | `TypedDict` 定义字段；无 reducer 后写覆盖，`Annotated[list, add_messages]` 追加消息 |
| 超步与并行 | 并行节点共享一个超步；写同一个无 reducer 的 key 会 `InvalidUpdateError` |
| 持久化 | `compile(checkpointer=InMemorySaver())` + `thread_id`；内存版重启即丢，生产用 SQLite/Postgres 包 |
| 人机协作 | `interrupt()` 挂起、`Command(resume=...)` 恢复；**节点恢复时从头重跑**，副作用要幂等 |
| 1.3 的接口变化 | `version="v2"` 三段式流式块与 `GraphOutput`；`create_react_agent` 与 v3 事件流已弃用；同步 `step_timeout` 1.3.4 起弃用 |

一句话总结：

> **图解决的是"流程可见、状态可存、暂停可续"；LangGraph 把这三点做成了一套 API。**

---

## 接下来学什么

- 回到[第11章 11.3](../11-frameworks-2026/README.md)，看 LangGraph 1.3 的版本变化与"按场景选型"
- 重读[第10章 上下文工程](../10-context-engineering/README.md)：图里的每个节点该看到多少上下文，由你决定
- 用[第13章 评估](../13-agent-evals/README.md)的方法给这张图写几条硬约束测试（例如"没有人工批准就不能进入发布节点"）
- 下一章：[第15章 Dify 与低代码平台](../15-dify/README.md) —— 代码优先的图 vs 拖拽式工作流，怎么取舍

---

> 上一章：[第13章：Agent 评估与可观测性](../13-agent-evals/README.md)
>
> 返回：[项目首页](../../README.md)
# 第9章：MCP —— 让工具即插即用

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（转译 + 整合）**
> 本章不是逐字翻译，而是把下列英文一手资料**重新组织、用中文重写**，并补充了作者自己的解释、类比和踩坑记录。
> 协议事实、版本号、字段名以官方规范为准；教学结构、代码注释、练习题为原创。
>
> | 来源 | 用途 | 许可 |
> |------|------|------|
> | [MCP 官方博客：The 2026-07-28 Specification](https://blog.modelcontextprotocol.io/posts/2026-07-28/) | 无状态内核、MRTR、头部路由、缓存、鉴权、Tasks、弃用政策 | 官方公告 |
> | [MCP 规范仓库](https://github.com/modelcontextprotocol/modelcontextprotocol) | 协议版本与方法名 | 见仓库 |
> | [MCP Python SDK README](https://github.com/modelcontextprotocol/python-sdk) | `MCPServer` / `Client` 代码写法 | MIT |
> | [MCP 加入 Agentic AI Foundation 公告](https://blog.modelcontextprotocol.io/) | 治理归属 | 官方公告 |
>
> 完整来源与改动说明见仓库根目录 [SOURCES.md](../../SOURCES.md)。

---

## 9.1 为什么第6章还不够

第6章我们手写了一套工具系统：定义 JSON Schema、写执行函数、维护 `工具名 → 函数` 的映射表。它能跑，但你应该已经感觉到三个痛点：

1. **工具不能复用**。你给 A 项目写的搜索工具，换到 B 项目要重新粘一遍代码、重新写一遍 Schema。
2. **工具和 Agent 绑死**。你的工具只有你自己的 Agent 能调。想让别人用？把整个 Python 文件发给他。
3. **每接一个外部系统就要写一次胶水代码**。接 GitHub 写一遍，接数据库写一遍，接内部 API 再写一遍。

这三个痛点的本质是同一个：**缺少一个"工具接口标准"**。

就像 USB 出现之前，每个厂商的鼠标、键盘、打印机都有自己的接口。USB 定义了统一的物理接口和协议之后，任何设备插到任何电脑上都能用。

**MCP（Model Context Protocol，模型上下文协议）就是 Agent 世界的 USB。**

它由 Anthropic 在 2024 年 11 月提出，2025 年 12 月被捐赠给 Linux Foundation 旗下新成立的 **Agentic AI Foundation（AAIF）**，从此不再是某一家公司的私有协议。（[来源](https://blog.modelcontextprotocol.io/)）

到 2026 年，MCP 已经是事实标准：官方 Tier 1 SDK 每月下载量接近 5 亿次，TypeScript 和 Python SDK 累计下载都突破了 10 亿次。（[来源](https://blog.modelcontextprotocol.io/posts/2026-07-28/)）

---

## 9.2 MCP 的三个角色

先建立心智模型。MCP 里有三个角色，别搞混：

![MCP 的三个角色](../assets/fig-14-mcp-roles.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
┌─────────────────────────────────────────────┐
│  Host（宿主）                                │
│  你用的那个 AI 应用：Claude Desktop / IDE /   │
│  你自己写的 Agent 程序                        │
│                                             │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│   │ Client A │  │ Client B │  │ Client C │  │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  │
└────────┼─────────────┼─────────────┼────────┘
         │             │             │
      MCP 协议      MCP 协议      MCP 协议
         │             │             │
    ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
    │ Server  │   │ Server  │   │ Server  │
    │ 文件系统 │   │ 数据库   │   │ GitHub  │
    └─────────┘   └─────────┘   └─────────┘
```

</details>

| 角色 | 是什么 | 谁来写 |
|------|--------|--------|
| **Host（宿主）** | 面向用户的 AI 应用，负责调 LLM、管上下文 | 应用开发者 |
| **Client（客户端）** | Host 内部的连接器，一个 Client 对应一个 Server | SDK 提供，你不用写 |
| **Server（服务器）** | 对外暴露能力的进程，比如"我能查数据库" | **本章你要写的就是这个** |

一个 Host 可以同时连多个 Server，每个连接由一个独立的 Client 维护。

### Server 能暴露三种东西

| 类型 | 含义 | 类比 | 谁决定用不用 |
|------|------|------|-------------|
| **Tools（工具）** | 可执行的操作，有副作用 | POST 接口 | **模型**决定调用 |
| **Resources（资源）** | 可读取的数据，只读 | GET 接口 | **应用/用户**决定加载 |
| **Prompts（提示模板）** | 预置的提示词模板 | 快捷指令 | **用户**主动触发 |

**新手最容易搞混的就是 Tools 和 Resources。** 记住一句话：

> 会改变世界的是 Tool，只是描述世界的是 Resource。

"执行一条 SQL"是 Tool；"读取表结构"是 Resource。

---

## 9.3 动手：15 行写一个 MCP Server

### 环境准备

MCP Python SDK 要求 **Python 3.11+**。（[来源](https://github.com/modelcontextprotocol/python-sdk)）

```bash
# 检查版本，低于 3.11 请先升级
python --version

# 安装 SDK（[cli] 额外装上 mcp 命令行工具，调试时很有用）
pip install "mcp[cli]"
```

### 完整代码

```python
# server.py —— 你的第一个 MCP Server
from mcp.server import MCPServer

# 创建一个 Server 实例，"Demo" 是它的名字，会显示在客户端里
mcp = MCPServer("Demo")


# @mcp.tool() 把这个函数注册成一个"工具"
# 注意：你不需要手写 JSON Schema！
# 类型注解 a: int, b: int 就是 Schema，docstring 就是工具描述
@mcp.tool()
def add(a: int, b: int) -> int:
    """把两个整数相加。适用于需要精确算术的场景，不要让模型自己心算。"""
    return a + b


# @mcp.resource() 注册一个"资源"，URI 里的 {name} 是模板参数
@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """按名字生成一句问候语。"""
    return f"你好，{name}！"
```

对照第6章，看看**少写了什么**：

| 第6章手写的东西 | MCP 里 |
|----------------|--------|
| 一大段 `{"type": "function", "function": {...}}` JSON Schema | 不用写，类型注解自动生成 |
| `tools_map = {"add": add}` 映射表 | 不用写，装饰器自动注册 |
| 参数校验代码 | 不用写，SDK 按注解校验 |
| 解析 `tool_calls`、拼 `role: "tool"` 消息 | 不用写，协议层处理 |

**这就是标准的价值：把重复的胶水代码沉淀到协议和 SDK 里。**

### 运行与调试

```bash
# 用官方 Inspector 打开，浏览器里可视化点选工具、填参数、看返回
mcp dev server.py
```

在 Inspector 里给 `add` 填 `a=1, b=2`，你会看到返回 `3`。

---

## 9.4 动手：写一个 Client 连上去

Server 写好了，怎么让 Agent 用？两步。

### 第一步：把 Server 跑成 HTTP 服务

```bash
mcp run server.py --transport streamable-http
# 默认监听 http://localhost:8000/mcp
```

### 第二步：用 Client 调用

```python
# client.py —— 用 MCP 客户端调用远程工具
import asyncio

from mcp import Client


async def main() -> None:
    # 传 URL 就是走 Streamable HTTP（生产部署用的传输方式）
    # async with 负责连接的建立和释放，不用手动管
    async with Client("http://localhost:8000/mcp") as client:
        # call_tool(工具名, 参数字典)
        result = await client.call_tool("add", {"a": 1, "b": 2})
        print(result.structured_content)  # {'result': 3}


asyncio.run(main())
```

预期输出：

```
{'result': 3}
```

### 把它接回第4章的 ReAct Agent

关键桥梁只有一句话：**把 MCP Server 的工具列表，转成 LLM 认识的 Function Calling 格式。**

```python
# bridge.py —— MCP 工具 → OpenAI Function Calling 格式
import asyncio
import json
import os

from openai import OpenAI
from mcp import Client

llm = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.2-sol")


async def run(user_question: str) -> str:
    async with Client("http://localhost:8000/mcp") as mcp_client:
        # 1) 从 MCP Server 拉取工具清单
        mcp_tools = await mcp_client.list_tools()

        # 2) 翻译成 LLM 认识的格式（这一步是唯一的胶水代码）
        llm_tools = [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description or "",
                    "parameters": t.inputSchema,
                },
            }
            for t in mcp_tools.tools
        ]

        messages = [{"role": "user", "content": user_question}]

        # 3) 熟悉的 ReAct 循环，和第4章一模一样
        for _ in range(10):
            resp = llm.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=llm_tools,
            )
            msg = resp.choices[0].message
            messages.append(msg)

            if not msg.tool_calls:
                return msg.content  # 没有工具调用 = 得出最终答案

            for call in msg.tool_calls:
                # 4) 唯一的区别：执行不再查本地映射表，而是转发给 MCP Server
                result = await mcp_client.call_tool(
                    call.function.name,
                    json.loads(call.function.arguments),
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": str(result.structured_content),
                    }
                )

        return "达到最大轮次，未能得出结论"


print(asyncio.run(run("1234 加 5678 等于多少？")))
```

**看懂这段代码，你就理解了所有 Agent 框架接 MCP 的原理** —— 它们做的都是这件事，只是包装得更漂亮。

---

## 9.5 2026-07-28 规范：MCP 变成了无状态协议

这是本章最重要、也是老教程里绝对没有的一节。

**2026 年 7 月 28 日发布的 `2026-07-28` 版本，是 MCP 自诞生以来最大的一次改版。** 核心变化一句话：

> MCP 从"双向有状态协议"变成了"请求/响应式无状态协议"。（[来源](https://blog.modelcontextprotocol.io/posts/2026-07-28/)）

### 为什么要这么改？

老版本（`2025-11-25`）里，客户端要先 `initialize` 握手，拿到一个 `Mcp-Session-Id`，后续请求都带着它。这在单机上没问题，一上生产就麻烦：

![MCP 无状态化：旧 vs 新](../assets/fig-15-mcp-stateless.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
【旧架构】                          【新架构】
                                  
  Client                            Client
    │                                 │
    ▼                                 ▼
 负载均衡（必须粘性会话）            负载均衡（普通轮询即可）
    │                                 │
    └──► Server 实例 1                ├──► Server 实例 1
                                      ├──► Server 实例 2
         ▲                            └──► Server 实例 3
         │
    共享 Session 存储                （不需要共享存储）
```

</details>

粘性会话 + 共享 Session 存储，是典型的"能跑但难运维"。改成无状态之后，MCP Server 就是一个普通的 HTTP 服务，怎么扩缩容都行。

### 具体改了什么

| 变化 | 说明 |
|------|------|
| **取消握手与会话** | `initialize` / `initialized` 和 `Mcp-Session-Id` 头都退休了。每个请求自带协议版本、客户端身份和能力，放在 `_meta` 里 |
| **可选的发现调用** | 想提前知道服务端能力，可以调 `server/discover`，但**不是必须的** |
| **头部路由** | 方法名和工具名放进 `Mcp-Method`、`Mcp-Name` 两个 HTTP 头，网关不用解 JSON 就能路由、限流、鉴权 |
| **列表可缓存** | `tools/list` 等响应带 `ttlMs` 和 `cacheScope`，客户端可以缓存工具目录，也能让上游 prompt 缓存保持稳定 |
| **MRTR 多轮往返** | 服务端中途要向用户要东西（确认、补参数），改为返回 `resultType: "input_required"`，客户端带着 `inputResponses` 重试原调用。不再需要一直挂着双向流 |
| **鉴权收紧** | 强制校验 RFC 9207 的 `iss` 参数；DCR（动态客户端注册）正式弃用，转向 CIMD（客户端元数据文档） |
| **Tasks 成为扩展** | 长任务移出核心，进入 `io.modelcontextprotocol/tasks` 扩展，用 `tasks/get` 轮询 |
| **正式弃用政策** | 最少 12 个月过渡期。Roots、Sampling、Logging 和老的 HTTP+SSE 传输被标记弃用，但仍能用一年 |

一个符合新规范的请求长这样（注意两个新头部和 `_meta`）：

```http
POST /mcp HTTP/1.1
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: search

{"jsonrpc":"2.0","id":1,"method":"tools/call",
 "params":{"name":"search","arguments":{"q":"otters"},
 "_meta":{"io.modelcontextprotocol/clientInfo":{"name":"my-app","version":"1.0"}}}}
```

### 无状态 ≠ 你的应用不能有状态

这是最容易误解的一点。官方给的建议很实在：

> 如果你的 Server 需要跨调用保持状态，**让工具显式返回一个句柄（handle），再让模型把它作为参数传回来**。

为什么这样更好？因为**模型看得见这个句柄**，能在多个工具之间自己串起来；而藏在传输层里的 session，模型完全看不见，出了问题也没法推理。

```python
# 推荐做法：状态显式化
@mcp.tool()
def open_dataset(path: str) -> str:
    """打开数据集，返回一个 dataset_id，后续查询请带上它。"""
    dataset_id = str(uuid.uuid4())
    _STORE[dataset_id] = load(path)   # 状态存在你自己的存储里
    return dataset_id


@mcp.tool()
def query_dataset(dataset_id: str, sql: str) -> list:
    """在指定数据集上执行查询。dataset_id 来自 open_dataset 的返回值。"""
    return _STORE[dataset_id].query(sql)
```

### 对你的实际影响

- **新项目**：直接用 `2026-07-28`。截至 2026-12-17，官方 Tier 1 名单为 TypeScript / Python / C# / Go / Rust / Ruby / Swift 七个（Swift 1.0.0 当日晋升），均承诺新规范发布当天即支持；旧文档里"Rust 处于 beta"的说法已过期。
- **老项目**：如果你依赖了 `Mcp-Session-Id`，这次是**破坏性变更**，需要迁移。官方 SDK 有迁移说明。
- **别再新写** Roots / Sampling / Logging 和 HTTP+SSE 传输，它们已进入弃用倒计时。

### 官方 SDK 跟进：Swift SDK 1.0 晋升 Tier 1（2026-12-17）

MCP 官方博客 2026-12-17 宣布 Swift SDK 1.0.0 晋升 Tier 1，与 TypeScript / Python / C# / Go / Rust / Ruby 同列；在两个被计分的规范版本（2025-11-25 与 2026-07-28）上 conformance 测试 100% 通过。Tier 1 的官方承诺：新规范发布当天即支持、issue 两个工作日内响应、关键 bug 一周内修复。

1.0.0 对 2026-07-28 的覆盖（据一手公告核对）：

- **无状态生命周期（SEP-2575）**：`server/discover`、每请求 `_meta`、`subscriptions/listen`、`StatelessHTTPServerTransport`。
- **多往返请求（SEP-2322）**：server 返回 `input_required`，client 用 sampling / elicitation / roots handler 应答；对旧规范 client 自动改发传统请求，同一 handler 新旧通用。
- **缓存提示（SEP-2549）与标准请求头（SEP-2243）**：`Mcp-Method` / `Mcp-Name` / `Mcp-Param-*`，网关可不解析 JSON 直接路由。
- **扩展**：Tasks（SEP-2663）、Skills（SEP-2640）、Server Cards（SEP-2127）、MCP Apps（SEP-1865，缺 View-Host bridge）；其中 Tasks / Skills / Server Cards 仍为 Beta，wire format 可能在小版本变化。
- **弃用（SEP-2577）**：Roots / Sampling / Logging 标记弃用，但在含它们的规范版本上仍可用。

实务提醒：该 SDK **不**按 inputSchema 校验工具参数，需在 handler 内自查；2024-11-05 至 2025-11-25 的旧 client 仍走 stdio / Streamable HTTP，HTTP+SSE 已不再提供（2025-03 被 Streamable HTTP 取代）；需 Swift 6.2.3+（Xcode 26.2），Apple 平台最低 macOS 15 / iOS 18，暂不支持 Windows。官方并预告下一版规范计划 **2027-03-30**。

来源：[MCP 官方博客：Swift SDK 晋升 Tier 1](https://blog.modelcontextprotocol.io/posts/swift-sdk-tier-1/)（2026-12-17，一手）；交叉核对 [Swift.org 同日公告](https://www.swift.org/blog/swift-sdk-for-mcp-reaches-1.0/)。

### 客户端落地示例：Claude Code 订阅 MCP 事件（厂商动态，beta）

9.5 里的 `subscriptions/listen` 不只是规范条文：Anthropic 官方 changelog（2026-12-15）宣布 Claude Code 开始以**可选 beta** 形式订阅 MCP server 推送的事件（例如一次构建完成），收到事件后据此行动。核心启用条件：Claude Code **v2.1.345+**、在本地终端设置环境变量 `CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1`、Pro / Max / Ultra 计划；官方文档还要求 Code Mode 关闭、无 LLM 网关、模型支持 auto mode、server 走 2026-07-28 修订等（完整清单见配套文档，此处仅列核心项）。

> **厂商动态标注**：这是 Anthropic 的产品 beta，官方明确"可能随反馈变化"，**不是协议标准的一部分**；此处仅作为"主流 client 开始落地 2026-07-28 订阅能力"的实例。协议字段与语义仍以 9.5 与官方规范为准。
>
> **安全提醒（官方原文要求）**：只订阅**可信** server 的事件——事件文本可能包含他人写入、用于操纵 Claude 的提示注入内容；且 Claude 会在你离开时以你当前权限对事件采取行动。

来源：[Claude 官方 changelog：MCP events beta in Claude Code](https://claude.com/changelog/mcp-event-subscriptions-in-claude-code)（2026-12-15，一手厂商公告）；配套文档 [code.claude.com/docs/en/mcp](https://code.claude.com/docs/en/mcp)。

### 服务端落地示例：TypeScript SDK v2.6.0 的 Events / Tasks / Skills（实验性）

官方 TypeScript SDK 于 2026-12-17 同日发布 v2.6.0 与旧维护线 1.32.3。v2.6.0 把三个扩展做成 SDK 级**实验性** API（release 正文标题即 "New (experimental)"，changelog 明确"可能在小版本变化"）：

- **Events（SEP-3415）**：server 经 `extensions` 选项挂 `EventsExtension`，通过 `ext/events` 子路径提供 `events/list`、`events/poll`、`events/stream`、`events/subscribe`、`events/unsubscribe`；client 侧 `EventsClientExtension.subscribe()` 的投递偏好为 webhook（配置后）→ push → poll。仅在协议 2026-07-28 上提供。注意与 9.5 无状态生命周期（SEP-2575）里的 `subscriptions/listen` 区分：二者 SEP 与方法名不同，不要混用 wire 字段。
- **Tasks（`io.modelcontextprotocol/tasks`）**：以 server / client 成对扩展落地；tool handler 用 `tasks.create(ctx)` 返回 task handle，client 的 `waitFor` 按 server 建议间隔轮询到终态；server 提供 `tasks/get` / `tasks/update` / `tasks/cancel`，仅 2026-07-28 提供（2025-11-25 上返回 `-32601`）。
- **Skills**：改为 server extension 接线 `new McpServer(info, { extensions: [skills] })`；`SkillsExtension.attach(server)` 已弃用，将在后续 minor 版本移除。

升级注意（v2.6.0 / 1.32.3 共有的行为变化，摘官方升级说明）：压缩请求体在 `createMcpExpressApp` 的 JSON 路由与 OAuth handler 上返回 `415`；`EventStore` 的每会话 GET stream ID 改为 UUID（不再是 `_GET_stream`），照抄旧示例 store 会在恢复时重复消息；跨部署保留会话与事件时，客户端应在升级或回滚后新建会话。

> **边界标注**：以上均为 SDK 层实验性 API，不是 2026-07-28 规范核心的稳定承诺；本节仅核对官方 release 与 changelog 原文，**未实际运行验证**。与上一节 Claude 产品 beta 的关系：一个是 client 产品落地、一个是 server 侧 SDK 参考实现，都不等于协议标准本身。

来源：[官方 release v2.6.0](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/v2.6.0)、[1.32.3](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/1.32.3)（2026-12-17，一手）；API 细节交叉核对 [server CHANGELOG v2.6.0](https://github.com/modelcontextprotocol/typescript-sdk/blob/v2.6.0/packages/server/CHANGELOG.md)。

### Python SDK 同步：v2.4.0 / v2.4.1 的 OAuth 客户端、Skills 与扩展点（provisional）

Python SDK 于 2026-12-18 发布 v2.4.0、2026-12-21 发布 v2.4.1（同日 1.x 维护线发布 1.30.1；官方 release 明确 2.x 为当前稳定线）。与上一节 TypeScript SDK 对应，Python 侧也把 Skills 与扩展机制做进了 SDK，官方措辞为 **provisional（暂定）**：

- **内置 OAuth 客户端（`mcp.client.oauth`）**：给 `Client` 传 `auth=`，可选 `BrowserAuth`（CLI/桌面）、`OAuthApp`（多用户 Web）、`ClientCredentialsAuth`（服务间）、`BearerAuth`（已有 token）；自带 token 存储（`FileOAuthStore` 或自定义 `OAuthStore`）、浏览器登录、刷新与 scope step-up；`mcp.client.auth` 里的 `OAuthClientProvider` 已弃用。
- **Agent Skills 扩展（SEP-2640，provisional）**：装 `mcp[skills]` 后用 `Skills` 从磁盘或 `SkillDefinition` 提供技能，`SkillsClientExtension` 消费并校验下载文件的大小与 SHA-256 摘要；与上一节 TS SDK 的 Skills 扩展同属 SEP-2640。**注意区分**：按官方 SDK 文档，SEP-2640 定义的是“把 Agent Skills 经 MCP 提供服务”的约定；第19章对照的 Agent Skills 格式规范（agentskills.io）是它服务的对象，不是 SEP-2640 本身。
- **公共扩展点（SEP-3371，provisional）与 middleware**：用 `Method` 一次定义客户端/服务端共用的自定义 JSON-RPC 方法，`Extension` 挂 middleware 与 lifespan 钩子，低层 `Server` 用 `apply_extensions()` 挂载；`Client(middleware=[...])` 可检查、改写或拒绝出站调用。
- **v2.4.1 收紧解析与日志**：2026-07-28 Streamable HTTP 请求体改用 `pydantic_core.from_json()` 解码（过深嵌套在 Pydantic 校验前即被拒绝）；elicitation 多选列表在 wire 层上限 1000 项；日志消息截断 4096 字符。1.30.1 在 1.x 线同步了 1000 项上限，并把未处理的服务端异常统一返回 `-32603` “Internal server error”（不再把 `str(err)` 发上 wire）、存储的 OAuth token 绑定签发方。

> **边界标注**：provisional 为官方 release 原文措辞，不等于稳定承诺；本节仅核对 release 正文，**未实际运行验证**。release 称 v2.4.0 起支持 Python 3.15、不再支持 3.10，升级前先核对解释器版本。

来源：[官方 release v2.4.0](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.0)、[v2.4.1](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.1)、[1.30.1](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v1.30.1)（2026-12-18 / 2026-12-21，一手）；SEP-2640 与格式规范的关系交叉核对[官方 SDK Skills 文档](https://py.sdk.modelcontextprotocol.io/advanced/skills/)。

---

## 9.6 MCP 与 A2A：别搞混

2026 年你会同时听到 MCP 和 A2A，它们**不是竞争关系**：

| | MCP | A2A |
|---|-----|-----|
| 连接谁 | Agent ↔ **工具/数据** | Agent ↔ **Agent** |
| 方向 | 纵向集成 | 横向协作 |
| 对方是什么 | 一个明确定义的能力 | 一个不透明的自治系统 |
| 典型场景 | 查数据库、读文件、调 API | 把子任务委派给另一家公司的 Agent |

两者都在 Linux Foundation / AAIF 旗下。A2A 的细节见[第12章](../12-multi-agent-a2a/README.md)。（[来源](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year)）

一句话记忆：**MCP 让 Agent 长出手，A2A 让 Agent 学会打电话找同事。**

---

## 9.7 踩坑记录

**坑1：`pip install mcp` 之后 `from mcp.server.fastmcp import FastMCP` 报错**

SDK v2 做了客户端/服务端拆分，导入路径变了。以官方 README 为准：服务端 `from mcp.server import MCPServer`，客户端 `from mcp import Client`。网上 2025 年的教程大多还是老写法，别照抄。（[来源](https://github.com/modelcontextprotocol/python-sdk)）

**坑2：Python 3.10 装不上或运行报错**

SDK 要求 3.11+。用 `python --version` 确认，别用系统自带的那个老 Python。

**坑3：工具描述写得太随便，模型死活不调用**

MCP 帮你省掉了 Schema，但**没帮你省掉描述**。第6章 6.5 节讲的"工具描述的艺术"在这里一字不改地适用。docstring 要写清楚：干什么、什么时候用、参数什么格式。

**坑4：把所有东西都做成 Tool**

只读的数据做成 Resource，别做成 Tool。Tool 越多，模型选错的概率越大，而且每次 `tools/list` 都要把描述塞进上下文，白白烧 token。

**坑5：装了来路不明的第三方 MCP Server**

MCP Server 是**能在你机器上执行代码的进程**。装一个陌生 Server，等于让陌生人在你电脑上跑程序。只用可信来源，敏感操作加人工确认（这正是 MRTR 的 elicitation 场景）。

---

## 9.8 动手练习

### 练习1：把第6章的工具搬进 MCP（难度：简单）

把第6章写的 `tool_file_operations.py` 改造成一个 MCP Server：
- 读文件、列目录做成 **Resource**
- 写文件、删文件做成 **Tool**
- 用 `mcp dev` 在 Inspector 里验证

思考题：为什么这样划分？

### 练习2：给工具加上显式状态句柄（难度：中等）

实现一个"会话式数据库"Server：
- `connect(db_path) -> connection_id`
- `query(connection_id, sql) -> rows`
- `close(connection_id) -> bool`

要求：完全不依赖协议层 session，Server 重启后旧句柄要给出清晰的错误提示。

### 练习3：一个 Host 连两个 Server（难度：中等）

同时连接你练习1的文件 Server 和一个计算器 Server，把两边的工具合并成一份 `llm_tools` 交给模型。

思考题：两个 Server 都有叫 `search` 的工具怎么办？（提示：命名空间前缀）

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：只读操作做 Resource（可寻址、可缓存），有副作用的写操作做 Tool——这是规范语义划分，不是性能考虑。
- **练习2**：Server 端用 dict 存 connection_id → 连接；句柄失效抛 ToolError 并给清晰提示；2026-07-28 规范无状态，别依赖协议层 session。
- **练习3**：工具名加 server 前缀（如 files__search），分发时再映射回真实工具名。

</details>


---

## 9.9 小结

| 知识点 | 核心内容 |
|--------|---------|
| **MCP 是什么** | Agent 与工具之间的标准接口，"Agent 世界的 USB" |
| **三个角色** | Host（应用）/ Client（连接器）/ Server（能力提供方） |
| **三种能力** | Tools（模型调、有副作用）、Resources（只读）、Prompts（用户触发） |
| **省掉了什么** | JSON Schema、映射表、参数校验、协议解析 |
| **2026-07-28** | 无状态内核、MRTR、头部路由、可缓存列表、鉴权收紧、Tasks 扩展 |
| **状态怎么办** | 显式句柄交给模型传递，不要藏在传输层 |
| **MCP vs A2A** | 纵向连工具 vs 横向连 Agent，互补不竞争 |

核心要点：

1. **先手写一遍再加标准** —— 你在第6章吃过的苦，正是 MCP 存在的理由
2. **工具描述依然是你的责任** —— 协议不替你写 description
3. **无状态是运维的胜利，不是能力的削弱** —— 状态显式化反而让模型更可控
4. **第三方 Server 等于第三方代码** —— 安全意识不能少

---

## 下一章预告

工具接上了，Agent 能干的活越来越多，但你会发现一个新问题：**跑得越久，它越糊涂。**

上下文窗口被几万 token 的工具返回值塞满，模型开始忘记你最初的要求，甚至反复调用同一个工具。

在 **第10章：上下文工程** 中，我们将学习：
- 为什么"更大的上下文窗口"解决不了问题
- 压缩（Compaction）、结构化记事、子代理隔离三大手段
- 怎么让 Agent 连续工作几个小时而不跑偏

---

> 上一章：[第8章：Agent 行为工程](../08-agent-behavior-engineering/README.md)
>
> 下一章：[第10章：上下文工程](../10-context-engineering/README.md)
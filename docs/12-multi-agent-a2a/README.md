# 第12章：多 Agent 协作与 A2A 协议

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（整合 + 转译）**
> 协议细节以 **A2A 官方规范原文**为准（作者已逐条核对字段名与枚举值），生态数据来自 Linux Foundation 官方新闻稿，协作模式的归纳为作者原创。
>
> | 来源 | 用途 |
> |------|------|
> | [A2A Protocol Specification（官方）](https://a2a-protocol.org/latest/specification/) | 数据模型、TaskState 枚举、Agent Card、协议绑定、发现机制 |
| [A2A GitHub Releases（官方发布记录）](https://github.com/a2aproject/A2A/releases) | v1.0.0（2026-03-12）与 v1.0.1（2026-05-28）的发布日期，2026-12-15 经 GitHub API 实测 |
> | [Linux Foundation：A2A 一周年新闻稿（2026-04-09）](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year) | 150+ 组织、SDK 语言、与 MCP 的分工 |
> | [A2A 加入 AAIF 公告（2026-08-27）](https://agent2agent.info/blog/a2a-joins-aaif/) | 治理归属与框架支持面 |
> | [Google Open Source Blog：Meet the A2Family](https://opensource.googleblog.com/2026/04/meet-the-a2family.html) | A2A / A2UI / AG-UI 的关系 |
>
> ⚠️ **一处需要说明的核对结果（2026-12-15 复核）**：官方规范页标注的 **Latest Released Version 仍是 `1.0.0`**，而官方 GitHub Releases 中另有 **2026-05-28 发布的 `v1.0.1` 维护版**（其官方发布说明只列了 Bug Fixes）。两者并不矛盾：规范 §3.6 规定协议版本只取 `Major.Minor`（即 `1.0`），**补丁号不影响兼容性，也不应出现在请求、响应和 Agent Card 里**。所以实现上要写的是 `A2A-Version: 1.0`，而不是 `1.0.1`。详见 12.7 的"版本协商"。
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 12.1 什么时候才真的需要多个 Agent

先泼一盆冷水：**大多数号称"多 Agent"的需求，其实一个 Agent 加几个工具就够了。**

判断标准只有一条：

> **这些工作是不是需要不同的上下文、不同的权限、或不同的信任边界？**

| 情况 | 该用什么 |
|------|---------|
| 查天气 + 订提醒 + 算数 | 一个 Agent，三个工具（第6章） |
| 先检索资料再写报告 | 一个 Agent，两个阶段（第7章） |
| 检索会烧掉 4 万 token，但不想让主 Agent 看见过程 | 主 Agent + 子代理（第10章） |
| **财务 Agent 不能看到 HR 的数据，但两者要协作** | **多 Agent + A2A** |
| **要调用另一家公司提供的 Agent，且不能共享内部实现** | **多 Agent + A2A** |

最后两行才是 A2A 存在的理由。关键词是 **不透明（opaque）**。

---

## 12.2 四种协作模式与它们的失败模式

| 模式 | 结构 | 适合 | 典型失败 |
|------|------|------|---------|
| **主管—工人**（Supervisor） | 一个主 Agent 分派，多个工人执行 | 任务可拆分、需要汇总 | 主管成为瓶颈；分派描述不清导致工人做错 |
| **流水线**（Pipeline） | A → B → C 顺序传递 | 阶段清晰、上游输出即下游输入 | 误差逐级放大；中间没人校验 |
| **辩论 / 评审**（Debate） | 多个 Agent 互相质疑 | 需要多视角、降低单点幻觉 | 无限循环互怼；成本翻倍收益不明 |
| **对等委派**（Peer delegation） | 谁都能找谁，按能力发现 | 跨组织、跨信任边界 | 循环委派；权限越界；无法追踪责任 |

**本教程的建议**：从"主管—工人"起步。它最容易调试，因为责任链是单向的。

### 一条被反复验证的经验

第10章讲过：**子代理的价值在于上下文隔离，不在于"人多力量大"。** 如果你拆出来的两个 Agent 需要频繁共享全部对话状态，那你只是把一个 Agent 拆成了两半，还额外付出了通信成本。

---

## 12.3 A2A 是什么

**A2A（Agent2Agent Protocol）** 是一个开放标准，让**独立、可能互相不透明**的 Agent 系统之间通信互操作。（[来源](https://a2a-protocol.org/latest/specification/)）

它最初由 Google 开发，后捐赠给 Linux Foundation。到 2026 年 4 月一周年时，支持组织从 50 多家增长到 **150 多家**，包括 AWS、Cisco、Google、IBM、Microsoft、Salesforce、SAP、ServiceNow；SDK 从单一 Python 扩展到 JavaScript、Java、Go、.NET 共五种语言。（[来源](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year)）

2026 年 8 月 27 日，A2A 被接纳为 **Agentic AI Foundation（AAIF）的 Growth Stage 项目**，和 MCP 成了同一个基金会下的兄弟项目。（[来源](https://agent2agent.info/blog/a2a-joins-aaif/)）

### 它的四条设计原则（直接来自规范）

1. **Simple** —— 复用已有标准：HTTP、JSON-RPC 2.0、Server-Sent Events
2. **Enterprise Ready** —— 认证、授权、隐私、追踪、监控都对齐企业既有实践
3. **Async First** —— 为可能非常长的任务和人工介入而设计
4. **Opaque Execution** —— **Agent 之间基于"声明的能力"和"交换的信息"协作，不需要共享内部思考、计划或工具实现**

第 4 条是灵魂。理解了它，你就理解了 A2A 和 MCP 的根本区别。

---

## 12.4 MCP vs A2A：一张表说清

| | MCP（第9章） | A2A（本章） |
|---|-------------|------------|
| 连接 | Agent ↔ 工具 / 数据 | Agent ↔ Agent |
| 层次 | 纵向集成 | 横向编排 |
| 对方 | 一个能力明确、结构透明的函数 | 一个自治、内部不可见的系统 |
| 交互单位 | 一次工具调用 | 一个有生命周期的 **Task** |
| 时长 | 通常秒级 | 可能几小时、跨天，含人工介入 |
| 状态 | 2026-07-28 起协议层无状态 | Task 本身就是有状态的 |
| 归属 | AAIF / Linux Foundation | AAIF / Linux Foundation |

官方对二者关系的表述是**互补**：A2A 定义 Agent 之间如何跨组织边界通信协调，MCP 定义 Agent 如何连接内部工具与数据源。（[来源](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year)）

**一句话**：把一个 Agent 硬包装成 MCP 工具也能跑，但你就丢掉了任务生命周期、异步通知、多轮追问这些能力 —— 那正是"同事"和"扳手"的区别。

---

## 12.5 A2A 的核心对象

规范分三层：**数据模型 → 抽象操作 → 协议绑定**。数据模型的权威定义是 `spec/a2a.proto`（Protocol Buffers），JSON Schema 和 SDK 都由它生成，而不是手写。（[来源](https://a2a-protocol.org/latest/specification/)）

### 五个必须记住的对象

| 对象 | 是什么 | 关键字段 |
|------|--------|---------|
| **Agent Card** | Agent 的自我介绍（JSON 清单） | `name`、`description`、`version`、`supportedInterfaces`、`capabilities`、`skills`、`securitySchemes` |
| **Task** | 工作的基本单位，有状态、有生命周期 | `id`、`contextId`、`status`、`artifacts`、`history` |
| **Message** | 一轮对话 | `role`（`user` / `agent`）+ 若干 `Part` |
| **Part** | 内容的最小单位 | 文本 / 文件引用 / 结构化数据 |
| **Artifact** | 任务产出物 | `artifactId`、`name`、`parts` |

另外两个概念：

- **Context**：可选标识符，把相关的多个 Task 和 Message 逻辑上归到一组。
- **Extension**：在核心规范之外提供额外能力的机制。

### Task 的九个状态（枚举值逐字来自规范）

![A2A Task 状态机](../assets/fig-17-a2a-states.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
                    ┌──────────────────────┐
                    │ TASK_STATE_SUBMITTED │  已提交并确认
                    └──────────┬───────────┘
                               ▼
                    ┌──────────────────────┐
        ┌──────────►│  TASK_STATE_WORKING  │  正在处理
        │           └──────────┬───────────┘
        │                      │
        │      ┌───────────────┼───────────────┐
        │      ▼               ▼               ▼
┌───────┴────────────┐ ┌───────────────┐ ┌─────────────────────┐
│ INPUT_REQUIRED     │ │ AUTH_REQUIRED │ │ 终态（四个）         │
│ 需要补充输入        │ │ 需要授权       │ │ COMPLETED / FAILED  │
│ （中断态）          │ │ （中断态）     │ │ CANCELED / REJECTED │
└────────────────────┘ └───────────────┘ └─────────────────────┘
```

</details>

| 枚举值 | 含义 | 类型 |
|--------|------|------|
| `TASK_STATE_UNSPECIFIED` | 未知/不确定 | — |
| `TASK_STATE_SUBMITTED` | 已成功提交并确认 | 起始 |
| `TASK_STATE_WORKING` | 正在处理 | 进行 |
| `TASK_STATE_INPUT_REQUIRED` | 需要用户补充输入 | **中断态** |
| `TASK_STATE_AUTH_REQUIRED` | 需要授权才能继续 | **中断态** |
| `TASK_STATE_COMPLETED` | 成功完成 | **终态** |
| `TASK_STATE_FAILED` | 出错结束 | **终态** |
| `TASK_STATE_CANCELED` | 完成前被取消 | **终态** |
| `TASK_STATE_REJECTED` | Agent 决定不做这个任务 | **终态** |

**两条硬规则**（规范明确要求）：

1. **终态的 Task 不能再收消息**，否则返回 `UnsupportedOperationError`。
2. 进入 `INPUT_REQUIRED` 后，客户端要用**同一个 `taskId` 和 `contextId`** 发新消息来续上。

还有一个安全要点值得单独记住：

> Agent **不得**把 `TASK_STATE_AUTH_REQUIRED` 这个状态转换本身，当成对某个具体操作的授权。授权的范围和校验必须由实现、凭证签发方或扩展来定义。（[来源](https://a2a-protocol.org/latest/specification/)）

翻译成人话：**"用户点了同意"不等于"用户可以干任何事"。** 你仍然要自己检查这次操作的权限。

---

## 12.6 Agent 发现：Agent Card

A2A Server **必须**提供 Agent Card。客户端有三种发现方式：（[来源](https://a2a-protocol.org/latest/specification/)）

1. **Well-Known URI**：`https://{域名}/.well-known/agent-card.json`
2. **注册表 / 目录**：查询 curated 的 Agent 目录
3. **直接配置**：预先配好 Card 的 URL 或内容

> 📌 **老教程常见错误**：早期版本用的是 `agent.json`，现在是 **`agent-card.json`**。写错路径会 404。

### 一个最小 Agent Card 示例

```json
{
  "name": "报销审核 Agent",
  "description": "根据公司差旅政策审核报销单，返回审核结论与依据。",
  "version": "1.0.0",
  "supportedInterfaces": [
    {
      "url": "https://agent.example.com/a2a",
      "protocolBinding": "JSONRPC"
    }
  ],
  "capabilities": {
    "streaming": true,
    "pushNotifications": true,
    "extendedAgentCard": false
  },
  "skills": [
    {
      "id": "expense-review",
      "name": "差旅报销审核",
      "description": "输入报销单结构化数据，输出是否通过、驳回理由与政策条款引用。",
      "tags": ["finance", "policy"]
    }
  ]
}
```

### 三条安全实践（规范建议）

- Agent Card **不应**包含敏感凭证或内部实现细节
- 应支持 HTTPS 以保证 Card 的真实性与完整性
- Card **可以**用 JWS 签名（`AgentCardSignature`）；客户端在签名存在时**应当**验签

如果公开 Card 里声明了 `extendedAgentCard: true`，客户端可以在拿到凭证后，通过 `GET /extendedAgentCard` 取更详细的版本 —— 敏感能力放在认证后才可见的那一份里。

### v1.0 迁移提醒

如果你参考的是 0.3 及更早的教程，有两处最容易踩（规范附录 A）：

- **扩展 Card 的字段位置变了**：0.3 时代是顶层 `supportsExtendedAgentCard: true`；1.0 起改为 `capabilities.extendedAgentCard`。上面的示例已经是 1.0 写法。
- **多态对象不再用 `kind` 判别**：1.0 移除了 `Part` 与流式事件里的 `kind` 字段，改由 JSON 成员本身区分类型。

---

## 12.7 三种协议绑定

同一套抽象操作，可以映射到三种传输：（[来源](https://a2a-protocol.org/latest/specification/)）

| 绑定 | 适用 | 特点 |
|------|------|------|
| **JSON-RPC 2.0 over HTTP(S)** | 最通用，入门首选 | 方法名如 `SendMessage`、`GetTask`；流式用 SSE |
| **gRPC** | 高吞吐、内部服务间 | 强类型、性能好 |
| **HTTP+JSON / REST** | 想直接用 curl / 浏览器调试 | URL 形如 `/extendedAgentCard`，枚举用字符串值 |

核心操作有这些（与绑定无关）：

| 操作 | 作用 |
|------|------|
| Send Message | 发起交互，返回 Task 或直接返回 Message |
| Send Streaming Message | 同上，但实时推送状态与产出物更新 |
| Get Task | 轮询任务当前状态 |
| List Tasks | 按 context / 状态过滤列出任务 |
| Cancel Task | 取消任务 |
| Subscribe to Task | 订阅任务更新 |
| Create / Get / List / Delete Push Notification Config | 配置 webhook 异步通知 |
| Get Extended Agent Card | 取认证后的扩展 Card |

### 长任务怎么收结果：三选一

| 方式 | 怎么做 | 适合 |
|------|--------|------|
| **轮询** | 定期 `GetTask` | 简单、客户端可能断线 |
| **流式（SSE）** | `SendStreamingMessage`，接 `TaskStatusUpdateEvent` / `TaskArtifactUpdateEvent` | 客户端一直在线、要看进度 |
| **Push Notification** | 提供 webhook URL，服务端主动 HTTP POST | 任务几小时、客户端会断开 |

**流式有一个容易踩的规则**：如果 Agent 返回的是 `Message`（而不是 Task），流里**必须只有一个 Message 然后立刻关闭**；如果返回 Task，流必须以 Task 开头，到终态时关闭。

### 版本协商：每个请求都要带 `A2A-Version`

规范 §3.2.6（Service Parameters）与 §3.6（Versioning）的要求：

- 客户端**每次请求都必须**带上 `A2A-Version` 服务参数（HTTP 绑定用请求头，gRPC 绑定用 metadata）。唯一的例外是 0.3 客户端 —— 头部为空时服务端按 `0.3` 处理。
- 取值必须是 `Major.Minor`（如 `1.0`、`0.3`）。**补丁号不应出现在请求、响应和 Agent Card 中，协商时也不得考虑补丁号。**
- 服务端不支持该版本时，返回 `VersionNotSupportedError`。
- 另一个标准服务参数是 `A2A-Extensions`（逗号分隔的扩展 URI 列表）。规范声明它定义的服务参数统一使用 `a2a-` 前缀。

```http
POST /rpc HTTP/1.1
Host: agent.example.com
Content-Type: application/json
A2A-Version: 1.0
```

> 📌 路径 `/rpc` 是规范 §9.2 示例里的写法，真实端点 URL 以 Agent Card 的 `supportedInterfaces` 为准。`Content-Type` 取决于绑定：JSON-RPC 绑定要求 `application/json`（§9.1），HTTP+JSON/REST 绑定 SHOULD 使用 `application/a2a+json`（§11.1）。

> 📌 这也解释了章首那处"1.0.0 还是 1.0.1"的争议：**对实现没有影响**。补丁号只是规范文档的修订号，线上协商只看 `1.0`。

---

## 12.8 动手：用 curl 走通一次 A2A 交互

不需要装 SDK，先用 curl 理解协议。假设对方 Agent 在 `https://agent.example.com`。

### 第一步：发现能力

```bash
curl -s https://agent.example.com/.well-known/agent-card.json | python3 -m json.tool
```

看三件事：`supportedInterfaces` 里的 URL 和绑定、`capabilities` 支持不支持流式、`skills` 里有没有你要的能力。

> 📌 下面示例里的路径 `/a2a` 只是示意，真实端点 URL 取自 `supportedInterfaces`。这里发的是 JSON-RPC 请求，所以 `Content-Type` 用 `application/json`（规范 §9.1），并按 §3.6.1 带上 `A2A-Version: 1.0`。

### 第二步：发一个任务

```bash
curl -s -X POST https://agent.example.com/a2a \
  -H "Content-Type: application/json" \
  -H "A2A-Version: 1.0" \
  -H "Authorization: Bearer $A2A_TOKEN" \
  -d '{
    "jsonrpc": "2.0",
    "id": "req-1",
    "method": "SendMessage",
    "params": {
      "message": {
        "role": "ROLE_USER",
        "parts": [{"text": "审核这张报销单：出差3天，住宿每晚600元，城市为一线城市。"}]
      }
    }
  }' | python3 -m json.tool
```

### 第三步：读懂返回

一个成功完成的响应长这样（结构来自规范示例）：

```json
{
  "task": {
    "id": "task-uuid",
    "contextId": "context-uuid",
    "status": {"state": "TASK_STATE_COMPLETED"},
    "artifacts": [
      {
        "artifactId": "artifact-uuid",
        "name": "审核结论",
        "parts": [{"text": "通过。一线城市住宿标准 800 元/晚，600 元在限额内。"}]
      }
    ]
  }
}
```

如果返回的是 `TASK_STATE_WORKING`，说明是异步任务，记下 `id` 去轮询：

```bash
curl -s -X POST https://agent.example.com/a2a \
  -H "Content-Type: application/json" \
  -H "A2A-Version: 1.0" \
  -H "Authorization: Bearer $A2A_TOKEN" \
  -d '{"jsonrpc":"2.0","id":"req-2","method":"GetTask","params":{"id":"task-uuid"}}'
```

---

## 12.9 动手：写一个最小的 A2A 客户端

```python
# a2a_client.py —— 最小 A2A 客户端（只用标准库 + requests）
import time
import uuid

import requests

TERMINAL_STATES = {
    "TASK_STATE_COMPLETED",
    "TASK_STATE_FAILED",
    "TASK_STATE_CANCELED",
    "TASK_STATE_REJECTED",
}
INTERRUPTED_STATES = {"TASK_STATE_INPUT_REQUIRED", "TASK_STATE_AUTH_REQUIRED"}


class A2AClient:
    def __init__(self, base_url: str, token: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        # JSON-RPC 绑定要求 application/json（规范 §9.1）；协议版本按 §3.6.1 每次请求必带
        self.session.headers["Content-Type"] = "application/json"
        self.session.headers["A2A-Version"] = "1.0"
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self._endpoint = None

    def discover(self) -> dict:
        """第一步永远是读 Agent Card，不要硬编码端点。"""
        card = self.session.get(
            f"{self.base_url}/.well-known/agent-card.json", timeout=15
        ).json()
        # supportedInterfaces 是有序列表，第一个是首选
        self._endpoint = card["supportedInterfaces"][0]["url"]
        return card

    def _rpc(self, method: str, params: dict) -> dict:
        payload = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": method,
            "params": params,
        }
        resp = self.session.post(self._endpoint, json=payload, timeout=60).json()
        if "error" in resp:
            raise RuntimeError(f"A2A 错误：{resp['error']}")
        return resp.get("result", resp)

    def send(self, text: str, task_id: str | None = None, context_id: str | None = None) -> dict:
        message = {"role": "ROLE_USER", "parts": [{"text": text}]}
        # 续接中断态任务时，必须带上同一个 taskId 和 contextId
        if task_id:
            message["taskId"] = task_id
        if context_id:
            message["contextId"] = context_id
        return self._rpc("SendMessage", {"message": message})

    def get_task(self, task_id: str) -> dict:
        result = self._rpc("GetTask", {"id": task_id})
        return result.get("task", result)

    def wait(self, task_id: str, timeout_s: int = 300, interval_s: float = 2.0) -> dict:
        """轮询直到终态或中断态。生产环境更推荐 webhook 推送。"""
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            task = self.get_task(task_id)
            state = task["status"]["state"]
            if state in TERMINAL_STATES or state in INTERRUPTED_STATES:
                return task
            time.sleep(interval_s)
        raise TimeoutError(f"任务 {task_id} 超时未完成")


def extract_text(task: dict) -> str:
    """把所有 artifact 里的文本片段拼起来。"""
    chunks = []
    for artifact in task.get("artifacts", []):
        for part in artifact.get("parts", []):
            if "text" in part:
                chunks.append(part["text"])
    return "\n".join(chunks)


if __name__ == "__main__":
    client = A2AClient("https://agent.example.com")
    card = client.discover()
    print("对方能力：", [s["name"] for s in card.get("skills", [])])

    result = client.send("审核这张报销单：出差3天，住宿每晚600元，一线城市。")
    task = result.get("task", result)

    if task["status"]["state"] not in TERMINAL_STATES:
        task = client.wait(task["id"])

    state = task["status"]["state"]
    if state == "TASK_STATE_INPUT_REQUIRED":
        # 中断态：补信息，用同一个 taskId / contextId 续上
        answer = input("对方需要补充信息：" + extract_text(task) + "\n你的回答：")
        result = client.send(answer, task_id=task["id"], context_id=task.get("contextId"))
        task = client.wait(result.get("task", result)["id"])

    print("最终状态：", task["status"]["state"])
    print("产出：", extract_text(task))
```

### 官方 SDK

不想手写协议层，可以用官方 SDK：（[来源](https://www.agentic-commerce.dev/Agentic_Commerce_For_Developers.pdf)）

```bash
pip install a2a-sdk          # Python
npm install @a2a-js/sdk      # JavaScript
go get github.com/a2aproject/a2a-go   # Go
```

Java 通过 Maven、.NET 通过 `dotnet add package A2A` 获取。

---

## 12.10 顺带认识：A2UI 与 AG-UI

2026 年你会在 A2A 旁边看到另外两个缩写，别搞混：（[来源](https://opensource.googleblog.com/2026/04/meet-the-a2family.html)）

| 名字 | 解决什么 | 一句话 |
|------|---------|--------|
| **A2A** | Agent ↔ Agent | 同事之间打电话 |
| **A2UI** | Agent → 界面 | Agent 返回**声明式组件描述**，客户端用预先批准的组件渲染，不执行任意代码 |
| **AG-UI** | Agent ↔ 前端 | CopilotKit 开发的低延迟流式协议，负责把事件送到前端 |
| **MCP Apps** | Agent → 界面（另一条路） | 把组件放进 iframe，用 MCP 事件和工具调用编排 |

A2UI 的安全设计值得学：**只允许使用你目录里预先批准的组件**，而不是让 Agent 吐一段 HTML/JS 直接执行。这是"生成式 UI"能进生产的前提。

---

## 12.11 踩坑记录

**坑1：Agent Card 路径写成 `agent.json`**

现在规范用的是 `/.well-known/agent-card.json`。老教程里的路径会 404。

**坑2：把状态写成 `TASK_STATE_RUNNING`**

没有这个值。规范里是 `TASK_STATE_WORKING`。写错会被服务端校验拒绝。

**坑3：给终态任务继续发消息**

`COMPLETED` / `FAILED` / `CANCELED` / `REJECTED` 都是终态，再发会返回 `UnsupportedOperationError`。要开新任务。

**坑4：续接中断态时换了 taskId**

`INPUT_REQUIRED` 之后必须用**同一个 `taskId` 和 `contextId`**，否则对方会当成新任务，前面的上下文全丢。

**坑5：把 `AUTH_REQUIRED` 当成"已授权"**

规范明确禁止。状态只是信号，具体操作的授权范围要你自己定义和校验。

**坑6：长任务用轮询硬扛**

几小时的任务用 2 秒间隔轮询，既浪费又容易超时。改用 Push Notification webhook。

**坑7：为了"多 Agent"而多 Agent**

如果两个 Agent 需要共享全部上下文，那你只是徒增通信成本。回到 12.1 的判断标准。

**坑8：把对方的 Agent Card 当成可信输入直接用**

Card 是可以被篡改的 JSON。有签名就验签，没有签名就当普通外部输入对待，别把里面的 URL 直接拿去发凭证。

**坑9：把 `A2A-Version` 写成 `1.0.1`**

规范只认 `Major.Minor`：对"在请求里使用补丁号"用的是 SHOULD NOT（不应），对"协商时考虑补丁号"用的是 MUST NOT（不得）。稳妥做法是只发 `1.0`。

---

## 12.12 动手练习

### 练习1：读懂一张真实的 Agent Card（难度：简单）

找一个公开的 A2A Agent，`curl` 它的 Agent Card，回答：支持哪些绑定？支持流式吗？有几个 skill？需要什么认证方式？

### 练习2：实现中断态续接（难度：中等）

用 12.9 的客户端，构造一个必然进入 `INPUT_REQUIRED` 的请求（比如信息不全的报销单），验证：
- 用同一个 `taskId` 续接能成功
- 故意换一个新 `taskId` 会丢失上下文

### 练习3：把第7章的 Agent 包装成 A2A Server（难度：困难）

给你在第7章写的 Plan-and-Solve Agent 加一层 A2A 接口：
- 发布 Agent Card，声明一个 skill
- `SendMessage` 创建 Task 并异步执行
- 计划执行中若缺参数，转 `INPUT_REQUIRED`
- 完成后把报告放进 Artifact

验收标准：12.9 的客户端能完整走通"发现 → 发任务 → 补输入 → 拿产出"。

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：Card 在 /.well-known/agent-card.json；看 preferredTransport / additionalInterfaces、capabilities.streaming、skills 数组、securitySchemes。
- **练习2**：先发一个缺必填字段的请求触发 INPUT_REQUIRED；用同一 taskId 续接；换新 taskId 等于新任务，服务端没有旧上下文。
- **练习3**：把计划步骤映射到 Task 状态：缺参 → INPUT_REQUIRED，完成 → COMPLETED + Artifact；先跑通最小闭环再加流式。

</details>


---

## 12.13 小结

| 知识点 | 核心内容 |
|--------|---------|
| **何时用多 Agent** | 需要不同上下文 / 权限 / 信任边界时，不是为了"人多" |
| **四种模式** | 主管—工人、流水线、辩论、对等委派；从主管—工人起步 |
| **A2A 灵魂** | Opaque Execution：协作但不共享内部实现 |
| **五个对象** | Agent Card / Task / Message / Part / Artifact |
| **九个状态** | 两个中断态（INPUT/AUTH_REQUIRED）、四个终态 |
| **发现机制** | `/.well-known/agent-card.json`，可 JWS 签名 |
| **三种绑定** | JSON-RPC 2.0 / gRPC / HTTP+JSON REST |
| **长任务** | 轮询、SSE 流式、webhook 推送三选一 |
| **MCP vs A2A** | 纵向连工具 vs 横向连同事，同属 AAIF |
| **版本协商** | 每个请求带 `A2A-Version: 1.0`（只认 Major.Minor），不支持时返回 `VersionNotSupportedError` |

一句话总结：

> **MCP 让 Agent 有了手，A2A 让 Agent 有了同事 —— 而同事之间，是不需要互相翻看脑子里在想什么的。**

---

## 下一章预告

到这里，你的 Agent 能调工具、能长跑、能和别的 Agent 协作了。

但还有一个问题始终没回答：**你怎么知道它做得好不好？**

"我试了几个例子，感觉还行"不是工程。在 **第13章：Agent 评估与可观测性** 中，我们将：
- 理解为什么 Agent 评估比模型评估难得多
- 学会 `pass@k` 与 `pass^k` 的区别 —— 这个差别会颠覆你对"成功率"的认知
- 建立轨迹级评估、LLM 裁判和可观测性流水线
- 认识那些"评测仪器本身出错"导致的排行榜失真

---

> 上一章：[第11章：2026 Agent 框架全景与选型](../11-frameworks-2026/README.md)
>
> 下一章：[第13章：Agent 评估与可观测性](../13-agent-evals/README.md)
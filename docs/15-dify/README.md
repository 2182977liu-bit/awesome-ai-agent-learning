# 第15章：Dify 与低代码平台 —— 拖拽搭出来的 Agent，什么时候比写代码更划算

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（原创 + 一手核对）**
> 本章的讲解、代码、踩坑记录与练习均为作者原创；涉及功能、版本号、接口字段与许可证的表述，均已对照 Dify 官方文档、GitHub Releases、仓库 LICENSE 原文与 GitHub API 实测结果核对（核对日期：**2026-12-18**）。
> 仓库数据为当次实测：`langgenius/dify` 共 **163,262 Star / 25,878 Fork**，未归档，最近推送 `2026-12-18T06:31:03Z`，最新 Release 为 **1.21.0**（发布于 `2026-12-11`）。
> 本章两个 Python 示例**只用标准库**，但需要可访问的 Dify 实例与已发布的 Workflow 应用才能真实跑通；作者**没有在真实 Dify 实例上实际运行验证**，只用本地 mock HTTP 服务验证了请求构造与响应解析逻辑（见 15.5 节）。
>
> | 来源 | 用途 |
> |------|------|
> | [Dify GitHub 仓库](https://github.com/langgenius/dify) · [Releases](https://github.com/langgenius/dify/releases) · [1.21.0 发布说明](https://github.com/langgenius/dify/releases/tag/1.21.0) | 仓库实测数据、版本号、1.21.0 新特性与破坏性变更 |
> | [Dify LICENSE 原文](https://github.com/langgenius/dify/blob/main/LICENSE) | 修改版 Apache 2.0 的附加条件（多租户、LOGO、贡献者条款） |
> | [Dify 文档：核心概念](https://docs.dify.ai/zh/learn/key-concepts) · [Workflow 与 Chatflow](https://docs.dify.ai/zh/cloud/use-dify/build/workflow-chatflow) | 应用类型、Workflow / Chatflow 区别、Dify DSL 与 `.ifpkg` 应用包 |
> | [Dify 文档：Docker Compose 部署](https://docs.dify.ai/zh/self-host/quick-start/docker-compose) | 硬件要求、Docker Compose 版本要求、启动步骤与环境变量 |
> | [Dify 文档：API 快速开始](https://docs.dify.ai/zh/api-reference/guides/get-started) · [执行工作流](https://docs.dify.ai/zh/api-reference/workflow-runs/run-workflow) · [处理流式响应](https://docs.dify.ai/zh/api-reference/guides/streaming) | Service API 基础地址、认证方式、`/workflows/run` 请求与响应字段、SSE 事件解析 |
> | [Dify 文档：MCP 服务器](https://docs.dify.ai/zh/cloud/use-dify/publish/publish-mcp) · [连接外部 Agent](https://docs.dify.ai/zh/cloud/use-dify/build/new-agent/external-agents) | 把应用发布为 MCP 服务器、通过 A2A 接入外部 Agent |
> | [Dify 文档：知识库概览](https://docs.dify.ai/zh/use-dify/knowledge/overview) · [集成 OpenTelemetry](https://docs.dify.ai/zh/use-dify/monitor/integrations/integrate-opentelemetry) | 两类知识库、追踪导出方式 |
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 15.1 先问三个问题：这个流程该拖拽还是写代码

[第14章](../14-langgraph/README.md)刚用 LangGraph 把 Agent 画成了一张"可以停下来的图"。这一章换一条路线：不写编排代码，而是在浏览器画布上拖节点、连线、配置模型和工具——这就是 **Dify** 这类低代码 Agent 平台的工作方式。

两者不是"先进"和"落后"的关系，而是面对不同约束的两种工具。动手之前先问三个问题：

1. **谁来搭、谁来改？** 如果流程主要由业务同学维护、经常要改提示词和分支，可视化画布的上手门槛低得多；如果维护者本来就是工程师、改动要走 Code Review，代码优先更顺手。
2. **流程有多复杂？** 直线型或少量分支的"模型 + 知识库 + 工具 + 输出"很适合拖拽；一旦涉及复杂循环、细粒度状态机、自定义并发与重试，画布节点会越来越别扭（第14章讲的 StateGraph 更合适）。
3. **要拿来做什么生意？** 如果要把平台能力包装成多租户 SaaS，或去掉控制台 LOGO 对外提供界面，先看许可证（15.8 节）——Dify 不是纯 Apache 2.0。

下面这张表是作者的工程判断（不是 Dify 官方结论），先把取舍摆清楚：

| 维度 | 代码优先（LangGraph、Agents SDK、手写循环） | 低代码平台（Dify） |
|------|--------------------------------------------|--------------------|
| 上手门槛 | 要会 Python、读 API 文档、自己管依赖 | 浏览器里拖节点、填表单，会写提示词就能起步 |
| 迭代速度 | 改逻辑→跑测试→部署，链路自己搭 | 改完画布点发布，WebApp / API 立刻可用 |
| 复杂控制流 | 任意循环、状态、分支、并发 | 提供 If-Else、Iteration、Loop、Human Input、Agent 等节点，复杂定制受节点能力限制 |
| 版本管理与评审 | Git diff、Code Review、单元测试天然可做 | 可导出 DSL 文本，但画布改动的评审与自动化测试要另想办法 |
| 模型与知识库 | 自己选 SDK、自己维护检索管线 | 内置模型供应商接入、知识库、知识流水线（官方文档） |
| 发布形态 | 自己写服务、打包部署 | 一键发布为 WebApp、REST API 或 MCP 服务器 |
| 运维与观测 | 全靠自己的日志、追踪、告警 | 内置运行日志、CSV 导出与 OpenTelemetry 追踪配置 |
| 部署 | 一个进程或容器，随你放 | 自部署要跑一整套容器（Docker Compose），官方最低 2 核 4 GiB |
| 许可证边界 | 取决于你选的框架 | 修改版 Apache 2.0，多租户与前端 LOGO 有附加条件 |

一句话：**Dify 把"模型接入 + 知识库 + 可视化编排 + 发布 + 日志"打包成了一个产品；代码优先把选择权和复杂度都留给你。**

---

## 15.2 Dify 是什么：2026-12 的能力快照

Dify 官方仓库的自我介绍是："Build Agentic workflows, RAG pipelines, with rich AI model and tool support on one collaborative workspace."；文档《核心概念》的说法是：Dify 是为智能体应用构建而设计的平台，你在 **Studio** 里通过拖拽界面搭建工作流并发布为应用，发布后的应用可以通过 **API、Web 或作为 MCP 服务器**访问。

**仓库实测（2026-12-18，GitHub API）**：

| 项目 | 实测值 |
|------|--------|
| 仓库 | `langgenius/dify` |
| Star / Fork | 163,262 / 25,878 |
| 是否归档 | 否（`archived=false`） |
| 最近推送 | 2026-12-18（`pushed_at=2026-12-18T06:31:03Z`） |
| 最新 Release | **1.21.0**（`2026-12-11T07:49:12Z`） |
| 近期版本节奏 | 1.19.0（11-04）→ 1.20.0（11-18）→ 1.21.0（12-11），基本每月一到两个 minor 版本 |
| 许可证 | GitHub 识别为 `Other`（`NOASSERTION`），实际是修改版 Apache 2.0，见 15.8 节 |

**1.21.0 发布说明里值得注意的变化**（以下为**厂商发布说明**的内容归纳，不当作行业标准）：

- **Dify MCP server**：发布说明称内置 MCP 支持开箱即用，Claude Code、Codex、WorkBuddy 等 MCP 客户端可以发现并操作工作空间里的应用——触发 workflow / chatflow / agent，对长任务轮询或取消，传入本地文件并取回生成结果。
- **External Agents（BYOA，需手动开启）**：可以在工作流里编排通过 **A2A** 接入的外部 Agent，支持校验 Agent Card、刷新能力描述、按需测试并查看追踪；发布说明写明需要单独的 `worker_external_agents` 服务。
- **Agent 护栏**：Chatflow 里可直接使用 New Agent 节点，每个 Agent 节点可选择是否跨轮延续会话；可给单个工具设置"每次运行的调用上限"，达到上限后 Agent 会收到结构化反馈并用剩余工具继续。
- **日志 CSV 导出**：控制台日志可异步导出为 CSV（7 天内可下载），命令行对应 `flask export-app-logs`。
- **Dify App Builder（Alpha，默认关闭）**：用自然语言生成可编辑的 Workflow / Chatflow 草稿，需设置 `DIFY_BUILDER_ENABLED=true` 才会启用。

**升级前必须看的破坏性变更（1.21.0 发布说明原文）**：

1. **`DIFY_AGENT_API_TOKEN` fail-closed**：未设置或为空时，受保护的 `dify-agent` 路由（`/runs*`、`/execution-bindings*`、`/home-snapshots*` 等）返回 **HTTP 503**。需在 `DIFY_AGENT_API_TOKEN`（`agent_backend`）与 `AGENT_BACKEND_API_TOKEN`（`api` / `worker`）中配置相同的非空值，并在生产环境覆盖 Docker Compose 的开发默认值。
2. **移除 `flask export-app-messages`**：旧 JSONL.GZ 导出命令删除，改用 `flask export-app-logs`（CSV，支持 `--app-id` / `--agent-id`）。
3. **MySQL 隔离级别固定为 `READ COMMITTED`**：`DB_TYPE=mysql` 时强制 `isolation_level="READ COMMITTED"`，并要求 `binlog_format` 为 `ROW` 或 `MIXED`；`STATEMENT` 下写事务会失败。
4. **移除 `NEXT_PUBLIC_ENABLE_AGENT_V2_IN_CHATFLOW`**：Chatflow 与 Workflow 共用 `NEXT_PUBLIC_ENABLE_AGENT_V2`（默认 `true`）。
5. **`dev/start-worker --env-file`**：改为按 dotenv 解析，不再按 shell 语法 source。

---

## 15.3 核心概念：应用、Workflow、Chatflow 与 DSL

### 五种应用类型，两个主角

官方《核心概念》把 **Workflow** 和 **Chatflow** 列为主要应用类型，另外还有三种更基础的类型：**聊天机器人（Chatbot）、Agent、文本生成器（Text Generator）**。它们在底层跑的是同一套工作流引擎，只是界面更传统。

| 对比项 | Workflow | Chatflow |
|--------|----------|----------|
| 交互方式 | 从头到尾运行一次：输入 → 处理 → 输出 | 每轮对话都会触发整条流程，生成回复前先跑一遍 |
| 典型场景 | 自动报告、数据处理管线、批量任务 | 交互式助手、引导式问答、结构化对话 |
| 起始节点 | 用户输入 **或** 触发器（按计划 / Webhook / 集成事件自动启动） | 只能是用户输入 |
| 结束节点 | 输出节点（可选） | 直接回复节点（必需） |
| 会话能力 | 无内置多轮会话 | 支持会话变量、LLM 节点记忆、流式输出文本/图片/文件 |

> 记住一句：**Workflow 是"跑一次的任务"，Chatflow 是"在任务外面套了一层对话"。** 需要定时跑（触发器）就选 Workflow；需要多轮记忆就选 Chatflow。

### 节点：把 Agent 拆成可拼接的积木

Dify 官方文档中的节点覆盖了本教程前面章节的大部分概念：

- **LLM / Agent / 知识检索 / 知识库（Agent Knowledge Retrieval）**：对应第2章的模型调用、第4章的 Agent、第16章会展开的 RAG；
- **问题分类器 / If-Else / 变量聚合器 / 变量赋值**：分支与路由；
- **迭代（Iteration）/ 循环（Loop）**：批量处理数组或反复打磨；
- **人工介入（Human Input）**：暂停工作流等待人输入——和[第14章](../14-langgraph/README.md)的 `interrupt()` 是同一个问题的两种解法；
- **开始 / 用户输入 / 输出 / 直接回复 / 触发器**：流程的入口和出口；
- **代码 / 工具 / HTTP 请求等**：当内置节点不够用时，把自定义逻辑塞进流程。

### Dify DSL 与 `.ifpkg` 应用包

**Dify DSL** 是 Dify 用来描述应用的 **YAML** 格式：记录应用的节点、提示词、变量和各项设置，但**不包含日志、知识库这类数据**。导出应用写出的就是 DSL，导入时再按 DSL 重建应用——分享模板、在工作空间或实例之间迁移都靠它。

**1.18.0 起有个变化**：导出应用得到的是**应用包（`.ifpkg`）**，里面除了 DSL 文件，还包含应用需要的文件（例如上传的图标，以及 Agent 的 Skill 和文件）；更早版本只导出 `.yml` 文件。

> 工程建议：如果你想把画布改动纳入 Git 评审，就把导出的 DSL / `.ifpkg` 当作文本资产提交；但要注意它只是"应用结构快照"，不包含知识库内容，也不等于自动化测试。

### 知识库与可观测性

- **两类知识库**：官方文档区分 **Agent 知识库** 和 **经典知识库**。Workflow、Chatflow 和 New Agent 两类都能用；聊天机器人、文本生成器和旧版 Agent 只能用经典知识库。两者在数据源、文件大小上限、可配置项（分段、索引、检索）、同步策略上不同——做 RAG 前先翻《知识库概览》，第16章会系统展开 RAG。
- **追踪**：Dify 支持把应用或 Agent 每次运行的追踪通过 **OpenTelemetry（OTLP over HTTP，不是 gRPC）** 发到你的观测后端；每个应用独立配置，同一时间只能发到一个追踪供应商（要发多处就先发到 Collector 再分发）。这和[第13章](../13-agent-evals/README.md)的 OTel GenAI 是同一套思路。

---

## 15.4 自部署：Docker Compose 最小步骤

**官方要求（自部署文档）**：CPU 至少 2 核、内存至少 4 GiB；Docker Compose **2.35.0 或更高版本**；需要 Git 下载源码、OpenSSL 生成令牌。

> **诚实交代**：作者没有在当前环境里实际启动 Dify 容器；以下命令逐条来自 Dify 官方《使用 Docker Compose 部署 Dify》文档（2026-12-18 抓取）。

```bash
# 1. 检查 Docker Compose 版本：官方要求 2.35.0 及以上
docker compose version

# 2. 克隆指定 Release 标签（这里以最新稳定版 1.21.0 为例），--depth 1 只拉最新一次提交
git clone --branch 1.21.0 --depth 1 https://github.com/langgenius/dify.git

# 3. 进入 Docker 编排目录
cd dify/docker

# 4. 从模板生成配置文件 .env
cp .env.example .env

# 5. 生成 32 字节随机十六进制令牌，供 Agent 的本地沙箱使用
openssl rand -hex 32

# 6. 编辑 .env，把上面命令的输出写入 DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN
#    （Agent 后端和本地沙箱需要共享这个令牌才能启动）

# 7. 后台启动全部服务
docker compose up -d

# 8. 查看容器状态：长运行服务应为 Up 或 healthy；init_permissions 是一次性任务，应为 Exited (0)
docker compose ps --all
```

启动后在浏览器打开 `http://localhost/install` 创建管理员账户，再到 `http://localhost` 登录。默认 HTTP 端口是 `80`；如果被占用，在 `docker/.env` 中设置 `EXPOSE_NGINX_PORT` 换成其他端口。

> **升级提醒**：如果你从 1.21.0 之前的版本升上来，先回看 15.2 节的破坏性变更，尤其是 `DIFY_AGENT_API_TOKEN` 不配会导致受保护路由直接 503。

---

## 15.5 把应用当 API：Service API 与两个示例

### API 约定

Dify 官方《API 快速开始》讲得很直接：**每个发布的应用同时就是一个 REST API**。要点：

- 在应用里创建 **App API Key**（只作用于该应用，可服务该应用的所有终端用户）；调用时用 `user` 字段区分不同终端用户；
- 认证方式：请求头 `Authorization: Bearer <API_KEY>`；
- **API Key 只放后端**，不要写进前端代码或客户端请求；
- 基础地址：Dify Cloud 是 `https://api.dify.ai/v1`；自部署换成你自己的 API 基础地址（本地自部署通常填 `http://localhost/v1`，以你的实际访问地址为准）；
- Workflow 应用执行接口是 `POST /workflows/run`，**要求工作流已发布**，请求体核心字段：
  - `inputs`：对象，键要和应用的「用户输入」节点变量对应；
  - `response_mode`：`blocking`（阻塞式，一次性返回 JSON）或 `streaming`（SSE 事件流）；
  - `user`：终端用户标识；
- `blocking` 响应里，`workflow_run_id` 在顶层，结果在 `data` 下（`status`、`outputs`、`error`、`elapsed_time`、`total_tokens`、`total_steps` 等）；
- 官方提示：耗时长的阻塞式调用有被代理切断的风险，面向用户或长任务建议用 `streaming`；
- **会话隔离**：Service API 创建的会话与 WebApp 界面创建的会话相互隔离；对话型应用的 `conversation_id` 由首次调用生成，后续带同一个 `conversation_id` 才续得上。

**环境变量说明**：本章沿用本项目统一的三个变量名——`API_KEY` 放 Dify 的 App API Key，`BASE_URL` 放 Dify Service API 基础地址（跑本章时不要沿用第2章的 OpenAI 地址）；本章用不到 `MODEL`，因为模型是在 Dify 应用的节点里配置的。

```bash
# 以自部署为例：API_KEY 填 Dify 应用的 App API Key，BASE_URL 指向本地 Dify 的 /v1
export API_KEY="your-api-key"
export BASE_URL="http://localhost/v1"
```

### 示例 1：阻塞模式调用 Workflow

脚本假设你的 Workflow 有一个叫 `query` 的文本输入变量、一个输出变量 `result`；如果你的变量名不同，改 `inputs` 里的键即可。

```python
# 01_run_workflow.py —— 用阻塞模式调用已发布的 Dify Workflow 应用
# 依赖：只用 Python 标准库（Python 3.11+ 即可，无需 pip install 任何包）
# 需要环境变量（沿用本项目统一命名，见 code/README.md）：
#   API_KEY  = Dify 应用的 App API Key（在应用「访问 API / API Access」页面创建）
#   BASE_URL = Dify Service API 基础地址；自部署通常是 http://localhost/v1，
#              Dify Cloud 是 https://api.dify.ai/v1
# 注意：本章用不到 MODEL，模型是在 Dify 应用的节点里配置的。
import json
import os
import sys
import urllib.error
import urllib.request

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "http://localhost/v1").rstrip("/")


def run_workflow(query: str, user: str = "chapter15-demo") -> dict:
    """调用 POST {BASE_URL}/workflows/run，阻塞等待工作流跑完。"""
    # 请求体字段来自官方 OpenAPI：inputs 要和应用的「用户输入」节点变量对应；
    # response_mode 可选 blocking / streaming；user 是终端用户标识，由调用方提供。
    payload = {
        "inputs": {"query": query},  # 若你的工作流输入变量不叫 query，改这里
        "response_mode": "blocking",  # 等全部节点跑完后一次性返回 JSON
        "user": user,
    }
    request = urllib.request.Request(
        f"{BASE_URL}/workflows/run",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {API_KEY}",  # 应用 API Key，只放在后端
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # HTTP 错误（如 401 密钥错误、400 请求参数错误，例如工作流未发布）把响应体一并打出来，方便排查
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc


if __name__ == "__main__":
    # 命令行第一个参数作为 query；不传就用默认问题
    question = sys.argv[1] if len(sys.argv) > 1 else "用一句话介绍 Dify"
    result = run_workflow(question)
    data = result.get("data", {})
    print("workflow_run_id：", result.get("workflow_run_id"))
    print("status：", data.get("status"))
    print("outputs：", json.dumps(data.get("outputs", {}), ensure_ascii=False))
    print("elapsed_time：", data.get("elapsed_time"), "秒")
    print("total_tokens：", data.get("total_tokens"))
```

**示意输出**（真实内容取决于你在 Dify 里搭的工作流；下面是按官方阻塞响应结构写的示例，**不是作者实跑结果**）：

```text
workflow_run_id： fb47b2e6-5e43-4f90-be01-d5c5a088d156
status： succeeded
outputs： {"result": "Dify 是一个用于构建 AI 工作流的开源平台。"}
elapsed_time： 1.23 秒
total_tokens： 150
```

### 示例 2：流式模式与 SSE 解析

官方《处理流式响应》给了几条关键规则，写代码前务必记住：

- 除 `ping` 外，每个事件是一行 `data: ` 加一个 JSON 对象，空行分隔；
- **第一帧固定是 `ping`**（形式是不带 `data:` 的 `event: ping` 行），运行期间约每 10 秒还会 ping 一次；不要把它当受理信号，**以第一个 `data:` 事件为准**；
- 只处理以 `data: ` 开头的行，其余（空行、`event: ping`）跳过；
- 对 **Workflow** 应用，输出从 `workflow_finished` 事件的 `data.outputs` 读取；
- 流打开后失败时 **HTTP 状态码仍是 200**：节点失败看 `node_finished` / `workflow_finished` 的 `status: "failed"`，其他失败以携带 `status`、`code`、`message` 的 `error` 事件结束；
- `task_id` 用于停止任务，`workflow_run_id` 用于重连或查询运行结果；收到 `workflow_run_id` 就保存。断线后可用 `GET /workflow/{workflow_run_id}/events` 恢复事件流。

```python
# 02_stream_workflow.py —— 用流式模式调用已发布的 Dify Workflow 应用
# 依赖：只用 Python 标准库（Python 3.11+）
# 环境变量同 01_run_workflow.py：API_KEY = App API Key，BASE_URL = Dify Service API 地址
import json
import os
import sys
import urllib.error
import urllib.request

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "http://localhost/v1").rstrip("/")


def stream_workflow(query: str, user: str = "chapter15-demo") -> None:
    payload = {
        "inputs": {"query": query},
        "response_mode": "streaming",  # 让服务端以 SSE（text/event-stream）逐事件返回
        "user": user,
    }
    request = urllib.request.Request(
        f"{BASE_URL}/workflows/run",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as resp:
            # SSE 每行形如 `data: {...}`；保活帧是 `event: ping`（没有 data: 行），直接跳过
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line.startswith("data: "):
                    continue
                event = json.loads(line[len("data: "):])
                name = event.get("event")
                data = event.get("data") or {}
                if name == "workflow_started":
                    # 官方文档提醒：第一帧是 ping，第一个 data: 事件才算受理；保存 workflow_run_id
                    print("开始运行，workflow_run_id：", event.get("workflow_run_id"))
                elif name in {"node_started", "node_finished"}:
                    # 节点级事件字段较多，这里只打印事件名；排查时可把 event 整个打印出来
                    print("节点事件：", name)
                elif name == "workflow_finished":
                    # Workflow 的输出从 workflow_finished 事件的 data.outputs 读取
                    print("status：", data.get("status"))
                    print("outputs：", json.dumps(data.get("outputs", {}), ensure_ascii=False))
                    print("elapsed_time：", data.get("elapsed_time"), "秒")
                    print("total_tokens：", data.get("total_tokens"))
                elif name == "error":
                    # 流打开后失败时 HTTP 状态码仍是 200，错误通过流内 error 事件给出
                    detail = data if isinstance(data, dict) and data else event
                    print("流内错误：", detail.get("code"), detail.get("message"))
                    return
                else:
                    print("事件：", name)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "用一句话介绍 Dify"
    stream_workflow(question)
```

**示意输出**（下面是按官方事件结构造的示意，同样**不是真实 Dify 实跑结果**）：

```text
开始运行，workflow_run_id： fb47b2e6-5e43-4f90-be01-d5c5a088d156
节点事件： node_started
节点事件： node_finished
status： succeeded
outputs： {"result": "Dify 是一个用于构建 AI 工作流的开源平台。"}
elapsed_time： 1.23 秒
total_tokens： 150
```

> **验证记录（2026-12-18）**：两个脚本都通过了 `python3 tools/check_repo.py` 的 ast 语法检查；作者用 Python 标准库起了一个本地 mock HTTP 服务，模拟 `POST /workflows/run` 的阻塞响应与 SSE 响应（含 `event: ping` 帧、`workflow_started` / `node_started` / `node_finished` / `workflow_finished`），确认脚本发出的请求路径、请求头与请求体符合官方 OpenAPI，且能正确解析 `data.outputs` 等字段。**未连接真实 Dify 实例，也未调用真实模型**。

---

## 15.6 1.21 的三个新接口：MCP Server、外部 Agent 与 Agent 护栏

1.21.0 发布说明的重点是把 Dify 从"一个应用搭建平台"进一步变成"Agent 工作空间里的一个节点"。对读过本教程前面章节的读者，这三件事分别对应三种协作方式：

### 1）把 Dify 应用发布成 MCP 服务器（对应第9章）

官方文档《MCP 服务器》说明：在应用的**访问入口**标签页找到 **MCP 服务**卡片——**该功能默认禁用**——开启后 Dify 为应用生成唯一的 MCP 服务器地址，把它填进 Claude Desktop 或 Cursor（`.cursor/mcp.json` 的 `mcpServers`）等 MCP 客户端，就能像调用原生工具一样调用你的 Dify 应用。

1.21.0 发布说明补充：MCP 客户端可以触发 workflow / chatflow / agent，对长时间运行的任务做轮询或取消，并传入本地文件、取回生成结果。文档也提醒了现实问题：MCP 只解决通信层，如果应用本身要跑 30 秒，客户端照样等 30 秒；把复杂工作流拆小或加进度提示体验会更好。

### 2）在 Dify 工作流里编排外部 A2A Agent（对应第12章）

官方文档《连接外部 Agent》说明：在 Dify 之外运行的 Agent 可以通过 **A2A** 作为"外部 Agent"接入，然后像 Dify 自己搭的 Agent 一样用作工作流里的一个节点。要点：

- 由工作空间所有者和管理员在 **Agents → 外部 Agent** 中连接和管理；
- 需要对方的 **Agent Card 完整 URL**，例如 `https://agents.example.com/research/.well-known/agent-card.json`；
- 如果对方要求认证，目前只支持 **Bearer 令牌**，其他认证方式的 Agent 连不上；
- 点"验证连接"检查 Agent Card；测试 Agent 最多等 10 分钟，更久的任务要放到工作流里试。

1.21.0 发布说明把这一步写成 Opt-in 的 **External Agents（BYOA）**，需要启用单独的 `worker_external_agents` 服务；发布说明原文写的是 "A2A 1.0 agents"。

### 3）给 Agent 上护栏：会话与工具调用上限

- Chatflow 里的 Agent 节点可以逐节点选择 **Continue agent session**（跨轮携带对话历史和工作文件）或每轮清空重来；
- 可以给单个工具设置**每次运行的调用上限**，达到上限后 Agent 收到结构化反馈并用剩余工具继续，避免一个工具把预算烧光或卡住流程。

> 这三项都是**厂商在 1.21.0 发布说明里描述的产品能力**；是否需要、是否稳定，请以你的版本实测为准。

---

## 15.7 低代码 vs 代码优先：一张决策表

把 15.1 的三个问题展开成更具体的选型清单：

| 你的情况 | 更推荐 | 原因 |
|----------|--------|------|
| 流程固定、主要是"分类 → 检索 → LLM 生成 → 输出" | Dify Workflow | 拖完即发布，自带 WebApp / API / 日志 |
| 多轮客服、需要会话变量和引导式问答 | Dify Chatflow | 内置会话变量、记忆、流式输出、人工输入节点 |
| 业务同学要自己改提示词和分支 | Dify | 可视化降低协作门槛，改完点发布 |
| 要快速验证一个 Agent 产品原型 | Dify 或低代码 | 省掉模型接入、前端、部署的搭建时间 |
| 需要复杂状态机、循环、并发、自定义重试 | LangGraph / 代码优先 | 画布节点难以表达任意控制流（见第14章） |
| 已有 CI/CD、单元测试、Code Review 规范 | 代码优先，或 DSL + Git 混合 | 代码的测试和评审链路更成熟 |
| 要把能力做成多租户 SaaS | 先看许可证，通常需要商业授权 | Dify 禁止未经书面授权的多租户服务（见 15.8 节） |
| 既有代码 Agent，又有现成 Dify 流程 | 混合编排 | Dify 应用可当 REST API / MCP Server；Dify 也可通过 A2A 调外部 Agent |

**混合架构的三种常见接法**：

1. **代码 Agent → Dify**：把 Dify Workflow 当远程工具调用（`POST /workflows/run`），或把 Dify 应用开成 MCP 服务器让编码 Agent 直接发现（15.6 节）。
2. **Dify → 代码 Agent**：把 LangGraph / 其他框架写的 Agent 用 A2A 包一层，作为 Dify 的"外部 Agent"节点（第12章、15.6 节）。
3. **Dify → 代码**：用导出的 DSL / `.ifpkg` 做版本管理，把环境变量、密钥、知识库数据留在平台外单独管理。

作者的倾向是：**原型期用 Dify 换速度，生产期把核心控制流收回代码；或者反过来，只在代码 Agent 里把 Dify 当"已经调好的流程服务"。** 最怕的是两边各搭一半、状态互相同步——那会同时继承两边的复杂度。

---

## 15.8 许可证：开源不等于随便商用

GitHub API 把 Dify 的许可证识别为 `Other` / `NOASSERTION`，不是没写许可证，而是它用了**修改版 Apache License 2.0**。LICENSE 原文的附加条件（2026-12-18 抓取）摘要如下：

1. **允许商用**：可以作为其他应用的后端服务，也可以作为企业应用开发平台。但有两种情况**必须向版权方取得商业授权**：
   - **多租户服务**：未经 Dify 书面明确授权，不得用 Dify 源码运营多租户环境；在 Dify 的语境里，**一个 workspace 视为一个 tenant**；
   - **LOGO 与版权信息**：使用 Dify 前端时，不得移除或修改 Dify 控制台或应用中的 LOGO 与版权信息。前端指源码运行时的 `web/` 目录，或 Docker 运行的 `web` 镜像；不涉及前端的用法不受此限。
2. **贡献者条款**：贡献者同意生产方可以根据需要调整开源协议（更严或更宽松），且贡献的代码可被用于商业用途（包括云业务）。
3. 除上述附加条件外，其余权利与限制遵循 Apache License 2.0；文件末尾版权归 LangGenius, Inc.（© 2025）。

> 这不是法律意见。要在公司里拿 Dify 做对外多租户产品，先让法务读一遍 LICENSE 原文，必要时联系 Dify 谈商业授权。

---

## 15.9 踩坑记录

1. **1.21.0 升级后受保护路由 503**：`DIFY_AGENT_API_TOKEN` 没配或为空会 fail-closed。`agent_backend` 的 `DIFY_AGENT_API_TOKEN` 要与 `api` / `worker` 的 `AGENT_BACKEND_API_TOKEN` 一致且非空；生产环境别沿用 Docker Compose 里的开发默认值。
2. **旧导出命令被删**：1.21.0 移除了 `flask export-app-messages`，脚本里要改成 `flask export-app-logs`；同时给 `conversation-log-exports/`、`workflow-log-exports/`、`agent-log-exports/` 配好 7 天生命周期规则，因为导出文件只保留 7 天。
3. **MySQL 升级后写事务失败**：1.21.0 在 `DB_TYPE=mysql` 下强制 `READ COMMITTED`，并要求 `binlog_format` 为 `ROW` 或 `MIXED`；如果还是 `STATEMENT` 会报错。
4. **自部署起不来**：先查 Docker Compose 是否 ≥ 2.35.0、内存是否 ≥ 4 GiB；`.env` 里 `DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN` 是否用 `openssl rand -hex 32` 生成并填好；`init_permissions` 显示 `Exited (0)` 是正常的。
5. **调用 `/workflows/run` 报输入错误**：`inputs` 的键必须和应用「用户输入」节点的变量名完全对应，不是随便传 `query`；而且应用必须先**发布**，草稿不能调。
6. **阻塞调用被网关掐断**：官方文档提醒长耗时请求会被代理中断；长任务改用 `response_mode: "streaming"`，或者把应用发布为 MCP 服务器，由 MCP 客户端轮询/取消（1.21.0 的 MCP 能力，见 15.6 节）。
7. **SSE 第一帧不是业务事件**：第一帧固定是 `event: ping`（没有 `data:` 行），不要把它当受理信号；解析时只处理 `data: ` 开头的行。Workflow 的最终输出看 `workflow_finished` 的 `data.outputs`。
8. **流内报错但 HTTP 还是 200**：流打开后失败不会改状态码，要检查 `error` 事件或 `node_finished` / `workflow_finished` 里的 `failed` 状态，别只看 `resp.status`。
9. **Service API 的会话在 WebApp 里看不到**：官方文档说明 Service API 创建的会话与 WebApp 会话相互隔离；对话型应用只有带同一个 `conversation_id` 才续接上下文。
10. **导出文件变了**：1.18.0 起导出的是 `.ifpkg` 应用包（DSL + 图标、Agent Skill 等文件），不再是单独的 `.yml`；且 DSL 里不包含日志和知识库。
11. **`NEXT_PUBLIC_ENABLE_AGENT_V2_IN_CHATFLOW` 不生效了**：1.21.0 已移除它，统一用 `NEXT_PUBLIC_ENABLE_AGENT_V2`（默认 `true`）。
12. **MCP 服务卡片找不到**：在应用的「访问入口」标签页，默认是禁用状态；要手动开启才会生成服务器地址。
13. **外部 Agent 连不上**：目前只支持 Agent Card URL + 可选 Bearer 令牌；其他认证方式不支持；1.21.0 还需要启用 `worker_external_agents` 服务。
14. **多租户商用前没看许可证**：Dify 的修改版 Apache 2.0 对多租户和前端 LOGO 都有附加条件，不是纯 Apache 2.0。

---

## 15.10 动手练习

### 练习1：搭一个最小 Workflow 并用脚本调用（难度：简单）

按 15.4 节用 Docker Compose 自部署 Dify（或使用 Dify Cloud），在 Studio 新建一个 Workflow：

1. 开始节点加一个文本输入变量，命名为 `query`；
2. 接一个 LLM 节点，提示词里引用 `query`；
3. 接输出节点，输出变量命名为 `result`；
4. 点**发布**，在应用「访问 API」页面创建 App API Key；
5. 运行 `python code/ch15_dify/01_run_workflow.py "Dify 适合什么场景？"`，确认能看到 `status： succeeded` 和 `outputs`。

### 练习2：对比阻塞与流式（难度：中等）

在练习1的基础上运行 `python code/ch15_dify/02_stream_workflow.py`，并做两件事：

- 在脚本里打印每个 `node_started` / `node_finished` 的原始 JSON，观察事件字段；
- 把 LLM 节点换成一个明显报错的配置（例如故意填错模型名），观察流内 `error` 事件或 `workflow_finished.status = failed` 时 HTTP 状态码是不是仍然是 200，并记录你的观察。

### 练习3：设计一套混合方案（难度：困难）

假设公司要做一个"客服工单分析 Agent"：需要读工单、查内部知识库、必要时调用订单系统接口，并且要过内部的安全测试。请写一份一页纸方案，回答：

1. 哪些部分放在 Dify（例如知识库检索 + 首次分类），哪些部分必须写代码（例如订单系统鉴权、复杂重试、自动化测试）？
2. 两边用什么接口连接：Dify Service API、MCP Server，还是 A2A External Agent？各自需要什么凭据？
3. 如果要对外做多租户 SaaS，许可证上需要做什么准备？

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：记得点“发布”，否则 API 调到的是草稿；API Key 在应用“访问 API”页创建，不是全局设置。
- **练习2**：SSE 事件以 data: 行分隔；业务失败时 HTTP 仍可能是 200，要看 status 字段而不是状态码。
- **练习3**：检索/分类放 Dify，鉴权/重试/测试写代码；用 Service API 或 MCP 连接；多租户 SaaS 先核对修改版 Apache 2.0 的附加条件（15.8）。

</details>


---

## 15.11 小结

| 知识点 | 核心内容 |
|--------|---------|
| 什么时候用 Dify | 流程相对固定、想快速发布 WebApp/API、内置模型与知识库；复杂控制流与强测试要求仍适合代码优先 |
| 应用类型 | 主推 Workflow（单轮任务）与 Chatflow（多轮对话）；另有 Chatbot、Agent、Text Generator |
| Dify DSL | YAML 描述应用结构（节点、提示词、变量），不含日志和知识库；1.18.0 起导出 `.ifpkg` 应用包 |
| 自部署 | ≥2 核 4 GiB、Docker Compose ≥2.35.0；`cp .env.example .env`、`DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN`、`docker compose up -d` |
| Service API | App API Key + Bearer；`POST /workflows/run`，`inputs` / `response_mode` / `user`；Cloud 基础地址 `https://api.dify.ai/v1` |
| 流式解析 | 第一帧是 `ping`；只处理 `data: ` 行；Workflow 输出看 `workflow_finished.data.outputs`；流内错误 HTTP 仍是 200 |
| 1.21 新接口 | Dify MCP Server（默认禁用，开启后生成地址）、External Agents（A2A，opt-in）、Agent 会话与工具调用上限 |
| 许可证 | 修改版 Apache 2.0：多租户运营需书面授权；前端不得改 LOGO / 版权；其余遵循 Apache 2.0 |

一句话总结：

> **低代码平台不是"给不会写代码的人用的玩具"，而是把模型接入、知识库、编排、发布和日志整合成一个产品；知道它的边界和许可证，才能在该用的时候用对它。**

---

## 接下来学什么

- 回看[第9章 MCP](../09-mcp/README.md)：把 Dify 应用发布成 MCP 服务器，和"工具即插即用"是同一套思路
- 回看[第12章 A2A](../12-multi-agent-a2a/README.md)：Dify 1.21 的外部 Agent 就是 A2A 的落地用法
- 回看[第14章 LangGraph](../14-langgraph/README.md)：复杂状态、循环和人机中断，代码优先怎么做得更细
- 重读[第13章 评估与可观测性](../13-agent-evals/README.md)：把 Dify 的追踪接到 OpenTelemetry 后，用同一套方法评
- 下一章：[第16章 RAG 知识库 Agent](../16-rag-agent/README.md) —— 切块、BM25 检索、引用审计与分层评估

---

> 上一章：[第14章：LangGraph 实战](../14-langgraph/README.md)
>
> 返回：[项目首页](../../README.md)
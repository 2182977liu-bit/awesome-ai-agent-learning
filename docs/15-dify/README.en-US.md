# Chapter 15: Dify and Low-Code Platforms — When Is a Drag-and-Drop Agent Worth More Than Code?

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **[简体中文](README.md)** | **English** (this page)

> **📌 Source statement for this chapter (original + first-hand verification)**
> The explanations, code, pitfall notes, and exercises in this chapter are original. Statements about features, version numbers, API fields, and licensing were checked against the official Dify documentation, GitHub Releases, the repository's LICENSE text, and GitHub API measurements (check date: **2026-12-18**).
> Repository data measured on that date: `langgenius/dify` has **163,262 stars / 25,878 forks**, is not archived, last pushed at `2026-12-18T06:31:03Z`, and its latest release is **1.21.0** (published `2026-12-11`).
> The two Python examples in this chapter use **only the standard library**, but they need a reachable Dify instance with a published Workflow app to actually run. The author **did not run them against a real Dify instance**; they were only checked against a local mock HTTP server for request construction and response parsing (see section 15.5).
>
> | Source | Used for |
> |------|------|
> | [Dify GitHub repository](https://github.com/langgenius/dify) · [Releases](https://github.com/langgenius/dify/releases) · [1.21.0 release notes](https://github.com/langgenius/dify/releases/tag/1.21.0) | Measured repository data, version numbers, 1.21.0 features and breaking changes |
> | [Dify LICENSE](https://github.com/langgenius/dify/blob/main/LICENSE) | Additional conditions of the modified Apache 2.0 license (multi-tenant, logo, contributor terms) |
> | [Dify docs: Key Concepts](https://docs.dify.ai/en/learn/key-concepts) · [Workflow & Chatflow](https://docs.dify.ai/en/cloud/use-dify/build/workflow-chatflow) | App types, Workflow vs Chatflow, Dify DSL and `.ifpkg` app packages |
> | [Dify docs: Deploy with Docker Compose](https://docs.dify.ai/en/self-host/quick-start/docker-compose) | Hardware requirements, Docker Compose version, startup steps and environment variables |
> | [Dify docs: API Quick Start](https://docs.dify.ai/en/api-reference/guides/get-started) · [Run Workflow](https://docs.dify.ai/en/api-reference/workflow-runs/run-workflow) · [Handling streaming responses](https://docs.dify.ai/en/api-reference/guides/streaming) | Service API base URL, authentication, `/workflows/run` request/response fields, SSE event parsing |
> | [Dify docs: MCP Server](https://docs.dify.ai/en/cloud/use-dify/publish/publish-mcp) · [Connect an External Agent](https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents) | Publishing an app as an MCP server, connecting external agents over A2A |
> | [Dify docs: Knowledge overview](https://docs.dify.ai/en/cloud/use-dify/knowledge/overview) · [Integrate with OpenTelemetry](https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry) | The two kinds of knowledge bases, trace export |
>
> Full sources and a description of the changes are in [SOURCES.en-US.md](../../SOURCES.en-US.md).

---

## 15.1 Ask Three Questions First: Drag-and-Drop or Code?

[Chapter 14](../14-langgraph/README.en-US.md) just used LangGraph to draw an Agent as "a graph that can pause". This chapter takes another route: instead of writing orchestration code, you drag nodes, wire them up, and configure models and tools on a browser canvas — that is how low-code Agent platforms such as **Dify** work.

The two are not "advanced" versus "outdated"; they are tools for different constraints. Before you start, ask three questions:

1. **Who builds it and who changes it?** If the flow is maintained mostly by business teams who frequently edit prompts and branches, a visual canvas has a much lower barrier to entry. If the maintainers are engineers and changes go through code review, code-first is handier.
2. **How complex is the flow?** A mostly straight-line "model + knowledge base + tools + output" pipeline fits drag-and-drop well. Once you need complex loops, fine-grained state machines, custom concurrency, and retries, canvas nodes start to feel awkward (the StateGraph from Chapter 14 fits better).
3. **What business will it serve?** If you plan to wrap the platform as a multi-tenant SaaS or remove the console logo from an external-facing UI, read the license first (section 15.8) — Dify is not plain Apache 2.0.

The table below is the author's engineering judgment (not an official Dify conclusion). It lays out the trade-offs first:

| Dimension | Code-first (LangGraph, Agents SDK, hand-written loops) | Low-code platform (Dify) |
|------|--------------------------------------------|--------------------|
| Barrier to entry | Python, API docs, dependency management | Drag nodes and fill forms in a browser; prompt-writing skills get you started |
| Iteration speed | Edit logic → run tests → deploy; you build the pipeline | Edit the canvas and click publish; WebApp / API are available right away |
| Complex control flow | Arbitrary loops, state, branches, concurrency | Provides If-Else, Iteration, Loop, Human Input, Agent, and more; deep customization is bounded by available nodes |
| Version control and review | Git diff, code review, unit tests come naturally | You can export the DSL as text, but reviewing canvas changes and automated testing need separate arrangements |
| Models and knowledge | Choose SDKs and maintain the retrieval pipeline yourself | Built-in model provider integrations, knowledge bases, and knowledge pipelines (official docs) |
| Publishing | Write and package your own service | One-click publish as a WebApp, REST API, or MCP server |
| Operations and observability | Your own logs, traces, and alerts | Built-in run logs, CSV export, and OpenTelemetry tracing configuration |
| Deployment | One process or container, placed wherever you like | Self-hosting runs a whole set of containers (Docker Compose); official minimum 2 cores, 4 GiB |
| License boundaries | Depends on the frameworks you choose | Modified Apache 2.0 with extra conditions on multi-tenancy and frontend logo |

In one sentence: **Dify packages "model access + knowledge base + visual orchestration + publishing + logs" into one product; code-first leaves the choices and the complexity to you.**

---

## 15.2 What Dify Is: A Capability Snapshot as of December 2026

Dify's official repository describes itself as: "Build Agentic workflows, RAG pipelines, with rich AI model and tool support on one collaborative workspace." The docs page *Key Concepts* puts it this way: Dify is made for agentic app building — in **Studio** you quickly build agentic workflows through a drag-and-drop interface and publish them as apps, and published apps can be accessed via **API, the web, or as an MCP server**.

**Measured repository data (2026-12-18, GitHub API)**:

| Item | Measured value |
|------|--------|
| Repository | `langgenius/dify` |
| Stars / Forks | 163,262 / 25,878 |
| Archived | No (`archived=false`) |
| Last push | 2026-12-18 (`pushed_at=2026-12-18T06:31:03Z`) |
| Latest release | **1.21.0** (`2026-12-11T07:49:12Z`) |
| Recent cadence | 1.19.0 (11-04) → 1.20.0 (11-18) → 1.21.0 (12-11); roughly one or two minor releases a month |
| License | GitHub detects `Other` (`NOASSERTION`); actually a modified Apache 2.0, see section 15.8 |

**Notable changes in the 1.21.0 release notes** (the following is a summary of the **vendor's release notes**, not an industry standard):

- **Dify MCP server**: the release notes say built-in MCP support works out of the box, and MCP clients such as Claude Code, Codex, and WorkBuddy can discover and operate apps in the workspace — trigger workflows / chatflows / agents, poll or cancel long-running runs, pass in local files, and fetch generated results.
- **External Agents (BYOA, opt-in)**: workflows can orchestrate external agents connected over **A2A**, with Agent Card verification, refreshed capability descriptions, on-demand tests, and trace inspection. The release notes state that a dedicated `worker_external_agents` service is required.
- **Agent guardrails**: New Agent nodes can be used directly in Chatflows; each Agent node can choose whether to continue the session across turns; a per-run call cap can be set on individual tools, and when a tool hits the cap the Agent receives structured feedback and continues with its remaining tools.
- **CSV log export**: console logs can be exported asynchronously to CSV (downloadable for 7 days); the CLI equivalent is `flask export-app-logs`.
- **Dify App Builder (Alpha, off by default)**: generates editable Workflow / Chatflow drafts from natural language; requires `DIFY_BUILDER_ENABLED=true` to enable.

**Breaking changes to read before upgrading (from the 1.21.0 release notes)**:

1. **`DIFY_AGENT_API_TOKEN` fail-closed**: when unset or blank, protected `dify-agent` routes (`/runs*`, `/execution-bindings*`, `/home-snapshots*`, etc.) return **HTTP 503**. Configure the same non-empty secret in `DIFY_AGENT_API_TOKEN` (`agent_backend`) and `AGENT_BACKEND_API_TOKEN` (`api` / `worker`), and override the Docker Compose dev default in production.
2. **`flask export-app-messages` removed**: the legacy JSONL.GZ export command is gone; use `flask export-app-logs` (CSV, supports `--app-id` / `--agent-id`).
3. **MySQL isolation level pinned to `READ COMMITTED`**: when `DB_TYPE=mysql`, `isolation_level="READ COMMITTED"` is enforced and `binlog_format` must be `ROW` or `MIXED`; write transactions fail under `STATEMENT`.
4. **`NEXT_PUBLIC_ENABLE_AGENT_V2_IN_CHATFLOW` removed**: Chatflow and Workflow now share `NEXT_PUBLIC_ENABLE_AGENT_V2` (default `true`).
5. **`dev/start-worker --env-file`**: now parsed as dotenv data instead of being sourced as shell syntax.

---

## 15.3 Core Concepts: Apps, Workflow, Chatflow, and DSL

### Five app types, two main characters

The official *Key Concepts* page lists **Workflow** and **Chatflow** as the main app types, alongside three more basic types: **Chatbot, Agent, and Text Generator**. They all run on the same workflow engine underneath; the basic types just come with simpler legacy interfaces.

| Aspect | Workflow | Chatflow |
|--------|----------|----------|
| Interaction | Runs once from start to finish: input → processing → output | Triggered on every turn of a conversation; the designed flow runs before each reply |
| Typical use | Automated reports, data pipelines, batch jobs | Interactive assistants, guided Q&A, structured conversations |
| Start node | User Input **or** Trigger (scheduled / webhook / integration event) | User Input only |
| End node | Output node (optional) | Answer node (required) |
| Conversation features | No built-in multi-turn session | Conversation variables, LLM node memory, streaming text/images/files |

> Remember: **a Workflow is "a task that runs once"; a Chatflow is "a task wrapped in a conversation layer".** Need scheduled runs (Trigger)? Pick Workflow. Need multi-turn memory? Pick Chatflow.

### Nodes: Agent building blocks you can wire together

Dify's node catalog covers most of the concepts from earlier chapters of this tutorial:

- **LLM / Agent / Knowledge Retrieval / Agent Knowledge Retrieval**: model calls from Chapter 2, the Agent from Chapter 4, and the RAG that Chapter 16 will expand;
- **Question Classifier / If-Else / Variable Aggregator / Variable Assigner**: branching and routing;
- **Iteration / Loop**: batch-process arrays or refine repeatedly;
- **Human Input**: pause a workflow and wait for a person — the same problem as `interrupt()` in [Chapter 14](../14-langgraph/README.en-US.md), solved another way;
- **Start / User Input / Output / Answer / Trigger**: flow entry and exit points;
- **Code / Tool / HTTP Request and more**: drop custom logic into the flow when built-in nodes are not enough.

### Dify DSL and `.ifpkg` app packages

**Dify DSL** is the **YAML** format Dify uses to describe an app: it records nodes, prompts, variables, and settings, but **not data such as logs or knowledge bases**. Exporting an app writes its DSL; importing rebuilds the app from that DSL — that is how templates are shared and apps move between workspaces or instances.

**One change since 1.18.0**: exporting an app produces an **app package (`.ifpkg`)**, which holds the DSL file plus the files the app needs (for example uploaded icons, and an Agent's skills and files). Earlier versions export only the `.yml` file.

> Engineering tip: if you want canvas changes reviewed in Git, commit the exported DSL / `.ifpkg` as a text asset. Just remember it is only a snapshot of the app structure — it does not contain knowledge-base data, and it is not the same as automated tests.

### Knowledge bases and observability

- **Two kinds of knowledge bases**: the official docs distinguish **Agent knowledge bases** and **classic knowledge bases**. Workflow, Chatflow, and New Agent apps can use both; Chatbot, Text Generator, and legacy Agent apps can only use classic knowledge bases. They differ in data sources, file-size limits, configurable options (chunking, indexing, retrieval), and sync policies — read the *Knowledge overview* before building RAG; Chapter 16 will cover RAG systematically.
- **Tracing**: Dify can send a trace for each app or Agent run to your observability backend via **OpenTelemetry (OTLP over HTTP, not gRPC)**. Each app is configured independently and can send to only one trace vendor at a time (fan out through a Collector if you need several). This is the same idea as the OTel GenAI material in [Chapter 13](../13-agent-evals/README.en-US.md).

---

## 15.4 Self-Hosting: Minimal Docker Compose Steps

**Official requirements (self-hosting docs)**: at least 2 CPU cores and 4 GiB of RAM; Docker Compose **2.35.0 or later**; Git to download the source and OpenSSL to generate a token.

> **Honest note**: the author did not actually start Dify containers in this environment; every command below comes from Dify's official *Deploy Dify with Docker Compose* page (fetched 2026-12-18).

```bash
# 1. Check the Docker Compose version: the official docs require 2.35.0 or later
docker compose version

# 2. Clone a specific release tag (latest stable 1.21.0 here); --depth 1 fetches only the latest commit
git clone --branch 1.21.0 --depth 1 https://github.com/langgenius/dify.git

# 3. Enter the Docker Compose directory
cd dify/docker

# 4. Create the config file .env from the template
cp .env.example .env

# 5. Generate a random 32-byte hex token for the agent's local sandbox
openssl rand -hex 32

# 6. Edit .env and put the output above into DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN
#    (the agent backend and its local sandbox share this token to start)

# 7. Start all services in the background
docker compose up -d

# 8. Check container status: long-running services should be Up or healthy;
#    init_permissions is a one-shot task and should show Exited (0)
docker compose ps --all
```

After startup, open `http://localhost/install` in a browser to create the admin account, then sign in at `http://localhost`. The default HTTP port is `80`; if it is taken, set `EXPOSE_NGINX_PORT` in `docker/.env` to another port.

> **Upgrade reminder**: if you are upgrading from a version before 1.21.0, review the breaking changes in section 15.2 first — especially that leaving `DIFY_AGENT_API_TOKEN` unset makes protected routes return 503.

---

## 15.5 Treating an App as an API: Service API and Two Examples

### API conventions

Dify's official *API Quick Start* puts it plainly: **every published app is also a REST API**. Key points:

- Create an **App API Key** inside the app (it applies only to that app and can serve all end users of that app); distinguish end users with the `user` field in calls;
- Authentication: request header `Authorization: Bearer <API_KEY>`;
- **Keep the API key on the backend only**; never put it in frontend code or client-side requests;
- Base URL: Dify Cloud is `https://api.dify.ai/v1`; for self-hosting, replace it with your own API base URL (local self-hosting usually uses `http://localhost/v1`; use your actual deployment address);
- The Workflow execution endpoint is `POST /workflows/run` and **requires a published workflow**. Core request fields:
  - `inputs`: an object whose keys match the variables of the app's User Input node;
  - `response_mode`: `blocking` (one JSON response when done) or `streaming` (SSE event stream);
  - `user`: end-user identifier;
- In a `blocking` response, `workflow_run_id` is at the top level and results sit under `data` (`status`, `outputs`, `error`, `elapsed_time`, `total_tokens`, `total_steps`, etc.);
- The official docs warn that long blocking calls risk being cut off by proxies; use `streaming` for user-facing or long-running tasks;
- **Conversation isolation**: conversations created through the Service API are isolated from those created in the WebApp UI; for conversational apps, `conversation_id` is generated on the first call, and later turns must pass the same `conversation_id` to continue.

**Environment variables**: this chapter keeps the project's three standard variable names — `API_KEY` holds the Dify App API Key and `BASE_URL` holds the Dify Service API base URL (do not reuse the OpenAI URL from Chapter 2 when running this chapter). This chapter does not use `MODEL`, because models are configured inside Dify app nodes.

```bash
# Self-hosted example: API_KEY is the Dify App API Key; BASE_URL points at local Dify /v1
export API_KEY="your-api-key"
export BASE_URL="http://localhost/v1"
```

### Example 1: Calling a Workflow in Blocking Mode

The script assumes your Workflow has a text input variable named `query` and an output variable named `result`; if your variable names differ, change the keys in `inputs`.

```python
# 01_run_workflow.py — call a published Dify Workflow app in blocking mode
# Dependencies: Python standard library only (Python 3.11+; no pip install needed)
# Environment variables (the project's standard names, see code/README.md):
#   API_KEY  = the Dify app's App API Key (create it on the app's "API Access" page)
#   BASE_URL = Dify Service API base URL; self-hosted is usually http://localhost/v1,
#              Dify Cloud is https://api.dify.ai/v1
# Note: this chapter does not use MODEL; models are configured in Dify app nodes.
import json
import os
import sys
import urllib.error
import urllib.request

API_KEY = os.getenv("API_KEY", "your-api-key")
BASE_URL = os.getenv("BASE_URL", "http://localhost/v1").rstrip("/")


def run_workflow(query: str, user: str = "chapter15-demo") -> dict:
    """Call POST {BASE_URL}/workflows/run and wait for the workflow to finish."""
    # Request fields come from the official OpenAPI spec: inputs must match the User Input node variables;
    # response_mode is blocking or streaming; user is the end-user identifier supplied by the caller.
    payload = {
        "inputs": {"query": query},  # change this if your workflow's input variable is not named query
        "response_mode": "blocking",  # return one JSON body after every node has finished
        "user": user,
    }
    request = urllib.request.Request(
        f"{BASE_URL}/workflows/run",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {API_KEY}",  # app API key, backend only
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Print the response body on HTTP errors (e.g. 401 bad key, 400 bad request such as an unpublished workflow) to ease debugging
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc


if __name__ == "__main__":
    # First CLI argument becomes query; otherwise use a default question
    question = sys.argv[1] if len(sys.argv) > 1 else "Introduce Dify in one sentence"
    result = run_workflow(question)
    data = result.get("data", {})
    print("workflow_run_id:", result.get("workflow_run_id"))
    print("status:", data.get("status"))
    print("outputs:", json.dumps(data.get("outputs", {}), ensure_ascii=False))
    print("elapsed_time:", data.get("elapsed_time"), "seconds")
    print("total_tokens:", data.get("total_tokens"))
```

**Illustrative output** (the real content depends on the workflow you build in Dify; the following follows the official blocking response structure and is **not** an actual run result):

```text
workflow_run_id: fb47b2e6-5e43-4f90-be01-d5c5a088d156
status: succeeded
outputs: {"result": "Dify is an open-source platform for building AI workflows."}
elapsed_time: 1.23 seconds
total_tokens: 150
```

### Example 2: Streaming Mode and SSE Parsing

Dify's *Handling streaming responses* page lists several rules to remember before coding:

- Except for `ping`, every event is one `data: ` line carrying a JSON object, terminated by a blank line;
- **The first frame is always `ping`** (an `event: ping` line without `data:`), and it repeats about every 10 seconds; do not treat it as an acceptance signal — **wait for the first `data:` event**;
- Only process lines starting with `data: `; skip everything else (blank lines, `event: ping`);
- For **Workflow** apps, read the output from `data.outputs` of the `workflow_finished` event;
- When a failure happens after the stream opens, **the HTTP status code stays 200**: node failures show up as `status: "failed"` in `node_finished` / `workflow_finished`, and other failures end the stream with an `error` event carrying `status`, `code`, and `message`;
- `task_id` is used to stop the task, `workflow_run_id` to resume or look up the run; save `workflow_run_id` as soon as you see it. After a disconnect, `GET /workflow/{workflow_run_id}/events` resumes the event stream.

```python
# 02_stream_workflow.py — call a published Dify Workflow app in streaming mode
# Dependencies: Python standard library only (Python 3.11+)
# Same environment variables as 01_run_workflow.py: API_KEY = App API Key, BASE_URL = Dify Service API base URL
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
        "response_mode": "streaming",  # ask the server to stream SSE (text/event-stream) events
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
            # Each SSE event line looks like `data: {...}`; keep-alive frames are `event: ping` (no data: line), skip them
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line.startswith("data: "):
                    continue
                event = json.loads(line[len("data: "):])
                name = event.get("event")
                data = event.get("data") or {}
                if name == "workflow_started":
                    # Official docs: the first frame is ping; the first data: event means accepted; save workflow_run_id
                    print("started, workflow_run_id:", event.get("workflow_run_id"))
                elif name in {"node_started", "node_finished"}:
                    # Node-level events carry many fields; print just the name here and dump event when debugging
                    print("node event:", name)
                elif name == "workflow_finished":
                    # For Workflow apps, read outputs from data.outputs of workflow_finished
                    print("status:", data.get("status"))
                    print("outputs:", json.dumps(data.get("outputs", {}), ensure_ascii=False))
                    print("elapsed_time:", data.get("elapsed_time"), "seconds")
                    print("total_tokens:", data.get("total_tokens"))
                elif name == "error":
                    # After the stream opens, failures keep HTTP 200 and arrive as an in-stream error event
                    detail = data if isinstance(data, dict) and data else event
                    print("in-stream error:", detail.get("code"), detail.get("message"))
                    return
                else:
                    print("event:", name)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "Introduce Dify in one sentence"
    stream_workflow(question)
```

**Illustrative output** (built from the official event structure; again **not** a real Dify run):

```text
started, workflow_run_id: fb47b2e6-5e43-4f90-be01-d5c5a088d156
node event: node_started
node event: node_finished
status: succeeded
outputs: {"result": "Dify is an open-source platform for building AI workflows."}
elapsed_time: 1.23 seconds
total_tokens: 150
```

> **Verification log (2026-12-18)**: both scripts passed the ast syntax check in `python3 tools/check_repo.py`. The author started a local mock HTTP server with the Python standard library, simulated the blocking response and the SSE response of `POST /workflows/run` (including the `event: ping` frame and `workflow_started` / `node_started` / `node_finished` / `workflow_finished`), and confirmed that the requests' path, headers, and body match the official OpenAPI spec and that fields such as `data.outputs` are parsed correctly. **No real Dify instance was contacted and no real model was called.**

---

## 15.6 Three New Interfaces in 1.21: MCP Server, External Agents, and Agent Guardrails

The headline of the 1.21.0 release notes is turning Dify from "an app-building platform" further into "a node inside an Agent workspace". For readers of the earlier chapters, these three items map to three ways of collaborating:

### 1) Publish a Dify app as an MCP server (maps to Chapter 9)

The official *MCP Server* docs explain: on the app's **Access** tab, find the **MCP Service** card — **disabled by default**. Turning it on makes Dify generate a unique MCP server URL for the app; paste that URL into an MCP client such as Claude Desktop or Cursor (under `mcpServers` in `.cursor/mcp.json`) and the client can call your Dify app like a native tool.

The 1.21.0 release notes add: MCP clients can trigger workflows / chatflows / agents, poll or cancel long-running runs, pass in local files, and fetch generated results. The docs also note a practical issue: MCP only handles the transport layer; if the app itself takes 30 seconds, the client still waits 30 seconds. Split complex workflows into smaller, faster operations or add progress indicators.

### 2) Orchestrate external A2A agents inside a Dify workflow (maps to Chapter 12)

The official *Connect an External Agent* docs explain: an agent that runs outside Dify can connect as an **external agent** over **A2A**, and then be used as a workflow step just like an agent built in Dify. Key points:

- Workspace owners and admins connect and manage them under **Agents → External Agents**;
- You need the full URL of the other side's **Agent Card**, e.g. `https://agents.example.com/research/.well-known/agent-card.json`;
- If the other side requires authentication, only a **Bearer token** is supported; agents requiring other auth methods cannot connect;
- Click "Verify connection" to check the Agent Card; testing an agent waits up to 10 minutes, and longer tasks should be tried inside a workflow.

The 1.21.0 release notes call this opt-in feature **External Agents (BYOA)** and say it requires enabling the separate `worker_external_agents` service; the release notes literally write "A2A 1.0 agents".

### 3) Guardrails for agents: sessions and tool-call caps

- Agent nodes in a Chatflow can choose **Continue agent session** per node (carry conversation history and working files across turns) or start clean every turn;
- A **per-run call cap** can be set on an individual tool; when the tool hits the cap, the Agent receives structured feedback and continues with its remaining tools, so one tool cannot burn through the budget or stall the run.

> All three are **product capabilities described by the vendor in the 1.21.0 release notes**; whether you need them and whether they are stable is for you to verify on your own version.

---

## 15.7 Low-Code vs Code-First: A Decision Table

Expanding the three questions from section 15.1 into a more concrete selection checklist:

| Your situation | Better fit | Why |
|----------|--------|------|
| A fixed flow that is mostly "classify → retrieve → LLM generate → output" | Dify Workflow | Publish right after dragging; WebApp / API / logs included |
| Multi-turn support, needing conversation variables and guided Q&A | Dify Chatflow | Built-in conversation variables, memory, streaming, Human Input nodes |
| Business teams want to edit prompts and branches themselves | Dify | Visual canvas lowers the collaboration barrier; edit and publish |
| Quickly validating an agent product prototype | Dify or low-code | Skips building model access, frontend, and deployment plumbing |
| Complex state machines, loops, concurrency, custom retries | LangGraph / code-first | Canvas nodes struggle to express arbitrary control flow (see Chapter 14) |
| Existing CI/CD, unit tests, code review standards | Code-first, or DSL + Git hybrid | Code testing and review pipelines are more mature |
| Building a multi-tenant SaaS | Read the license first; commercial license usually required | Dify forbids unauthorized multi-tenant service use (see section 15.8) |
| Both an existing code agent and existing Dify flows | Hybrid orchestration | Dify apps work as REST APIs / MCP servers; Dify can also call external agents over A2A |

**Three common hybrid patterns**:

1. **Code agent → Dify**: call a Dify Workflow as a remote tool (`POST /workflows/run`), or expose the Dify app as an MCP server for coding agents to discover (section 15.6).
2. **Dify → code agent**: wrap a LangGraph / other-framework agent in an A2A layer and use it as a Dify "external agent" node (Chapter 12, section 15.6).
3. **Dify → code**: version the exported DSL / `.ifpkg` in Git, and keep environment variables, secrets, and knowledge-base data outside the platform.

The author's inclination: **use Dify to buy speed during prototyping, and pull core control flow back into code for production; or the reverse — use Dify inside a code agent as an "already-tuned flow service".** The worst outcome is building half on each side with state synced back and forth — that inherits both sides' complexity.

---

## 15.8 The License: Open Source Does Not Mean Free-for-All Commercial Use

GitHub API reports Dify's license as `Other` / `NOASSERTION`. That does not mean there is no license; it uses a **modified Apache License 2.0**. Summary of the additional conditions in the LICENSE text (fetched 2026-12-18):

1. **Commercial use is allowed**: as a backend service for other applications or as an enterprise app development platform. But two situations **require a commercial license from the producer**:
   - **Multi-tenant service**: without explicit written authorization from Dify, you may not use the Dify source code to operate a multi-tenant environment; in Dify's context, **one workspace corresponds to one tenant**;
   - **Logo and copyright**: when using Dify's frontend, you may not remove or modify the logo or copyright information in the Dify console or applications. The frontend means the `web/` directory when running from source, or the `web` image when running via Docker; uses that do not involve the frontend are not restricted.
2. **Contributor terms**: contributors agree that the producer may adjust the open-source agreement to be stricter or looser as needed, and that contributed code may be used commercially (including cloud operations).
3. Apart from these additional conditions, all other rights and restrictions follow Apache License 2.0; the file ends with copyright LangGenius, Inc. (© 2025).

> This is not legal advice. If you plan to use Dify for an external multi-tenant product in your company, have legal counsel read the LICENSE text and contact Dify about a commercial license if needed.

---

## 15.9 Pitfall Records

1. **Protected routes return 503 after upgrading to 1.21.0**: `DIFY_AGENT_API_TOKEN` fails closed when unset or blank. The `agent_backend` value `DIFY_AGENT_API_TOKEN` must match the `api` / `worker` value `AGENT_BACKEND_API_TOKEN` and be non-empty; do not keep the Docker Compose dev default in production.
2. **Old export command removed**: 1.21.0 removes `flask export-app-messages`; change scripts to `flask export-app-logs`, and configure 7-day lifecycle rules for `conversation-log-exports/`, `workflow-log-exports/`, and `agent-log-exports/`, because exported files are kept for only 7 days.
3. **Write transactions fail after the MySQL upgrade**: 1.21.0 enforces `READ COMMITTED` under `DB_TYPE=mysql` and requires `binlog_format` to be `ROW` or `MIXED`; `STATEMENT` fails.
4. **Self-hosting will not start**: check Docker Compose ≥ 2.35.0 and at least 4 GiB RAM; make sure `DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN` in `.env` is generated with `openssl rand -hex 32`; `init_permissions` showing `Exited (0)` is normal.
5. **`/workflows/run` reports an input error**: keys in `inputs` must exactly match the variable names of the app's User Input node — you cannot pass an arbitrary `query`; and the app must be **published**; drafts are not callable.
6. **Blocking calls cut off by a gateway**: the official docs warn that long requests can be interrupted by proxies; use `response_mode: "streaming"` for long tasks, or publish the app as an MCP server and let an MCP client poll or cancel (the 1.21.0 MCP capability; see section 15.6).
7. **The first SSE frame is not a business event**: the first frame is always `event: ping` (without a `data:` line); do not treat it as an acceptance signal. Only parse lines starting with `data: `. The final Workflow output lives in `data.outputs` of `workflow_finished`.
8. **In-stream errors still return HTTP 200**: after the stream opens, failures do not change the status code. Check `error` events or `failed` status in `node_finished` / `workflow_finished`; do not rely on `resp.status` alone.
9. **Service API conversations do not show up in the WebApp**: the official docs state that Service API conversations are isolated from WebApp conversations. Conversational apps continue context only when the same `conversation_id` is passed.
10. **Exports changed**: since 1.18.0 the export is an `.ifpkg` app package (DSL plus icons, Agent skills, and other files), no longer a standalone `.yml`; and the DSL contains neither logs nor knowledge bases.
11. **`NEXT_PUBLIC_ENABLE_AGENT_V2_IN_CHATFLOW` stopped working**: removed in 1.21.0; use `NEXT_PUBLIC_ENABLE_AGENT_V2` uniformly (default `true`).
12. **Cannot find the MCP Service card**: it is on the app's Access tab and disabled by default; turn it on manually to generate the server URL.
13. **External agent will not connect**: only Agent Card URL + optional Bearer token are supported; other auth methods are not; 1.21.0 also requires enabling the `worker_external_agents` service.
14. **Using Dify for multi-tenant commercial service without reading the license**: Dify's modified Apache 2.0 has extra conditions on multi-tenancy and frontend logo; it is not plain Apache 2.0.

---

## 15.10 Hands-On Exercises

### Exercise 1: Build a Minimal Workflow and Call It from the Script (Easy)

Self-host Dify with Docker Compose as in section 15.4 (or use Dify Cloud), then create a Workflow in Studio:

1. Add a text input variable named `query` to the Start node;
2. Connect an LLM node and reference `query` in the prompt;
3. Connect an Output node and name the output variable `result`;
4. Click **Publish**, then create an App API Key on the app's API Access page;
5. Run `python code/ch15_dify/01_run_workflow.py "What is Dify good for?"` and confirm you see `status: succeeded` and `outputs`.

### Exercise 2: Compare Blocking and Streaming (Medium)

On top of Exercise 1, run `python code/ch15_dify/02_stream_workflow.py`, then do two things:

- Print the raw JSON of each `node_started` / `node_finished` event to inspect its fields;
- Break the LLM node on purpose (for example, enter a wrong model name) and check whether the HTTP status code is still 200 when the stream carries an `error` event or `workflow_finished.status = failed`, and record what you observe.

### Exercise 3: Design a Hybrid Architecture (Hard)

Suppose your company wants a "customer-support ticket analysis agent" that reads tickets, searches an internal knowledge base, calls the order system when necessary, and must pass internal security testing. Write a one-page plan answering:

1. Which parts belong in Dify (e.g. knowledge retrieval + first-pass classification) and which must be code (e.g. order-system auth, complex retries, automated tests)?
2. Which interface connects the two sides: Dify Service API, MCP Server, or A2A External Agent? What credentials does each need?
3. If you plan an external multi-tenant SaaS, what license preparations are needed?

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Remember to click Publish, otherwise the API hits the draft; the App API Key is created on the app's "Access API" page, not in global settings.
- **Ex2**: SSE events are separated by data: lines; on business failure HTTP may still be 200 — read the status field, not the status code.
- **Ex3**: Retrieval/classification in Dify; auth/retry/testing in code; connect via Service API or MCP; for multi-tenant SaaS check the additional conditions of the modified Apache 2.0 (15.8).

</details>


---

## 15.11 Summary

| Concept | Core takeaway |
|--------|---------|
| When to use Dify | Fixed-ish flows where you want to publish a WebApp/API fast with built-in models and knowledge bases; complex control flow and strong testing still favor code-first |
| App types | Workflow (single-turn tasks) and Chatflow (multi-turn conversations) are the main ones; plus Chatbot, Agent, Text Generator |
| Dify DSL | YAML describing app structure (nodes, prompts, variables), excluding logs and knowledge bases; since 1.18.0 exports are `.ifpkg` app packages |
| Self-hosting | ≥2 cores, 4 GiB RAM, Docker Compose ≥2.35.0; `cp .env.example .env`, `DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN`, `docker compose up -d` |
| Service API | App API Key + Bearer; `POST /workflows/run` with `inputs` / `response_mode` / `user`; Cloud base URL `https://api.dify.ai/v1` |
| Streaming parsing | First frame is `ping`; only handle `data: ` lines; Workflow output is `workflow_finished.data.outputs`; in-stream errors keep HTTP 200 |
| 1.21 interfaces | Dify MCP Server (disabled by default; enabling generates a URL), External Agents (A2A, opt-in), agent sessions and tool-call caps |
| License | Modified Apache 2.0: written authorization needed for multi-tenant operation; do not alter frontend logo/copyright; otherwise Apache 2.0 |

One-sentence summary:

> **A low-code platform is not a toy "for people who cannot code"; it packages model access, knowledge bases, orchestration, publishing, and logs into one product. Know its boundaries and its license to use it well when it fits.**

---

## What to Learn Next

- Go back to [Chapter 9, MCP](../09-mcp/README.en-US.md): publishing a Dify app as an MCP server is the same "plug-and-play tools" idea
- Go back to [Chapter 12, A2A](../12-multi-agent-a2a/README.en-US.md): Dify 1.21's external agents are A2A in practice
- Go back to [Chapter 14, LangGraph](../14-langgraph/README.en-US.md): how code-first handles complex state, loops, and human interrupts in more detail
- Re-read [Chapter 13, Evaluation and Observability](../13-agent-evals/README.en-US.md): after wiring Dify traces into OpenTelemetry, evaluate with the same methods
- Next chapter: [Chapter 16, RAG Knowledge-Base Agents](../16-rag-agent/README.en-US.md) — chunking, BM25 retrieval, citation auditing, and layered evaluation

---

> Previous chapter: [Chapter 14: LangGraph in Practice](../14-langgraph/README.en-US.md)
>
> Back to: [Project home](../../README.en-US.md)
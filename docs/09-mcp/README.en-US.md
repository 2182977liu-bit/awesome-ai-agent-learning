# Chapter 9: MCP — Plug-and-Play Tools

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **📌 Source statement for this chapter (translation + integration)**
> This chapter is not a word-for-word translation: the English primary sources below were **reorganized and rewritten in Chinese**, with the authors' own explanations, analogies, and pitfall records added.
> Protocol facts, version numbers, and field names follow the official specification; the teaching structure, code comments, and exercises are original.
>
> | Source | Used for | License |
> |------|------|------|
> | [MCP official blog: The 2026-07-28 Specification](https://blog.modelcontextprotocol.io/posts/2026-07-28/) | Stateless core, MRTR, header routing, caching, auth, Tasks, deprecation policy | Official announcement |
> | [MCP specification repository](https://github.com/modelcontextprotocol/modelcontextprotocol) | Protocol versions and method names | See the repository |
> | [MCP Python SDK README](https://github.com/modelcontextprotocol/python-sdk) | How to write `MCPServer` / `Client` code | MIT |
> | [Announcement of MCP joining the Agentic AI Foundation](https://blog.modelcontextprotocol.io/) | Governance | Official announcement |
>
> Full sources and a description of the changes are in [SOURCES.md](../../SOURCES.en-US.md) at the repository root.

> [简体中文](README.md) | **English** (this page)

---

## 9.1 Why Chapter 6 Is Not Enough

In Chapter 6 we hand-wrote a tool system: define JSON Schema, write the execution functions, maintain a `tool name → function` mapping. It works, but you should have felt three pain points:

1. **Tools are not reusable**. The search tool you wrote for project A has to be pasted again — and the Schema rewritten — for project B.
2. **Tools are tied to the Agent**. Only your own Agent can call your tools. Want someone else to use them? Send them the whole Python file.
3. **Every external system needs another round of glue code**. One round for GitHub, one for the database, one more for an internal API.

All three pain points have the same root: **there is no "tool interface standard"**.

Before USB, every vendor's mouse, keyboard, and printer had its own connector. Once USB defined a uniform physical interface and protocol, any device worked with any computer.

**MCP (Model Context Protocol) is the USB of the Agent world.**

It was proposed by Anthropic in November 2024 and donated in December 2025 to the newly formed **Agentic AI Foundation (AAIF)** under the Linux Foundation, so it is no longer any single company's private protocol. ([source](https://blog.modelcontextprotocol.io/))

By 2026 MCP is the de facto standard: the official Tier 1 SDKs see nearly 500 million downloads a month, and the TypeScript and Python SDKs have each passed one billion cumulative downloads. ([source](https://blog.modelcontextprotocol.io/posts/2026-07-28/))

---

## 9.2 The Three Roles in MCP

Let's build the mental model first. There are three roles in MCP — don't mix them up:

![The three MCP roles](../assets/fig-14-mcp-roles.png)

<details>
<summary>Original ASCII diagram</summary>

```text
┌─────────────────────────────────────────────┐
│  Host                                        │
│  The AI app you use: Claude Desktop / an IDE │
│  / the Agent program you wrote yourself      │
│                                              │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│   │ Client A │  │ Client B │  │ Client C │  │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  │
└────────┼─────────────┼─────────────┼────────┘
         │             │             │
      MCP protocol  MCP protocol  MCP protocol
         │             │             │
    ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
    │ Server  │   │ Server  │   │ Server  │
    │ file    │   │ data-   │   │ GitHub  │
    │ system  │   │ base    │   │         │
    └─────────┘   └─────────┘   └─────────┘
```

</details>

| Role | What it is | Who writes it |
|------|--------|--------|
| **Host** | The user-facing AI application; it calls the LLM and manages context | The application developer |
| **Client** | A connector inside the Host; one Client per Server | Provided by the SDK, you don't write it |
| **Server** | A process that exposes capabilities, e.g. "I can query a database" | **This is what you write in this chapter** |

One Host can connect to several Servers at once, each connection maintained by a separate Client.

### A Server Can Expose Three Things

| Type | Meaning | Analogy | Who decides to use it |
|------|------|------|-------------|
| **Tools** | Executable operations, with side effects | A POST endpoint | **The model** decides to call |
| **Resources** | Readable data, read-only | A GET endpoint | **The application / user** decides to load |
| **Prompts** | Predefined prompt templates | Slash commands | **The user** triggers them |

**The most common beginner confusion is Tools vs Resources.** Remember one sentence:

> A Tool changes the world; a Resource only describes it.

"Execute a SQL statement" is a Tool; "read the table schema" is a Resource.

---

## 9.3 Hands-On: an MCP Server in 15 Lines

### Environment Setup

The MCP Python SDK requires **Python 3.11+**. ([source](https://github.com/modelcontextprotocol/python-sdk))

```bash
# Check the version; upgrade first if it is below 3.11
python --version

# Install the SDK ([cli] also installs the mcp command-line tool, very handy for debugging)
pip install "mcp[cli]"
```

### Complete Code

```python
# server.py — your first MCP Server
from mcp.server import MCPServer

# Create a Server instance; "Demo" is its name, shown in the client
mcp = MCPServer("Demo")


# @mcp.tool() registers this function as a "tool"
# Note: you do not write JSON Schema by hand!
# The type annotations a: int, b: int are the Schema; the docstring is the tool description
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers. Use it when exact arithmetic is needed; do not let the model do mental math."""
    return a + b


# @mcp.resource() registers a "resource"; {name} in the URI is a template parameter
@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """Generate a greeting for a given name."""
    return f"Hello, {name}!"
```

Compare with Chapter 6 and see **what you no longer write**:

| Hand-written in Chapter 6 | With MCP |
|----------------|--------|
| A long `{"type": "function", "function": {...}}` JSON Schema | Not needed; generated from type annotations |
| A `tools_map = {"add": add}` mapping | Not needed; the decorator registers it |
| Argument validation code | Not needed; the SDK validates from the annotations |
| Parsing `tool_calls`, building `role: "tool"` messages | Not needed; handled by the protocol layer |

**That is the value of a standard: the repetitive glue code is absorbed into the protocol and the SDK.**

### Running and Debugging

```bash
# Open it with the official Inspector: visually pick tools, fill in arguments, and see results in the browser
mcp dev server.py
```

Fill `a=1, b=2` for `add` in the Inspector and you will see `3` returned.

---

## 9.4 Hands-On: Writing a Client to Connect

The Server is ready — how does the Agent use it? Two steps.

### Step 1: Run the Server as an HTTP Service

```bash
mcp run server.py --transport streamable-http
# listens on http://localhost:8000/mcp by default
```

### Step 2: Call It with a Client

```python
# client.py — call a remote tool with the MCP client
import asyncio

from mcp import Client


async def main() -> None:
    # Passing a URL means Streamable HTTP (the transport used in production)
    # async with handles establishing and releasing the connection for you
    async with Client("http://localhost:8000/mcp") as client:
        # call_tool(tool name, argument dict)
        result = await client.call_tool("add", {"a": 1, "b": 2})
        print(result.structured_content)  # {'result': 3}


asyncio.run(main())
```

Expected output:

```
{'result': 3}
```

### Wiring It Back into the Chapter 4 ReAct Agent

There is only one bridging sentence: **convert the MCP Server's tool list into the Function Calling format the LLM understands.**

```python
# bridge.py — MCP tools → OpenAI Function Calling format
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
        # 1) Fetch the tool list from the MCP Server
        mcp_tools = await mcp_client.list_tools()

        # 2) Translate it into the format the LLM understands (the only glue code)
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

        # 3) The familiar ReAct loop, exactly as in Chapter 4
        for _ in range(10):
            resp = llm.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=llm_tools,
            )
            msg = resp.choices[0].message
            messages.append(msg)

            if not msg.tool_calls:
                return msg.content  # no tool call = we have the final answer

            for call in msg.tool_calls:
                # 4) The only difference: execution is forwarded to the MCP Server
                #    instead of looking up a local mapping table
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

        return "Reached the maximum number of rounds without a conclusion"


print(asyncio.run(run("What is 1234 plus 5678?")))
```

**If you understand this code, you understand how every Agent framework integrates MCP** — they all do this, just with nicer packaging.

---

## 9.5 The 2026-07-28 Specification: MCP Became Stateless

This is the most important section of the chapter, and one you will never find in older tutorials.

**The `2026-07-28` version, released on July 28, 2026, is the biggest revision of MCP since its birth.** The core change in one sentence:

> MCP went from a "bidirectional stateful protocol" to a "request/response stateless protocol". ([source](https://blog.modelcontextprotocol.io/posts/2026-07-28/))

### Why the Change?

In the old version (`2025-11-25`), the client first had to do an `initialize` handshake to get an `Mcp-Session-Id` and send it with every later request. That is fine on a single machine, but painful in production:

![MCP stateless: old vs new](../assets/fig-15-mcp-stateless.png)

<details>
<summary>Original ASCII diagram</summary>

```text
[Old architecture]                    [New architecture]

  Client                               Client
    │                                    │
    ▼                                    ▼
  Load balancer (sticky sessions)     Load balancer (plain round-robin)
    │                                    │
    └──► Server instance 1               ├──► Server instance 1
                                         ├──► Server instance 2
         ▲                               └──► Server instance 3
         │
    Shared session store                (no shared store needed)
```

</details>

Sticky sessions plus a shared session store is the classic "works but hard to operate". Once it is stateless, an MCP Server is just an ordinary HTTP service that you can scale up and down freely.

### What Exactly Changed

| Change | Explanation |
|------|------|
| **No more handshake or session** | `initialize` / `initialized` and the `Mcp-Session-Id` header are retired. Every request carries the protocol version, client identity, and capabilities in `_meta` |
| **Optional discovery call** | You can call `server/discover` to learn the server's capabilities up front, but it is **not required** |
| **Header routing** | The method name and tool name go into the `Mcp-Method` and `Mcp-Name` HTTP headers, so gateways can route, rate-limit, and authenticate without parsing JSON |
| **Cacheable lists** | Responses such as `tools/list` carry `ttlMs` and `cacheScope`, so clients can cache the tool catalog and keep upstream prompt caches stable |
| **MRTR multi-round trips** | When the server needs something from the user mid-call (confirmation, missing arguments), it now returns `resultType: "input_required"` and the client retries the original call with `inputResponses`. No more long-lived bidirectional streams |
| **Stricter auth** | The RFC 9207 `iss` parameter must be validated; DCR (dynamic client registration) is formally deprecated in favor of CIMD (client metadata documents) |
| **Tasks become an extension** | Long-running tasks move out of the core into the `io.modelcontextprotocol/tasks` extension, polled with `tasks/get` |
| **Formal deprecation policy** | At least a 12-month transition period. Roots, Sampling, Logging, and the old HTTP+SSE transport are marked deprecated but keep working for a year |

A spec-compliant request looks like this (note the two new headers and `_meta`):

```http
POST /mcp HTTP/1.1
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: search

{"jsonrpc":"2.0","id":1,"method":"tools/call",
 "params":{"name":"search","arguments":{"q":"otters"},
 "_meta":{"io.modelcontextprotocol/clientInfo":{"name":"my-app","version":"1.0"}}}}
```

### Stateless ≠ Your Application Cannot Have State

This is the most misunderstood point. The official advice is practical:

> If your Server needs to keep state across calls, **have the tool explicitly return a handle, and have the model pass it back as an argument.**

Why is that better? Because **the model can see the handle** and chain it across several tools by itself; a session hidden in the transport layer is invisible to the model, which cannot reason about it when something goes wrong.

```python
# Recommended: make state explicit
@mcp.tool()
def open_dataset(path: str) -> str:
    """Open a dataset and return a dataset_id; pass it to later queries."""
    dataset_id = str(uuid.uuid4())
    _STORE[dataset_id] = load(path)   # the state lives in your own store
    return dataset_id


@mcp.tool()
def query_dataset(dataset_id: str, sql: str) -> list:
    """Run a query on a given dataset. dataset_id comes from open_dataset."""
    return _STORE[dataset_id].query(sql)
```

### What It Means for You

- **New projects**: use `2026-07-28` directly. As of 2026-12-17 the official Tier 1 list is seven SDKs — TypeScript / Python / C# / Go / Rust / Ruby / Swift (Swift 1.0.0 promoted that day) — all committed to supporting each new spec on release day; the older "Rust is in beta" wording is outdated.
- **Existing projects**: if you depend on `Mcp-Session-Id`, this is a **breaking change** and you need to migrate. The official SDKs ship migration guides.
- **Do not start new work** on Roots / Sampling / Logging or the HTTP+SSE transport — they are on the deprecation clock.

### Official SDK Follow-up: Swift SDK 1.0 Reaches Tier 1 (2026-12-17)

The MCP official blog announced on 2026-12-17 that Swift SDK 1.0.0 is now Tier 1, alongside TypeScript / Python / C# / Go / Rust / Ruby, with a 100% conformance pass rate on both scored spec versions (2025-11-25 and 2026-07-28). Tier 1 commitments: support each new spec on its release day, triage issues within two business days, and fix critical bugs within a week.

What 1.0.0 covers for 2026-07-28 (checked against the primary announcement):

- **Stateless lifecycle (SEP-2575)**: `server/discover`, per-request `_meta`, `subscriptions/listen`, and `StatelessHTTPServerTransport`.
- **Multi round-trip requests (SEP-2322)**: the server returns `input_required` and the client answers via its sampling / elicitation / roots handlers; for older-spec clients the server sends traditional requests instead, so one handler serves both.
- **Cache hints (SEP-2549) and standard request headers (SEP-2243)**: `Mcp-Method` / `Mcp-Name` / `Mcp-Param-*`, letting a gateway route without parsing JSON.
- **Extensions**: Tasks (SEP-2663), Skills (SEP-2640), Server Cards (SEP-2127), MCP Apps (SEP-1865, minus the View-Host bridge); Tasks / Skills / Server Cards remain Beta and their wire format may change in a minor release.
- **Deprecations (SEP-2577)**: Roots / Sampling / Logging are marked deprecated but keep working on every spec version that has them.

Practical notes: the SDK does **not** validate tool arguments against your inputSchema — check them in your handlers; clients on 2024-11-05 through 2025-11-25 still work over stdio / Streamable HTTP, while HTTP+SSE is no longer offered (replaced by Streamable HTTP in 2025-03); it requires Swift 6.2.3+ (Xcode 26.2), minimum macOS 15 / iOS 18 on Apple platforms, and no Windows support yet. The next MCP spec is planned for **2027-03-30**.

Sources: [MCP official blog: Swift SDK reaches Tier 1](https://blog.modelcontextprotocol.io/posts/swift-sdk-tier-1/) (2026-12-17, primary); cross-checked with the [same-day Swift.org post](https://www.swift.org/blog/swift-sdk-for-mcp-reaches-1.0/).

### Client Adoption Example: Claude Code Subscribes to MCP Events (vendor news, beta)

The `subscriptions/listen` in 9.5 is not just spec text: Anthropic's official changelog (2026-12-15) announced that Claude Code can now subscribe, as an **opt-in beta**, to events pushed by MCP servers (for example a build finishing) and act on them. Core requirements: Claude Code **v2.1.345+**, the environment variable `CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1` set in a local terminal, and a Pro / Max / Ultra plan; the official docs additionally require Code Mode off, no LLM gateway, a model that supports auto mode, and a server on the 2026-07-28 revision (full list in the companion docs; only core items listed here).

> **Vendor-news label**: this is an Anthropic product beta that the vendor explicitly says "may change as we learn"; it is **not part of the protocol standard**. It is cited only as an example of a major client starting to implement the 2026-07-28 subscription capability. Protocol fields and semantics remain governed by 9.5 and the official spec.
>
> **Security caution (required by the official docs)**: subscribe only to events from servers you **trust** — event text can contain prompt-injection content written by others to steer Claude, and Claude can act on an event with your current permissions while you are away.

Sources: [Claude official changelog: MCP events beta in Claude Code](https://claude.com/changelog/mcp-event-subscriptions-in-claude-code) (2026-12-15, primary vendor announcement); companion docs [code.claude.com/docs/en/mcp](https://code.claude.com/docs/en/mcp).

### Server Adoption Example: TypeScript SDK v2.6.0 Events / Tasks / Skills (experimental)

The official TypeScript SDK shipped v2.6.0 and the legacy maintenance line 1.32.3 on the same day, 2026-12-17. v2.6.0 implements three extensions as SDK-level **experimental** APIs (the release body heading is literally "New (experimental)", and the changelog says they "may change in a minor release"):

- **Events (SEP-3415)**: the server mounts `EventsExtension` through the `extensions` option and serves `events/list`, `events/poll`, `events/stream`, `events/subscribe`, `events/unsubscribe` via the `ext/events` subpaths; the client's `EventsClientExtension.subscribe()` prefers webhook (when configured), then push, then poll. Served on protocol 2026-07-28 only. Do not confuse this with `subscriptions/listen` from the stateless lifecycle in 9.5 (SEP-2575): different SEPs and method names, so do not mix their wire fields.
- **Tasks (`io.modelcontextprotocol/tasks`)**: landed as a server / client extension pair; a tool handler answers with a task handle via `tasks.create(ctx)`, and the client's `waitFor` polls at the server's suggested interval until a terminal snapshot; the server serves `tasks/get` / `tasks/update` / `tasks/cancel`, on 2026-07-28 only (`-32601` on 2025-11-25).
- **Skills**: now wired as a server extension, `new McpServer(info, { extensions: [skills] })`; `SkillsExtension.attach(server)` is deprecated and will be removed in a later minor release.

Upgrade notes (behavior changes shared by v2.6.0 / 1.32.3, excerpted from the official upgrade notes): compressed request bodies get `415` on `createMcpExpressApp`'s JSON routes and in the OAuth handlers; an `EventStore`'s per-session GET stream ID is now a UUID (no longer `_GET_stream`), and a store copied from the old example can repeat messages on resume; if sessions and stored events survive deploys, clients should start a new session after upgrading or rolling back.

> **Boundary label**: everything above is experimental SDK-layer API, not a stability commitment of the 2026-07-28 spec core; this section only cross-checks the official release and changelog text and was **not actually run**. Relative to the Claude product beta in the previous section: one is a client product implementation, the other a server-side SDK reference implementation; neither equals the protocol standard itself.

Sources: [official release v2.6.0](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/v2.6.0), [1.32.3](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/1.32.3) (2026-12-17, primary); API details cross-checked against the [server CHANGELOG v2.6.0](https://github.com/modelcontextprotocol/typescript-sdk/blob/v2.6.0/packages/server/CHANGELOG.md).

### Python SDK Parity: v2.4.0 / v2.4.1 OAuth Client, Skills, and Extension Points (provisional)

The Python SDK shipped v2.4.0 on 2026-12-18 and v2.4.1 on 2026-12-21 (the 1.x maintenance line shipped 1.30.1 the same day; the official release states 2.x is the current stable line). Mirroring the TypeScript SDK section above, the Python side now ships Skills and extension machinery inside the SDK, labeled **provisional** in the official release:

- **Batteries-included OAuth client (`mcp.client.oauth`)**: pass `auth=` to `Client` with `BrowserAuth` (CLI/desktop), `OAuthApp` (multi-user web), `ClientCredentialsAuth` (services), or `BearerAuth` (existing tokens); built-in token storage (`FileOAuthStore` or a custom `OAuthStore`), browser login, refresh, and scope step-up; `OAuthClientProvider` in `mcp.client.auth` is deprecated.
- **Agent Skills extension (SEP-2640, provisional)**: install `mcp[skills]`, serve skills from disk or `SkillDefinition` via `Skills`, and consume them with `SkillsClientExtension`, which verifies downloaded file sizes and SHA-256 digests; the same SEP-2640 as the TS SDK Skills extension above. **Note the distinction**: per the official SDK docs, SEP-2640 defines the convention for serving Agent Skills over MCP; the Agent Skills format specification covered in Chapter 19 (agentskills.io) is what it serves, not SEP-2640 itself.
- **Public extension points (SEP-3371, provisional) and middleware**: define custom JSON-RPC methods once with `Method` for both client and server, attach middleware and lifespan hooks via `Extension`, and mount on the low-level `Server` with `apply_extensions()`; `Client(middleware=[...])` can inspect, modify, or reject outbound calls.
- **v2.4.1 parsing and logging bounds**: 2026-07-28 Streamable HTTP bodies decode with `pydantic_core.from_json()` (over-nested JSON is rejected before Pydantic validation); elicitation multi-select lists are capped at 1,000 items at the wire layer; log messages are truncated to 4,096 characters. 1.30.1 backports the 1,000-item cap to 1.x, returns a generic `-32603` "Internal server error" for unhandled server exceptions (no `str(err)` on the wire), and binds stored OAuth tokens to their issuing server.

> **Boundary label**: "provisional" is the official release wording, not a stability commitment; this section only cross-checks the release bodies and was **not actually run**. The release says v2.4.0 adds Python 3.15 support and drops 3.10; check your interpreter before upgrading.

Sources: [official release v2.4.0](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.0), [v2.4.1](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.1), [1.30.1](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v1.30.1) (2026-12-18 / 2026-12-21, primary); the SEP-2640 vs format-spec distinction is cross-checked against the [official SDK Skills docs](https://py.sdk.modelcontextprotocol.io/advanced/skills/).

---

## 9.6 MCP vs A2A: Don't Mix Them Up

In 2026 you will hear about both MCP and A2A. They are **not competitors**:

| | MCP | A2A |
|---|-----|-----|
| Connects | Agent ↔ **tools/data** | Agent ↔ **Agents** |
| Direction | Vertical integration | Horizontal collaboration |
| What is on the other side | A clearly defined capability | An opaque autonomous system |
| Typical use | Query a database, read a file, call an API | Delegate a subtask to another company's Agent |

Both live under the Linux Foundation / AAIF. A2A is covered in [Chapter 12](../12-multi-agent-a2a/README.en-US.md). ([source](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year))

To remember it in one line: **MCP gives an Agent hands; A2A teaches it to phone a colleague.**

---

## 9.7 Pitfall Records

**Pitfall 1: after `pip install mcp`, `from mcp.server.fastmcp import FastMCP` raises an error**

SDK v2 split the client and server, so the import paths changed. Follow the official README: server side `from mcp.server import MCPServer`, client side `from mcp import Client`. Most 2025 tutorials online still use the old style — don't copy them blindly. ([source](https://github.com/modelcontextprotocol/python-sdk))

**Pitfall 2: Python 3.10 fails to install or run**

The SDK requires 3.11+. Confirm with `python --version`, and don't rely on the old system Python.

**Pitfall 3: the tool description is sloppy, so the model never calls it**

MCP saves you the Schema, but **it does not save you the description**. Section 6.5's "art of tool descriptions" applies here word for word. The docstring must say clearly: what it does, when to use it, and the argument format.

**Pitfall 4: turning everything into a Tool**

Make read-only data a Resource, not a Tool. The more Tools there are, the more likely the model picks the wrong one — and every `tools/list` stuffs the descriptions into the context, burning tokens for nothing.

**Pitfall 5: installing third-party MCP Servers from unknown sources**

An MCP Server is **a process that can execute code on your machine**. Installing a strange Server is letting a stranger run programs on your computer. Use only trusted sources, and require human confirmation for sensitive operations (exactly the MRTR elicitation scenario).

---

## 9.8 Hands-On Exercises

### Exercise 1: Move the Chapter 6 Tools into MCP (Difficulty: Easy)

Turn `tool_file_operations.py` from Chapter 6 into an MCP Server:
- Reading files and listing directories become **Resources**
- Writing and deleting files become **Tools**
- Verify with `mcp dev` in the Inspector

Think about it: why split them this way?

### Exercise 2: Add Explicit State Handles to Tools (Difficulty: Medium)

Implement a "session-style database" Server:
- `connect(db_path) -> connection_id`
- `query(connection_id, sql) -> rows`
- `close(connection_id) -> bool`

Requirement: rely on protocol-level sessions not at all; after a Server restart, old handles must produce a clear error message.

### Exercise 3: One Host, Two Servers (Difficulty: Medium)

Connect both the file Server from Exercise 1 and a calculator Server, and merge the tools from both into a single `llm_tools` list for the model.

Think about it: what if both Servers have a tool named `search`? (Hint: namespace prefixes)

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Read-only operations become Resources (addressable, cacheable); side-effecting writes become Tools — a semantic distinction in the spec, not a performance one.
- **Ex2**: Keep connection_id → connection in a server-side dict; raise ToolError with a clear message for stale handles; the 2026-07-28 spec is stateless, so do not rely on protocol-level sessions.
- **Ex3**: Prefix tool names with the server name (e.g. files__search) and map back to the real tool name at dispatch time.

</details>


---

## 9.9 Summary

| Topic | Core content |
|--------|---------|
| **What MCP is** | The standard interface between Agents and tools — "the USB of the Agent world" |
| **Three roles** | Host (application) / Client (connector) / Server (capability provider) |
| **Three capabilities** | Tools (called by the model, with side effects), Resources (read-only), Prompts (user-triggered) |
| **What it saves you** | JSON Schema, mapping tables, argument validation, protocol parsing |
| **2026-07-28** | Stateless core, MRTR, header routing, cacheable lists, stricter auth, Tasks extension |
| **What about state** | Hand explicit handles to the model; do not hide state in the transport layer |
| **MCP vs A2A** | Vertical tool integration vs horizontal Agent collaboration — complementary, not competing |

Key points:

1. **Write it by hand first, then add the standard** — the pain you felt in Chapter 6 is exactly why MCP exists
2. **Tool descriptions are still your responsibility** — the protocol does not write `description` for you
3. **Statelessness is an operations win, not a capability loss** — making state explicit actually makes the model more controllable
4. **A third-party Server is third-party code** — keep your security awareness

---

## Next Chapter Preview

The tools are connected and the Agent can do more and more — but you will notice a new problem: **the longer it runs, the more confused it gets.**

The context window fills up with tens of thousands of tokens of tool results, the model starts forgetting your original request, and it may even call the same tool repeatedly.

In **Chapter 10: Context Engineering**, we will learn:
- Why "a bigger context window" does not solve the problem
- The three big tools: compaction, structured notes, subagent isolation
- How to keep an Agent on track for hours of continuous work

---

> Previous: [Chapter 8: Agent Behavior Engineering](../08-agent-behavior-engineering/README.en-US.md)
>
> Next: [Chapter 10: Context Engineering](../10-context-engineering/README.en-US.md)

# Chapter 12: Multi-Agent Collaboration and the A2A Protocol

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **📌 Source statement for this chapter (integration + translation)**
> Protocol details follow the **official A2A specification** (the authors checked every field name and enum value), ecosystem data comes from the official Linux Foundation press release, and the summary of collaboration patterns is the authors' own.
>
> | Source | Used for |
> |------|------|
> | [A2A Protocol Specification (official)](https://a2a-protocol.org/latest/specification/) | Data model, TaskState enum, Agent Card, protocol bindings, discovery |
| [A2A GitHub Releases (official release record)](https://github.com/a2aproject/A2A/releases) | Release dates of v1.0.0 (2026-03-12) and v1.0.1 (2026-05-28), measured through the GitHub API on 2026-12-15 |
> | [Linux Foundation: A2A first-anniversary press release (2026-04-09)](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year) | 150+ organizations, SDK languages, division of labor with MCP |
> | [Announcement of A2A joining AAIF (2026-08-27)](https://agent2agent.info/blog/a2a-joins-aaif/) | Governance and framework support |
> | [Google Open Source Blog: Meet the A2Family](https://opensource.googleblog.com/2026/04/meet-the-a2family.html) | The relationship among A2A / A2UI / AG-UI |
>
> ⚠️ **One verification result worth stating (re-checked 2026-12-15)**: the official specification page still marks the **Latest Released Version as `1.0.0`**, while the official GitHub Releases also contain a **maintenance release `v1.0.1` published on 2026-05-28** (its official release notes list only Bug Fixes). The two are not in conflict: specification §3.6 says the protocol version uses only `Major.Minor` (that is, `1.0`), and **patch numbers do not affect compatibility and should not appear in requests, responses, or Agent Cards**. So what an implementation sends is `A2A-Version: 1.0`, not `1.0.1`. See "Version negotiation" in 12.7.
>
> Full sources and a description of the changes are in [SOURCES.md](../../SOURCES.en-US.md).

> [简体中文](README.md) | **English** (this page)

---

## 12.1 When You Actually Need Multiple Agents

A cold shower first: **most requirements that call themselves "multi-agent" really just need one Agent plus a few tools.**

There is only one criterion:

> **Does this work need different contexts, different permissions, or different trust boundaries?**

| Situation | What to use |
|------|---------|
| Check weather + set a reminder + do arithmetic | One Agent, three tools (Chapter 6) |
| Retrieve material first, then write a report | One Agent, two stages (Chapter 7) |
| Retrieval burns 40k tokens, and you don't want the main Agent to see the process | Main Agent + subagent (Chapter 10) |
| **The finance Agent must not see HR data, yet the two must collaborate** | **Multi-Agent + A2A** |
| **You need to call an Agent provided by another company without sharing internal implementation** | **Multi-Agent + A2A** |

Only the last two rows justify A2A. The keyword is **opaque**.

---

## 12.2 Four Collaboration Patterns and Their Failure Modes

| Pattern | Structure | Suitable for | Typical failure |
|------|------|------|---------|
| **Supervisor–worker** | One main Agent dispatches; several workers execute | Splittable tasks needing aggregation | The supervisor becomes the bottleneck; unclear dispatch descriptions make workers do the wrong thing |
| **Pipeline** | A → B → C passed in order | Clear stages where upstream output is downstream input | Errors amplify stage by stage; nobody validates in the middle |
| **Debate / review** | Several Agents challenge each other | Need multiple perspectives, reduce single-point hallucination | Endless arguing loops; doubled cost with unclear benefit |
| **Peer delegation** | Anyone can call anyone, discovered by capability | Cross-organization, cross-trust-boundary | Circular delegation; permission overreach; no accountability trail |

**This tutorial's advice**: start with "supervisor–worker". It is the easiest to debug because the chain of responsibility is one-directional.

### A Repeatedly Verified Lesson

Chapter 10 said it: **the value of subagents is context isolation, not "more hands make light work".** If the two Agents you split out need to share the full conversation state frequently, you have just cut one Agent in half and paid extra communication cost on top.

---

## 12.3 What A2A Is

**A2A (Agent2Agent Protocol)** is an open standard that lets **independent, possibly mutually opaque** Agent systems communicate and interoperate. ([source](https://a2a-protocol.org/latest/specification/))

It was originally developed by Google and later donated to the Linux Foundation. By its first anniversary in April 2026, supporting organizations had grown from 50-odd to **more than 150**, including AWS, Cisco, Google, IBM, Microsoft, Salesforce, SAP, and ServiceNow; SDKs expanded from Python alone to five languages: JavaScript, Java, Go, and .NET in addition to Python. ([source](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year))

On August 27, 2026, A2A was accepted as a **Growth Stage project of the Agentic AI Foundation (AAIF)**, becoming a sibling of MCP under the same foundation. ([source](https://agent2agent.info/blog/a2a-joins-aaif/))

### Its Four Design Principles (Straight from the Specification)

1. **Simple** — reuse existing standards: HTTP, JSON-RPC 2.0, Server-Sent Events
2. **Enterprise Ready** — authentication, authorization, privacy, tracing, and monitoring aligned with existing enterprise practice
3. **Async First** — designed for potentially very long tasks and human involvement
4. **Opaque Execution** — **Agents collaborate on the basis of "declared capabilities" and "exchanged information", without sharing internal thoughts, plans, or tool implementations**

The fourth is the soul. Understand it and you understand the fundamental difference between A2A and MCP.

---

## 12.4 MCP vs A2A: One Table to Settle It

| | MCP (Chapter 9) | A2A (this chapter) |
|---|-------------|------------|
| Connects | Agent ↔ tools / data | Agent ↔ Agent |
| Layer | Vertical integration | Horizontal orchestration |
| The other side | A function with clear capability and transparent structure | An autonomous system whose internals are invisible |
| Unit of interaction | One tool call | One **Task** with a lifecycle |
| Duration | Usually seconds | Possibly hours or days, with human involvement |
| State | Stateless at the protocol layer since 2026-07-28 | The Task itself is stateful |
| Governance | AAIF / Linux Foundation | AAIF / Linux Foundation |

The official framing of the relationship is **complementary**: A2A defines how Agents communicate and coordinate across organizational boundaries; MCP defines how an Agent connects to its internal tools and data sources. ([source](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year))

**In one sentence**: you can wrap an Agent as an MCP tool and it will run, but you lose the task lifecycle, async notifications, and multi-turn follow-up questions — and that is exactly the difference between a "colleague" and a "wrench".

---

## 12.5 The Core Objects of A2A

The specification has three layers: **data model → abstract operations → protocol bindings**. The authoritative definition of the data model is `spec/a2a.proto` (Protocol Buffers); the JSON Schema and the SDKs are generated from it rather than written by hand. ([source](https://a2a-protocol.org/latest/specification/))

### Five Objects You Must Remember

| Object | What it is | Key fields |
|------|--------|---------|
| **Agent Card** | The Agent's self-introduction (a JSON manifest) | `name`, `description`, `version`, `supportedInterfaces`, `capabilities`, `skills`, `securitySchemes` |
| **Task** | The unit of work; stateful, with a lifecycle | `id`, `contextId`, `status`, `artifacts`, `history` |
| **Message** | One turn of conversation | `role` (`user` / `agent`) + several `Part`s |
| **Part** | The smallest unit of content | Text / file reference / structured data |
| **Artifact** | A task output | `artifactId`, `name`, `parts` |

Two more concepts:

- **Context**: an optional identifier that logically groups several related Tasks and Messages.
- **Extension**: a mechanism for providing extra capabilities outside the core specification.

### The Nine Task States (Enum Values Verbatim from the Specification)

![A2A Task state machine](../assets/fig-17-a2a-states.png)

<details>
<summary>Original ASCII diagram</summary>

```text
                    ┌──────────────────────┐
                    │ TASK_STATE_SUBMITTED │  submitted and acknowledged
                    └──────────┬───────────┘
                               ▼
                    ┌──────────────────────┐
        ┌──────────►│  TASK_STATE_WORKING  │  being processed
        │           └──────────┬───────────┘
        │                      │
        │      ┌───────────────┼───────────────┐
        │      ▼               ▼               ▼
┌───────┴────────────┐ ┌───────────────┐ ┌─────────────────────┐
│ INPUT_REQUIRED     │ │ AUTH_REQUIRED │ │ terminal (four)     │
│ needs more input   │ │ needs auth    │ │ COMPLETED / FAILED  │
│ (interrupted)      │ │ (interrupted) │ │ CANCELED / REJECTED │
└────────────────────┘ └───────────────┘ └─────────────────────┘
```

</details>

| Enum value | Meaning | Type |
|--------|------|------|
| `TASK_STATE_UNSPECIFIED` | Unknown / undetermined | — |
| `TASK_STATE_SUBMITTED` | Successfully submitted and acknowledged | Start |
| `TASK_STATE_WORKING` | Being processed | In progress |
| `TASK_STATE_INPUT_REQUIRED` | Needs more input from the user | **Interrupted** |
| `TASK_STATE_AUTH_REQUIRED` | Needs authorization to continue | **Interrupted** |
| `TASK_STATE_COMPLETED` | Completed successfully | **Terminal** |
| `TASK_STATE_FAILED` | Ended with an error | **Terminal** |
| `TASK_STATE_CANCELED` | Canceled before completion | **Terminal** |
| `TASK_STATE_REJECTED` | The Agent decided not to do this task | **Terminal** |

**Two hard rules** (explicitly required by the specification):

1. **A Task in a terminal state can no longer receive messages**; doing so returns `UnsupportedOperationError`.
2. After entering `INPUT_REQUIRED`, the client must send a new message with the **same `taskId` and `contextId`** to continue.

One security point is worth remembering on its own:

> An Agent **must not** treat the transition into `TASK_STATE_AUTH_REQUIRED` as authorization for any specific operation. The scope and verification of authorization must be defined by the implementation, the credential issuer, or an extension. ([source](https://a2a-protocol.org/latest/specification/))

In plain words: **"the user clicked agree" does not mean "the user may do anything".** You still have to check the permissions of this particular operation yourself.

---

## 12.6 Agent Discovery: the Agent Card

An A2A Server **must** provide an Agent Card. Clients have three discovery options: ([source](https://a2a-protocol.org/latest/specification/))

1. **Well-Known URI**: `https://{domain}/.well-known/agent-card.json`
2. **Registry / directory**: query a curated Agent directory
3. **Direct configuration**: pre-configure the Card's URL or content

> 📌 **A common mistake in old tutorials**: early versions used `agent.json`; it is now **`agent-card.json`**. A wrong path returns 404.

### A Minimal Agent Card Example

```json
{
  "name": "Expense Review Agent",
  "description": "Reviews expense reports against the company travel policy and returns a verdict with justification.",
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
      "name": "Travel expense review",
      "description": "Takes structured expense data and outputs approval or rejection, the reason, and the policy clause cited.",
      "tags": ["finance", "policy"]
    }
  ]
}
```

### Three Security Practices (Recommended by the Specification)

- An Agent Card **should not** contain sensitive credentials or internal implementation details
- It should support HTTPS to guarantee the Card's authenticity and integrity
- A Card **may** be signed with JWS (`AgentCardSignature`); clients **should** verify the signature when one is present

If the public Card declares `extendedAgentCard: true`, the client can, after obtaining credentials, fetch a more detailed version via `GET /extendedAgentCard` — sensitive capabilities live in the copy that is only visible after authentication.

### v1.0 Migration Notes

If you are following a 0.3-or-earlier tutorial, two things trip people up most often (specification Appendix A):

- **The extended Card field moved**: in 0.3 it was the top-level `supportsExtendedAgentCard: true`; since 1.0 it is `capabilities.extendedAgentCard`. The example above already uses the 1.0 form.
- **Polymorphic objects no longer use a `kind` discriminator**: 1.0 removed the `kind` field from `Part` and from streaming events; the type is now determined by the JSON members themselves.

---

## 12.7 Three Protocol Bindings

The same set of abstract operations can be mapped to three transports: ([source](https://a2a-protocol.org/latest/specification/))

| Binding | Suitable for | Characteristics |
|------|------|------|
| **JSON-RPC 2.0 over HTTP(S)** | The most universal; best for getting started | Method names such as `SendMessage`, `GetTask`; streaming via SSE |
| **gRPC** | High throughput, between internal services | Strongly typed, good performance |
| **HTTP+JSON / REST** | Want to debug directly with curl / a browser | URLs such as `/extendedAgentCard`; enums use string values |

The core operations are these (independent of the binding):

| Operation | Purpose |
|------|------|
| Send Message | Start an interaction; returns a Task or a Message directly |
| Send Streaming Message | Same, but pushes status and artifact updates in real time |
| Get Task | Poll the task's current state |
| List Tasks | List tasks filtered by context / state |
| Cancel Task | Cancel a task |
| Subscribe to Task | Subscribe to task updates |
| Create / Get / List / Delete Push Notification Config | Configure webhook async notifications |
| Get Extended Agent Card | Fetch the authenticated extended Card |

### Getting Results from a Long Task: Pick One of Three

| Approach | How | Suitable for |
|------|--------|------|
| **Polling** | Periodically `GetTask` | Simple; the client may disconnect |
| **Streaming (SSE)** | `SendStreamingMessage`, receiving `TaskStatusUpdateEvent` / `TaskArtifactUpdateEvent` | The client stays online and wants to see progress |
| **Push Notification** | Provide a webhook URL; the server posts proactively | Tasks of several hours; the client will disconnect |

**One easy-to-trip rule about streaming**: if the Agent returns a `Message` (not a Task), the stream **must contain exactly one Message and then close immediately**; if it returns a Task, the stream must start with the Task and close when it reaches a terminal state.

### Version Negotiation: Every Request Carries `A2A-Version`

What specification §3.2.6 (Service Parameters) and §3.6 (Versioning) require:

- Clients **must send** the `A2A-Version` service parameter with **every** request (an HTTP header for the HTTP bindings, metadata for gRPC). The only exception is 0.3 clients — an empty header means the server treats it as `0.3`.
- The value must be `Major.Minor` (such as `1.0` or `0.3`). **Patch numbers should not appear in requests, responses, or Agent Cards, and must not be considered when negotiating versions.**
- If the server does not support the version, it returns `VersionNotSupportedError`.
- The other standard service parameter is `A2A-Extensions` (a comma-separated list of extension URIs). The specification states that the service parameters it defines all use the `a2a-` prefix.

```http
POST /rpc HTTP/1.1
Host: agent.example.com
Content-Type: application/json
A2A-Version: 1.0
```

> 📌 The path `/rpc` is the form used in the specification's §9.2 example; the real endpoint URL comes from the Agent Card's `supportedInterfaces`. The `Content-Type` depends on the binding: the JSON-RPC binding requires `application/json` (§9.1), while the HTTP+JSON/REST binding SHOULD use `application/a2a+json` (§11.1).

> 📌 This also explains the "1.0.0 or 1.0.1" dispute at the top of the chapter: **it has no effect on implementations**. A patch number is only a revision number of the specification document; negotiation on the wire looks at `1.0` alone.

---

## 12.8 Hands-On: One A2A Interaction with curl

No SDK needed — understand the protocol with curl first. Assume the other Agent is at `https://agent.example.com`.

### Step 1: Discover Capabilities

```bash
curl -s https://agent.example.com/.well-known/agent-card.json | python3 -m json.tool
```

Look at three things: the URL and binding in `supportedInterfaces`, whether `capabilities` supports streaming, and whether `skills` contains what you need.

> 📌 The path `/a2a` in the examples below is illustrative; the real endpoint URL comes from `supportedInterfaces`. These are JSON-RPC requests, so `Content-Type` is `application/json` (specification §9.1), and `A2A-Version: 1.0` is sent per §3.6.1.

### Step 2: Send a Task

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
        "parts": [{"text": "Review this expense report: a 3-day trip, hotel 600 per night, in a tier-1 city."}]
      }
    }
  }' | python3 -m json.tool
```

### Step 3: Read the Response

A successfully completed response looks like this (structure from the specification's examples):

```json
{
  "task": {
    "id": "task-uuid",
    "contextId": "context-uuid",
    "status": {"state": "TASK_STATE_COMPLETED"},
    "artifacts": [
      {
        "artifactId": "artifact-uuid",
        "name": "Review verdict",
        "parts": [{"text": "Approved. The tier-1 city hotel limit is 800 per night; 600 is within the cap."}]
      }
    ]
  }
}
```

If it returns `TASK_STATE_WORKING`, it is an async task: note the `id` and poll:

```bash
curl -s -X POST https://agent.example.com/a2a \
  -H "Content-Type: application/json" \
  -H "A2A-Version: 1.0" \
  -H "Authorization: Bearer $A2A_TOKEN" \
  -d '{"jsonrpc":"2.0","id":"req-2","method":"GetTask","params":{"id":"task-uuid"}}'
```

---

## 12.9 Hands-On: Writing a Minimal A2A Client

```python
# a2a_client.py — a minimal A2A client (standard library + requests only)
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
        # The JSON-RPC binding requires application/json (spec §9.1); §3.6.1 requires the protocol version on every request
        self.session.headers["Content-Type"] = "application/json"
        self.session.headers["A2A-Version"] = "1.0"
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self._endpoint = None

    def discover(self) -> dict:
        """The first step is always reading the Agent Card; never hard-code the endpoint."""
        card = self.session.get(
            f"{self.base_url}/.well-known/agent-card.json", timeout=15
        ).json()
        # supportedInterfaces is an ordered list; the first entry is preferred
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
            raise RuntimeError(f"A2A error: {resp['error']}")
        return resp.get("result", resp)

    def send(self, text: str, task_id: str | None = None, context_id: str | None = None) -> dict:
        message = {"role": "ROLE_USER", "parts": [{"text": text}]}
        # When resuming an interrupted task, the same taskId and contextId must be included
        if task_id:
            message["taskId"] = task_id
        if context_id:
            message["contextId"] = context_id
        return self._rpc("SendMessage", {"message": message})

    def get_task(self, task_id: str) -> dict:
        result = self._rpc("GetTask", {"id": task_id})
        return result.get("task", result)

    def wait(self, task_id: str, timeout_s: int = 300, interval_s: float = 2.0) -> dict:
        """Poll until a terminal or interrupted state. Webhook push is better in production."""
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            task = self.get_task(task_id)
            state = task["status"]["state"]
            if state in TERMINAL_STATES or state in INTERRUPTED_STATES:
                return task
            time.sleep(interval_s)
        raise TimeoutError(f"Task {task_id} timed out without completing")


def extract_text(task: dict) -> str:
    """Join all text parts from every artifact."""
    chunks = []
    for artifact in task.get("artifacts", []):
        for part in artifact.get("parts", []):
            if "text" in part:
                chunks.append(part["text"])
    return "\n".join(chunks)


if __name__ == "__main__":
    client = A2AClient("https://agent.example.com")
    card = client.discover()
    print("Their capabilities:", [s["name"] for s in card.get("skills", [])])

    result = client.send("Review this expense report: a 3-day trip, hotel 600 per night, tier-1 city.")
    task = result.get("task", result)

    if task["status"]["state"] not in TERMINAL_STATES:
        task = client.wait(task["id"])

    state = task["status"]["state"]
    if state == "TASK_STATE_INPUT_REQUIRED":
        # Interrupted state: supply the missing information, resuming with the same taskId / contextId
        answer = input("They need more information: " + extract_text(task) + "\nYour answer: ")
        result = client.send(answer, task_id=task["id"], context_id=task.get("contextId"))
        task = client.wait(result.get("task", result)["id"])

    print("Final state:", task["status"]["state"])
    print("Output:", extract_text(task))
```

### Official SDKs

If you don't want to write the protocol layer by hand, use the official SDKs: ([source](https://www.agentic-commerce.dev/Agentic_Commerce_For_Developers.pdf))

```bash
pip install a2a-sdk          # Python
npm install @a2a-js/sdk      # JavaScript
go get github.com/a2aproject/a2a-go   # Go
```

Java gets it through Maven, .NET through `dotnet add package A2A`.

---

## 12.10 In Passing: A2UI and AG-UI

In 2026 you will see two more acronyms next to A2A. Don't mix them up: ([source](https://opensource.googleblog.com/2026/04/meet-the-a2family.html))

| Name | What it solves | In one line |
|------|---------|--------|
| **A2A** | Agent ↔ Agent | Colleagues phoning each other |
| **A2UI** | Agent → interface | The Agent returns a **declarative component description**; the client renders it with pre-approved components and executes no arbitrary code |
| **AG-UI** | Agent ↔ frontend | A low-latency streaming protocol developed by CopilotKit, responsible for delivering events to the frontend |
| **MCP Apps** | Agent → interface (another route) | Put components in an iframe and orchestrate them with MCP events and tool calls |

A2UI's security design is worth learning from: **only components pre-approved in your catalog may be used**, rather than letting the Agent emit HTML/JS to execute directly. That is the precondition for "generative UI" reaching production.

---

## 12.11 Pitfall Records

**Pitfall 1: writing the Agent Card path as `agent.json`**

The specification now uses `/.well-known/agent-card.json`. The path in old tutorials returns 404.

**Pitfall 2: writing the state as `TASK_STATE_RUNNING`**

There is no such value. The specification has `TASK_STATE_WORKING`. A wrong value is rejected by server-side validation.

**Pitfall 3: sending more messages to a terminal task**

`COMPLETED` / `FAILED` / `CANCELED` / `REJECTED` are all terminal; sending again returns `UnsupportedOperationError`. Start a new task.

**Pitfall 4: changing the taskId when resuming from an interrupted state**

After `INPUT_REQUIRED` you must use the **same `taskId` and `contextId`**; otherwise the other side treats it as a new task and all prior context is lost.

**Pitfall 5: treating `AUTH_REQUIRED` as "already authorized"**

The specification explicitly forbids it. The state is only a signal; the authorization scope of a specific operation is yours to define and verify.

**Pitfall 6: brute-forcing long tasks with polling**

Polling a multi-hour task every 2 seconds wastes resources and times out easily. Use a Push Notification webhook instead.

**Pitfall 7: going multi-agent for the sake of it**

If two Agents must share all context, you have only added communication cost. Go back to the criterion in 12.1.

**Pitfall 8: treating the other side's Agent Card as trusted input**

A Card is JSON that can be tampered with. Verify the signature if there is one; if not, treat it as ordinary external input, and don't send credentials to the URL inside it.

**Pitfall 9: writing `A2A-Version` as `1.0.1`**

The specification only accepts `Major.Minor`: it uses SHOULD NOT for "using patch numbers in requests" and MUST NOT for "considering patch numbers during negotiation". The safe choice is to send `1.0` only.

---

## 12.12 Hands-On Exercises

### Exercise 1: Read a Real Agent Card (Difficulty: Easy)

Find a public A2A Agent, `curl` its Agent Card, and answer: which bindings are supported? Is streaming supported? How many skills? What authentication is required?

### Exercise 2: Implement Interrupted-State Resumption (Difficulty: Medium)

Using the client from 12.9, construct a request that is certain to enter `INPUT_REQUIRED` (for example, an expense report with incomplete information), and verify:
- Resuming with the same `taskId` works
- Deliberately using a new `taskId` loses the context

### Exercise 3: Wrap Chapter 7's Agent as an A2A Server (Difficulty: Hard)

Add an A2A layer to the Plan-and-Solve Agent you wrote in Chapter 7:
- Publish an Agent Card declaring one skill
- `SendMessage` creates a Task and executes it asynchronously
- If arguments are missing while executing the plan, transition to `INPUT_REQUIRED`
- Put the report into an Artifact when done

Acceptance criteria: the client from 12.9 can run the whole flow "discover → send task → supply input → get output".

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: The Card lives at /.well-known/agent-card.json; inspect preferredTransport / additionalInterfaces, capabilities.streaming, the skills array, and securitySchemes.
- **Ex2**: Send a request missing a required field to trigger INPUT_REQUIRED; resume with the same taskId; a new taskId is a new task with no old context on the server.
- **Ex3**: Map plan steps to Task states: missing input → INPUT_REQUIRED, done → COMPLETED + Artifact; get the minimal loop working before adding streaming.

</details>


---

## 12.13 Summary

| Topic | Core content |
|--------|---------|
| **When to go multi-agent** | When you need different contexts / permissions / trust boundaries — not for "more hands" |
| **Four patterns** | Supervisor–worker, pipeline, debate, peer delegation; start with supervisor–worker |
| **The soul of A2A** | Opaque Execution: collaborate without sharing internal implementation |
| **Five objects** | Agent Card / Task / Message / Part / Artifact |
| **Nine states** | Two interrupted states (INPUT/AUTH_REQUIRED), four terminal states |
| **Discovery** | `/.well-known/agent-card.json`, optionally JWS-signed |
| **Three bindings** | JSON-RPC 2.0 / gRPC / HTTP+JSON REST |
| **Long tasks** | Polling, SSE streaming, or webhook push — pick one |
| **MCP vs A2A** | Vertical tool integration vs horizontal colleagues; both under AAIF |
| **Version negotiation** | Send `A2A-Version: 1.0` with every request (Major.Minor only); unsupported versions return `VersionNotSupportedError` |

In one sentence:

> **MCP gives an Agent hands; A2A gives it colleagues — and colleagues do not need to look inside each other's heads.**

---

## Next Chapter Preview

By now your Agent can call tools, run long, and collaborate with other Agents.

But one question remains unanswered: **how do you know whether it is doing well?**

"I tried a few examples and it seemed fine" is not engineering. In **Chapter 13: Agent Evaluation and Observability**, we will:
- Understand why evaluating Agents is far harder than evaluating models
- Learn the difference between `pass@k` and `pass^k` — a distinction that will overturn how you think about "success rate"
- Build trajectory-level evaluation, LLM judges, and an observability pipeline
- Meet the leaderboard distortions caused by "the measuring instrument itself being wrong"

---

> Previous: [Chapter 11: The 2026 Agent Framework Landscape and How to Choose](../11-frameworks-2026/README.en-US.md)
>
> Next: [Chapter 13: Agent Evaluation and Observability](../13-agent-evals/README.en-US.md)

# Chapter 14: LangGraph in Practice — Drawing Your Agent as a Graph That Can Pause

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> [简体中文](README.md) | **English** (this page)

> **📌 Source statement for this chapter (original + first-hand verification)**
> The explanations, code, pitfall notes, and exercises in this chapter are original. Statements about version numbers, API behavior, and official recommendations were checked against the official LangGraph documentation, GitHub Releases, and PyPI metadata, and the examples were actually run on **Python 3.12.11 + langgraph 1.3.4** (2026-12-17).
>
> | Source | Used for |
> |------|------|
> | [LangGraph docs: Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) | Official definitions of State / Node / Edge / Reducer / super-step |
> | [LangGraph docs: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | Checkpointer, `thread_id`, `InMemorySaver` is RAM-only, `PostgresSaver` / `SqliteSaver` in production |
> | [LangGraph docs: Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) | `interrupt()` / `Command(resume=...)`, node re-runs from the start on resume, `GraphOutput` and stream-part structure under `version="v2"` |
> | [LangGraph Releases](https://github.com/langchain-ai/langgraph/releases) · [PyPI: langgraph](https://pypi.org/project/langgraph/) | 1.3.4 release (2026-12-16), `requires_python >= 3.11`, dependency versions; 1.3.4 deprecates `step_timeout` on the sync path ([PR #10205](https://github.com/langchain-ai/langgraph/pull/10205)); 1.3.5 (2026-12-18) ships with prebuilt 1.2.0, ToolNode names the tool call in the config ([PR #10192](https://github.com/langchain-ai/langgraph/pull/10192)); 1.3.6 (2026-12-22) ships with checkpoint 4.4.2: per-entry search text for TranscriptChannel ([PR #10282](https://github.com/langchain-ai/langgraph/pull/10282)), messages kept when a channel changes to/from TranscriptChannel ([PR #10221](https://github.com/langchain-ai/langgraph/pull/10221)), checkpoint floor raised to >=4.4.2 |
> | [LangGraph migration guide: Migrating from LangGraph v0](https://docs.langchain.com/oss/python/migrate/langgraph-v1) | `prebuilt.create_react_agent` is deprecated; officially points to `langchain.agents.create_agent` |
> | [PyPI: langgraph-checkpoint-sqlite](https://pypi.org/project/langgraph-checkpoint-sqlite/) · [langgraph-checkpoint-postgres](https://pypi.org/project/langgraph-checkpoint-postgres/) | Names and versions of the standalone persistent checkpointer packages (measured 2026-12-17: 3.2.0 / 3.3.0, both require Python 3.11+) |
>
> Full sources and a description of the changes are in [SOURCES.en-US.md](../../SOURCES.en-US.md).

---

## 14.1 First Question: When Is a Hand-Written Loop Not Enough?

In [Chapter 4](../04-first-agent/README.en-US.md), we hand-wrote a ReAct loop in a few dozen lines of Python: call the model in a `while` loop, run tools, push results back into the message list, until the model asks for no more tools. That code still works, and it is fully transparent.

LangGraph is not here to replace it; it is here to solve four things a hand-written loop eventually runs into:

| Need | Hand-written `while` loop (Ch 4) | What LangGraph gives you |
|------|----------------------|------------------|
| Multi-turn tool calls | Write your own `while` and `messages` | The loop is an edge in the graph; the flow can be drawn at a glance |
| Pause mid-way for human approval | Store state yourself, write resume logic yourself | `interrupt()` + checkpointer |
| Continue after a process restart | Serialize state to a file/database yourself | checkpointer + `thread_id` |
| Parallel branches | Spin up threads/coroutines and merge yourself | Parallel nodes in the same super-step |
| See what each step is doing | Print it yourself | `stream(stream_mode=..., version="v2")` |

In one sentence: **LangGraph is a low-level orchestration framework and runtime** — it does not write prompts for you and does not lock you to a model provider; it provides the infrastructure of "**graph + state + persistence + interrupts + streaming**".

So the rule of thumb is simple:

- The flow is a straight line and is discarded after one run → the hand-written loop from Chapter 4 is simpler; no need for a framework.
- The flow has loops, has to pause for a human, has to resume after a crash, or has to keep separate memory per session → read on.

---

## 14.2 Environment and Versions

- **Python 3.11+ is required.** Measured from PyPI metadata: `langgraph` 1.3.x has `requires_python >=3.11` (Python 3.10 support was removed in 1.3.0; see [Chapter 11, section 11.3](../11-frameworks-2026/README.en-US.md)).
- **As of 2026-12-24, the latest version on PyPI is `langgraph` 1.3.6** (released 2026-12-22, measured from GitHub Releases and PyPI metadata). It depends on `langchain-core>=1.4.7`, `langgraph-checkpoint>=4.4.2`, `langgraph-prebuilt>=1.2.0`, and `langgraph-sdk>=0.4.16` — compared with 1.3.5, **the checkpoint floor moves from 4.4.1 to 4.4.2**. 1.3.6 shipped together with `langgraph-checkpoint` 4.4.2 and lists two changes since 1.3.5 besides the release commit, both about TranscriptChannel (see Chapter 11, 11.3): each entry can carry its own search text ([PR #10282](https://github.com/langchain-ai/langgraph/pull/10282), also included in checkpoint 4.4.2), and a thread keeps its messages when its channel changes to or from TranscriptChannel ([PR #10221](https://github.com/langchain-ai/langgraph/pull/10221)). **The examples in this chapter still pin 1.3.4 and were actually run on it** (see below); when upgrading to 1.3.6 note the checkpoint floor becomes 4.4.2.

```bash
# Examples 1 and 2 only need langgraph itself
pip install langgraph==1.3.4

# Example 3 talks to a real model, so add a model client (works with OpenAI-compatible endpoints)
pip install langgraph==1.3.4 langchain-openai
```

> **Verification note (being honest)**: Examples 1 and 2 were actually run on Python 3.12.11 + langgraph 1.3.4; the "expected output" in each section is the real output. Example 3 **was only run with a scripted fake model substituted for `ChatOpenAI`, running the same graph** — the author **did not make a real network call to a model**. To run it, set `API_KEY` / `BASE_URL` / `MODEL` yourself (see [code/README.en-US.md](../../code/README.en-US.md)).

### A small change in 1.3.4: `step_timeout` on the synchronous path is deprecated

[PR #10205](https://github.com/langchain-ai/langgraph/pull/10205) (merged 2026-12-16, shipped in 1.3.4) points out: synchronous `invoke()` / `stream()` cannot stop a node that is already running (a started Python thread cannot be force-cancelled); they can only raise `TimeoutError` after the node returns. So in 1.3.4, **setting `step_timeout` on synchronous `invoke()` / `stream()`** emits a `LangGraphDeprecatedSinceV13` warning telling you to use `ainvoke()` / `astream()`, which can cancel async nodes; from 1.4 the sync path will raise instead. The async path is unaffected and does not emit this warning.

---

## 14.3 Four Concepts: State, Node, Edge, Reducer

### State: a typed shared scratchpad

State is defined with `TypedDict`; each field is a **channel**. Nodes do not mutate it directly; they return "fields to update", and the runtime merges them according to the channel rules.

### Reducer: how old and new values are merged

A field without a reducer follows the **last-write-wins** default; `Annotated[type, function]` replaces that rule. The two most common ones:

```python
from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class State(TypedDict):
    messages: Annotated[list, add_messages]            # reducer: append messages (and convert dicts into message objects)
    log: Annotated[list, lambda old, new: old + new]   # reducer: concatenate two lists
    tries: int                                         # no reducer: plain overwrite
```

### Node: a plain function

It receives the current state and returns a "partial update" dict; it does not need to return the whole state.

### Edge: decides where to go next

- `add_edge(a, b)`: a normal edge — after `a` runs, go to `b`;
- `add_conditional_edges(a, router, {...})`: a conditional edge — the router only reads state and returns the next node's name;
- `START` / `END`: two special constants representing the graph's entry and exit.

### Super-step: parallel nodes share one round

The official docs put it clearly: LangGraph uses **message passing** in the style of Google's Pregel, advancing in discrete **super-steps** — **nodes running in parallel share one super-step; nodes running in sequence use separate super-steps**.

That has a very practical consequence: if two parallel nodes in the same super-step write the **same key that has no reducer**, the runtime does not know which one to keep and raises an error. Measured on langgraph 1.3.4:

```text
InvalidUpdateError: At key 'step': Can receive only one value per step. Use an Annotated key to handle multiple values.
```

There are only two fixes: give the key a reducer (e.g. `lambda old, new: old + new`), or stop two parallel branches from writing the same key.

---

## 14.4 Example 1: Your First Graph (No API Key Needed)

The graph below simulates a small "draft → check → send back for a rewrite if not satisfied" loop. It **calls no model** and depends only on `langgraph` itself, so `python` runs it directly.

```python
# 01_min_graph.py — the smallest LangGraph graph, with no LLM calls
# Requires: pip install langgraph==1.3.4 (Python 3.11+)
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


# 1. Define the state: every field is a "channel"
#    messages uses add_messages as its reducer (appends messages); tries has no reducer, so plain overwrite
class State(TypedDict):
    messages: Annotated[list, add_messages]
    tries: int


# 2. A node is just a function: it receives the current state and returns "fields to update" (not the whole state)
def draft(state: State) -> dict:
    tries = state["tries"] + 1
    return {
        "messages": [{"role": "assistant", "content": f"Draft {tries}"}],
        "tries": tries,
    }


# 3. The router for a conditional edge: only reads state and returns "the next node's name"; it does not mutate state
def check(state: State) -> str:
    return "accept" if state["tries"] >= 2 else "retry"


def accept(state: State) -> dict:
    return {"messages": [{"role": "assistant", "content": "Approved"}]}


# 4. Build the graph: nodes + edges (START / END are two special nodes)
builder = StateGraph(State)
builder.add_node("draft", draft)
builder.add_node("accept", accept)
builder.add_edge(START, "draft")
builder.add_conditional_edges("draft", check, {"retry": "draft", "accept": "accept"})
builder.add_edge("accept", END)

# 5. Compile: without a checkpointer this graph "forgets everything" once a run ends
graph = builder.compile()

if __name__ == "__main__":
    inputs = {"messages": [{"role": "user", "content": "Write a slogan"}], "tries": 0}

    # 6. Watch every step with the version="v2" streaming format: chunks are {"type", "ns", "data"} triples
    for chunk in graph.stream(inputs, stream_mode="updates", version="v2"):
        for node, update in chunk["data"].items():
            print(f'[{chunk["type"]}] node {node} returned keys: {list(update.keys())}')

    # 7. Run again to get the final state (no version passed: defaults to v1, and invoke returns the state dict)
    final = graph.invoke(inputs)
    print("Final messages:", [m.content for m in final["messages"]])
    print("Loop count tries:", final["tries"])
```

**Expected output** (measured on langgraph 1.3.4):

```text
[updates] node draft returned keys: ['messages', 'tries']
[updates] node draft returned keys: ['messages', 'tries']
[updates] node accept returned keys: ['messages']
Final messages: ['Write a slogan', 'Draft 1', 'Draft 2', 'Approved']
Loop count tries: 2
```

A few details worth pausing on:

- `draft` ran **twice**, because the router `check` returned `"retry"` the first time and sent the flow back to `draft`. **The loop is part of the graph** — no `while` needed.
- A node returns only the fields it changed; `messages` is appended per `add_messages`, `tries` is overwritten per the default rule.
- In the end, each item in `final["messages"]` is a message object (`HumanMessage` / `AIMessage`), so you read `.content` for the text — the most common trap when migrating from Chapter 4's dict messages (more in 14.9).
- A stream chunk looks like `{"type": "updates", "ns": (), "data": {...}}` — this is the uniform `version="v2"` format (more in 14.8).

---

## 14.5 Persistence: Checkpointer and `thread_id`

The graph in Example 1 "forgets everything" once a run ends — because no checkpointer was passed to `compile()`. To keep state (multi-turn memory, resuming after a crash, and recovering from interrupts all rely on it), only two steps are needed:

1. `builder.compile(checkpointer=InMemorySaver())`;
2. pass `config={"configurable": {"thread_id": "some-session-id"}}` on every call.

`thread_id` is a **save slot**: the same `thread_id` loads the same state back; a different `thread_id` is a brand-new session.

Three facts about choosing a checkpointer (official Persistence docs + measurements):

- In 1.3.4, `InMemorySaver` and `MemorySaver` are **the same class** (measured: `MemorySaver is InMemorySaver` is `True`), and it is the most convenient one for daily use and testing;
- But both **live in memory and are lost on process restart** (official docs: "MemorySaver and InMemorySaver store checkpoints in RAM. When the process restarts, all checkpoints are lost."), so they fit learning and tests only;
- For production, switch to the official persistent implementations: `SqliteSaver` (PyPI package `langgraph-checkpoint-sqlite`, latest 3.2.0 as measured on 2026-12-17) or `PostgresSaver` (`langgraph-checkpoint-postgres`, latest 3.3.0). Both are separately installed packages and both require Python 3.11+.

---

## 14.6 Example 2: Human-in-the-Loop — `interrupt()` and `Command(resume=...)`

"A tool is about to delete a file, so pause and ask a human first" — this is one of the most common requirements when putting agents into production. LangGraph's approach: inside a node, call `interrupt(payload)` to **suspend** the graph; when the human answers, send the value back with `Command(resume=value)`, which becomes the return value of `interrupt()`.

```python
# 02_checkpoint_interrupt.py — persistence + human-in-the-loop interrupt
# Requires: pip install langgraph==1.3.4 (Python 3.11+); no API key needed
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import Command, interrupt


class State(TypedDict):
    messages: Annotated[list, add_messages]
    log: Annotated[list, lambda old, new: old + new]  # custom reducer: concatenate two lists


def draft(state: State) -> dict:
    return {
        "messages": [{"role": "assistant", "content": "Draft: early to bed, early to rise."}],
        "log": ["draft ran once"],
    }


def review(state: State) -> dict:
    # WARNING: every line before interrupt() is re-executed when the graph resumes (official docs: "the node re-runs from the beginning on every resume")
    #          so do not put non-repeatable side effects (send an email, charge a card) here
    print("  [review] entering node (printed on the first run and on every resume)")
    decision = interrupt({"question": "Approve this draft?", "draft": state["messages"][-1].content})
    return {
        "messages": [{"role": "assistant", "content": f"Review result: {decision}"}],
        "log": [f"review received: {decision}"],
    }


builder = StateGraph(State)
builder.add_node("draft", draft)
builder.add_node("review", review)
builder.add_edge(START, "draft")
builder.add_edge("draft", "review")
builder.add_edge("review", END)

# Key point: compile with a checkpointer, otherwise the interrupt cannot be resumed
graph = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    # thread_id is the "save slot" for this session's state: the same thread_id loads the same state
    config = {"configurable": {"thread_id": "doc-001"}}

    # First run: stops at interrupt()
    first = graph.invoke(
        {"messages": [{"role": "user", "content": "Write me a health slogan"}], "log": []},
        config,
        version="v2",
    )
    # With version="v2", invoke returns a GraphOutput: .value is the state, .interrupts is the payload waiting for a human answer
    print("Stopped at node:", graph.get_state(config).next)
    print("Waiting for a human:", [item.value for item in first.interrupts])

    # Resume after the human answers: the value in Command(resume=...) is sent back as interrupt()'s return value
    second = graph.invoke(Command(resume="approved for release"), config, version="v2")
    print("Log after resume:", second.value["log"])
    print("Still interrupted after resume:", bool(second.interrupts))
```

**Expected output** (measured on langgraph 1.3.4):

```text
  [review] entering node (printed on the first run and on every resume)
Stopped at node: ('review',)
Waiting for a human: [{'question': 'Approve this draft?', 'draft': 'Draft: early to bed, early to rise.'}]
  [review] entering node (printed on the first run and on every resume)
Log after resume: ['draft ran once', 'review received: approved for release']
Still interrupted after resume: False
```

Notice that `[review] entering node` was **printed twice**: once when really entering the node, and once when the node **re-runs from the start** on resume. This is the official rule for `interrupt()` (official docs: "the runtime restarts the entire node from the beginning—it does not resume from the exact line where interrupt was called"), and it is the biggest difference from "suspending a thread". Four rules follow:

1. **A checkpointer is mandatory.** Without one, the first `invoke` still stops and returns `__interrupt__`, but resuming raises an error (measured on 1.3.4: `RuntimeError: Cannot use Command(resume=...) without checkpointer`).
2. **Code before `interrupt()` re-runs.** A line printed, an email sent, a card charged — all happen again on resume. Move side effects after `interrupt()`, or make them idempotent.
3. **The value in `Command(resume=value)` is the return value of `interrupt()`**; on resume the node continues from the line after `interrupt()`.
4. **Under `version="v2"`, `invoke` returns a `GraphOutput`**: `.value` is the state dict and `.interrupts` is the tuple of payloads waiting for answers (the official Interrupts docs state this explicitly; the default v1 API puts it under the `__interrupt__` key of the state dict). To check "which node is the graph parked at", use `graph.get_state(config).next`.

---

## 14.7 Example 3: Wiring a Real Model — Hand-Building a ReAct Loop with StateGraph

Examples 1 and 2 have no model. Now let us rebuild Chapter 4's ReAct loop as a graph: the `agent` node calls the model, the `tools` node runs tools, and a conditional edge decides whether to go "back to the model" or "finish".

```python
# 03_react_graph.py — hand-build a ReAct loop that calls tools, using StateGraph
# Requires: pip install langgraph==1.3.4 langchain-openai
# Environment variables: API_KEY / BASE_URL / MODEL (configuration convention in code/README.md)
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
    """Return today's weather for a city (fixed teaching data; no network)."""
    return f"{city}: sunny, 22°C, wind 2"


tools = [get_weather]

# The same three environment variables used across the project; ChatOpenAI is just a model client, not a no-argument OpenAI constructor
model = ChatOpenAI(
    api_key=os.environ.get("API_KEY", "your-api-key"),
    base_url=os.environ.get("BASE_URL", "https://api.openai.com/v1"),
    model=os.environ.get("MODEL", "gpt-6.2-sol"),
    temperature=0,
).bind_tools(tools)


def call_model(state: State) -> dict:
    # The model only decides "reply or request tools"; the actual loop is formed by the graph's edges
    return {"messages": [model.invoke(state["messages"])]}


builder = StateGraph(State)
builder.add_node("agent", call_model)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "agent")
# tools_condition: if the last message has tool_calls, route to "tools"; otherwise route to "__end__"
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")  # after tools run, go back to the model — the ReAct loop

# With a checkpointer: multi-turn conversations with the same thread_id automatically carry history
graph = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "weather-1"}}
    user_input = {"messages": [{"role": "user", "content": "What is the weather in Shanghai today?"}]}

    for chunk in graph.stream(user_input, config, stream_mode="updates", version="v2"):
        for node, update in chunk["data"].items():
            last = update["messages"][-1]
            tool_calls = getattr(last, "tool_calls", None)
            if tool_calls:
                print(f"node {node}: requesting tools {[c['name'] for c in tool_calls]}")
            else:
                print(f"node {node}: {last.content}")

    print("Number of messages in history:", len(graph.get_state(config).values["messages"]))
```

**Expected output** (measured with a scripted fake model substituted for `ChatOpenAI`; a real model will phrase things differently):

```text
node agent: requesting tools ['get_weather']
node tools: Shanghai: sunny, 22°C, wind 2
node agent: It is sunny in Shanghai today, 22°C.
Number of messages in history: 4
```

Check three things before running: `langgraph` and `langchain-openai` are installed; the environment variables `API_KEY` / `BASE_URL` / `MODEL` are set; your model supports function calling (`bind_tools`).

**Why not `langgraph.prebuilt.create_react_agent`?** Because in the langgraph 1.3.4 source it is decorated with `@deprecated`, so calling it emits a `LangGraphDeprecatedSinceV10` warning (measured):

```text
create_react_agent has been moved to `langchain.agents`. Please update your import to `from langchain.agents import create_agent`. Deprecated in LangGraph V1.0 to be removed in V2.0.
```

The official [migration guide](https://docs.langchain.com/oss/python/migrate/langgraph-v1) also points to `langchain.agents.create_agent`. The building blocks `ToolNode` and `tools_condition` are not deprecated, and hand-building once here is exactly so you can see what happens inside the graph; later, when you want the high-level wrapper, use `create_agent` per the official docs.

---

## 14.8 Streaming: Why Every Example Here Passes `version="v2"`

Reading the function signatures in langgraph 1.3.4 shows that `invoke()` and `stream()` **still default to `version="v1"`**. The difference between the two formats was measured:

| | `version="v1"` (default) | `version="v2"` (passed explicitly in this chapter) |
|---|---|---|
| Each chunk of `stream(stream_mode="updates")` | `{"node name": update}` | `{"type": "updates", "ns": (), "data": {"node name": update}}` |
| `invoke()` returns | the state dict; interrupt payloads under the `__interrupt__` key | a `GraphOutput`: `.value` is the state, `.interrupts` is the tuple of payloads |
| Interrupts in values parts | no separate field | `values` parts carry an `interrupts` field (official Interrupts docs) |

`ns` is the namespace tuple (an empty tuple `()` for the root graph; subgraphs add a path), and `type` is the `stream_mode` (`updates` / `values` / `messages`, etc.). **v2 unifies the different modes into one three-part structure**, so consuming a stream does not require checking the mode and guessing the dict shape first.

As for the older **v3 event stream** (`stream_events(version="v3")`): since 1.3.3 it is deprecated, emits a `LangGraphDeprecatedSinceV13` warning on every call, and is officially planned for removal in 1.4.0; the replacement is `stream()` + `stream_mode` + `version="v2"` from this section (details in [Chapter 11, section 11.3](../11-frameworks-2026/README.en-US.md)). This chapter does not teach v3.

---

## 14.9 Pitfall Records

1. **No `add_messages` on the message field → append becomes overwrite.** Declaring the field as plain `messages: list` and returning `{"messages": ["a"]}` from a node replaces the whole list: measured, an input of `["seed"]` ends up as `["b"]` after passing through two nodes. The right way is `Annotated[list, add_messages]`; and two parallel branches writing a key without a reducer will raise `InvalidUpdateError`.
2. **After `add_messages` you get message objects, not dicts.** In Chapter 4's hand-written loop, `state["messages"][-1]["content"]` works; in LangGraph state it raises `TypeError: 'AIMessage' object is not subscriptable` (measured). Use `state["messages"][-1].content`.
3. **Side effects before `interrupt()`.** On resume the node re-runs from the start, so code above `interrupt()` executes twice (the printed line in Example 2 is the proof). Notification, database writes, and charges should go after `interrupt()` or be made idempotent.
4. **Forgetting the checkpointer.** The first `invoke` still stops at the interrupt, but resuming raises `RuntimeError: Cannot use Command(resume=...) without checkpointer` (measured). Do not wait until "it cannot resume" to find out.
5. **Sharing one `thread_id` across sessions.** State leaks from one user to another; one `thread_id` per user/task.
6. **Following old docs and writing `from langgraph.prebuilt import create_react_agent`.** In 1.3.4 it emits a `LangGraphDeprecatedSinceV10` warning; for new code, follow the official migration guide to `langchain.agents.create_agent`, or hand-build the graph as in Example 3.
7. **Setting `step_timeout` on the graph and then calling synchronous `invoke()` / `stream()`.** Since 1.3.4 it emits a `LangGraphDeprecatedSinceV13` warning; the official guidance is to use `ainvoke()` / `astream()`, and from 1.4 the sync path will raise (PR #10205). Note that `step_timeout` is not an argument of `invoke()` (measured on 1.3.4: writing `graph.invoke(..., step_timeout=5)` directly has no effect and emits no warning); it is a `Pregel` constructor argument, which on the `StateGraph` path corresponds to the compiled graph object's `step_timeout` attribute.

---

## 14.10 Hands-On Exercises

### Exercise 1: Change the Threshold, Add a Branch (Difficulty: Easy)

Change `tries >= 2` in Example 1 to `tries >= 3` and confirm `draft` appears three times; then add a `score` field (no reducer), let `accept` assign it a value, and check whether it exists in the final state.

### Exercise 2: Two Interrupts in a Row (Difficulty: Medium)

In Example 2's `review` node, call `interrupt()` a second time asking "which channel should we publish to?", then resume twice with `Command(resume=...)` and print the return value each time. Explain: why do the official docs advise against a `while True` + `interrupt()` loop inside a single node?

(Hint: the official Interrupts docs say that because the node re-runs from the start on every resume, multiple `interrupt()` calls inside a loop cause every resume to replay all previous iterations. Multiple `interrupt()` calls in the same node are matched with resume values **in call order**.)

### Exercise 3: Persist State to Disk (Difficulty: Hard)

Replace `InMemorySaver` in Example 3 with `SqliteSaver` from `langgraph-checkpoint-sqlite` (first run `pip install langgraph-checkpoint-sqlite`). Run one conversation, end the process, then start a new process, ask a second question with the same `thread_id`, and verify that the model really sees the previous turn's history.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Keys without a reducer are overwritten by default; observe whether score survives in the final state to feel the difference from Annotated reducers.
- **Ex2**: The two interrupts map to the two resume values in call order; the node reruns from the top on every resume, so a while loop replays earlier iterations.
- **Ex3**: SqliteSaver.from_conn_string("checkpoints.sqlite"); use the same thread_id in a new process; verify by checking that state messages include the previous turn.

</details>


---

## 14.11 Summary

| Concept | Core takeaway |
|--------|---------|
| When to use LangGraph | Flows with loops, human pauses, crash-resume, or per-session isolation; straight-line flows can stay hand-written |
| State / Reducer | Fields defined in a `TypedDict`; no reducer = last-write-wins, `Annotated[list, add_messages]` appends messages |
| Super-steps and parallelism | Parallel nodes share one super-step; writing the same key without a reducer raises `InvalidUpdateError` |
| Persistence | `compile(checkpointer=InMemorySaver())` + `thread_id`; the in-memory version is lost on restart, use the SQLite/Postgres packages in production |
| Human-in-the-loop | `interrupt()` suspends, `Command(resume=...)` resumes; **the node re-runs from the start on resume**, so side effects must be idempotent |
| 1.3 API changes | `version="v2"` three-part stream chunks and `GraphOutput`; `create_react_agent` and the v3 event stream are deprecated; sync `step_timeout` deprecated since 1.3.4 |

One-sentence summary:

> **A graph solves "the flow is visible, the state is storable, and a pause is resumable"; LangGraph turns all three into one set of APIs.**

---

## What to Learn Next

- Go back to [Chapter 11, section 11.3](../11-frameworks-2026/README.en-US.md) for the LangGraph 1.3 version changes and "choosing by scenario"
- Re-read [Chapter 10, Context Engineering](../10-context-engineering/README.en-US.md): how much context each node in the graph sees is up to you
- Use the methods from [Chapter 13, Evaluation](../13-agent-evals/README.en-US.md) to write a few hard-constraint tests for this graph (e.g. "the publish node cannot run without human approval")
- Next chapter: [Chapter 15, Dify and Low-Code Platforms](../15-dify/README.en-US.md) — code-first graphs vs drag-and-drop workflows, and how to choose

---

> Previous chapter: [Chapter 13: Agent Evaluation and Observability](../13-agent-evals/README.en-US.md)
>
> Back to: [Project home](../../README.en-US.md)
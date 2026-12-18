# Chapter 10: Context Engineering — Keeping Long-Running Agents on Track

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **📌 Source statement for this chapter (translation + integration)**
> This chapter **reorganizes and rewrites in Chinese** the English primary sources below; the code was rewritten to fit this tutorial's Chapter 4–7 Agent, not copied from the originals.
>
> | Source | Used for |
> |------|------|
> | [Anthropic: Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Attention budget, compaction, structured note-taking, subagents — the three big tools |
> | [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Initializer Agent + progress file, relaying across context windows |
> | [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | Compaction-aware prompting, suppressing subagent overuse |
> | [Agent Skills specification](https://github.com/agentskills/agentskills) | The tiered loading idea behind progressive disclosure |
>
> Full sources and a description of the changes are in [SOURCES.md](../../SOURCES.en-US.md).

> [简体中文](README.md) | **English** (this page)

---

## 10.1 A Scene You Will Certainly Meet

You ask an Agent to refactor a project with 30 files. For the first 20 minutes it does well. Then:

- It starts reading the same file again and again
- It forgets you said "don't touch `config.py`"
- It calls a tool it already called three rounds ago and gets exactly the same result
- Finally it announces "task complete" — when only half the work is done

**The model did not get dumber; the context got polluted.**

In Chapter 5 we covered memory, focusing on "how to remember". This chapter is about the opposite problem: **how to forget what should be forgotten.**

---

## 10.2 Why "Switch to a Model with a Bigger Window" Does Not Work

Intuitively, if the context does not fit, use a model with a bigger window. But here is a counter-intuitive fact:

> **Models do not use context uniformly. The longer the input, the lower the accuracy — and the drop is uneven.**

Anthropic explains this as an **attention budget**: a Transformer has to build pairwise relations among tokens, on the order of n². The fuller the window, the thinner the attention is spread. Every token you add spends part of that budget. ([source](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents))

Another analogy:

> The context window is not a hard drive; it is a **workbench**.
> No matter how big the hard drive is, if 200 documents are spread out on the bench at once, you still cannot find the one you need.

So the right idea is not "enlarge the workbench" but **deciding what stays on the bench and what goes back in the filing cabinet**. That is what the name "context engineering" means — it replaces the narrower "prompt engineering".

### What Is Competing for Space in the Context

| Component | Typical size | Worth keeping resident? |
|------|---------|-------------|
| System prompt / behavior spec | Hundreds to thousands of tokens | ✅ Must stay |
| Tool definitions (Schema + description per tool) | Tens to hundreds of tokens each | ⚠️ The more tools, the costlier |
| User instructions | Tens to hundreds of tokens | ✅ Must stay |
| **Historical tool results** | **Thousands to tens of thousands of tokens** | ❌ **The biggest waste** |
| The model's intermediate reasoning | Hundreds to thousands of tokens | ⚠️ Partly droppable |

See it clearly: **the culprit is usually historical tool results.** A `read_file` returns 3000 lines of code; twenty steps later it is still sitting in the context, long after the model finished using it.

---

## 10.3 Tool One: Clear Stale Tool Results (Lightest, Do It First)

This is **the highest-value move**, and the "lightest form of compaction" Anthropic explicitly recommends: tool result clearing. ([source](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents))

The logic is simple:

> A tool was called fifteen steps ago and its raw output has already been digested into a decision — why should the model read it verbatim again?

### Complete Code

```python
# context_clearing.py — clear stale tool results
# Use it after the short-term memory management from Chapter 5

# Keep the full tool results of the most recent N rounds; older ones keep only a one-line summary
KEEP_RECENT_TOOL_RESULTS = 3

# The placeholder left after clearing; it must tell the model "something used to be here"
CLEARED_PLACEHOLDER = "[Tool result cleared: the content was already used in earlier steps. Call the tool again if you need the raw data.]"


def clear_stale_tool_results(messages: list) -> list:
    """
    Replace stale tool results with a placeholder, keeping the message structure unchanged.

    Why keep the structure instead of deleting messages?
    Because the OpenAI format requires every tool_call_id to have a matching role="tool" message;
    deleting it makes the API raise an error. This is the most common beginner pitfall.
    """
    # 1) First find the indices of all tool result messages
    tool_indices = [i for i, m in enumerate(messages) if m.get("role") == "tool"]

    # 2) Leave the most recent N alone, clear the rest
    to_clear = set(tool_indices[:-KEEP_RECENT_TOOL_RESULTS]) if len(tool_indices) > KEEP_RECENT_TOOL_RESULTS else set()

    cleaned = []
    for i, m in enumerate(messages):
        if i in to_clear and m.get("content") != CLEARED_PLACEHOLDER:
            # Copy before modifying; do not mutate the caller's data in place
            m = dict(m)
            m["content"] = CLEARED_PLACEHOLDER
        cleaned.append(m)
    return cleaned


def estimate_tokens(messages: list) -> int:
    """
    Roughly estimate the token count. Chinese is about 1 character ≈ 1 token, English about 4 characters ≈ 1 token.
    In production use tiktoken for an exact count; here we avoid extra dependencies for teaching purposes.
    """
    total_chars = sum(len(str(m.get("content") or "")) for m in messages)
    return total_chars // 2  # a conservative estimate for mixed Chinese/English
```

### Demonstrating the Effect

```python
messages = [
    {"role": "system", "content": "You are a coding assistant"},
    {"role": "user", "content": "Refactor this project"},
    # ... 20 rounds of tool calls in between, each read_file returning 3000 lines ...
]

print("Before clearing:", estimate_tokens(messages))   # e.g. 48000
messages = clear_stale_tool_results(messages)
print("After clearing:", estimate_tokens(messages))   # e.g. 6500
```

### Three Practical Rules

1. **The placeholder must say "you can fetch it again"** — otherwise the model assumes the data does not exist and starts making things up.
2. **Do not clear the most recent rounds** — the model may be in the middle of multi-step reasoning based on them.
3. **Keep the structure** — the pairing of `tool_call_id` must not break.

---

## 10.4 Tool Two: Compaction

Clearing can only throw away tool output. When the **whole conversation** nears the window limit, you need compaction:

> Summarize the conversation that is near the limit into a high-fidelity summary, then **start a new context window** with that summary. ([source](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents))

What Claude Code does: keep architectural decisions, unresolved bugs, and implementation details; drop redundant tool output and messages; then continue with the compacted context **plus the five most recently accessed files**.

### The Hard Part of Compaction: What to Keep, What to Drop

The official guidance gives a very concrete tuning path:

> **Maximize recall first, then optimize precision.**
> First make sure the compaction prompt captures every relevant piece of information in the trajectory, then iterate to remove the excess.

Why this order? Because **the loss from over-compaction is irreversible** — some detail looks unimportant at the time and only turns out to be critical twenty steps later. Better to be verbose first and trim later.

### Complete Code

```python
# compaction.py — context compaction
import os

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.2-sol")

# The compaction prompt: note that it REPLACES the default summarization logic, it does not supplement it
COMPACT_PROMPT = """Please compact the following Agent work trajectory into a handoff summary.
The next Agent will read only this summary and then continue the work, so the summary must be able to
support later decisions on its own.

Must keep:
1. The user's original goal and every explicit constraint (e.g. "do not modify a certain file")
2. Architectural decisions already made, and the reasons for them
3. The list of completed work (down to file names / function names)
4. Unresolved issues, known bugs, to-do items
5. Key quantitative facts (numbers, paths, IDs, version numbers), kept verbatim

Must drop:
1. Raw tool output (full file text, long lists, logs)
2. Intermediate ideas that were already overturned
3. Small talk and repetition

Output format:
## Goal and constraints
## Completed
## Key decisions
## To-do and risks
## Key facts
"""


def compact(messages: list, keep_recent: int = 6) -> list:
    """
    Compact the history, keeping the most recent keep_recent messages verbatim.

    Why keep the last few: the model is often in the middle of a multi-step action,
    and compacting the final steps too would make it lose the thread.
    """
    if len(messages) <= keep_recent + 2:
        return messages  # too short to be worth compacting

    system_msgs = [m for m in messages if m.get("role") == "system"]
    history = [m for m in messages if m.get("role") != "system"][:-keep_recent]
    recent = [m for m in messages if m.get("role") != "system"][-keep_recent:]

    # Flatten the history into plain text for the model to summarize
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

    # Carry the summary in a user message to avoid polluting the system role
    return system_msgs + [
        {"role": "user", "content": f"[Handoff summary of earlier work]\n{summary}\n\nPlease continue from here."}
    ] + recent
```

### When Should Compaction Trigger?

**Do not use a hard-coded token threshold.** The official advice is to judge by "how close you are to the model's limit", not by a fixed number.

A rule of thumb more reasonable than a fixed threshold:

> When **stale tool output** starts dominating the recent conversation instead of new reasoning, it is time to compact.

```python
def should_compact(messages: list, window_limit: int, headroom: float = 0.25) -> bool:
    """
    Trigger only after leaving headroom, so you do not run out of space halfway through.
    Compaction itself costs a model call and output space.
    """
    used = estimate_tokens(messages)
    return used > window_limit * (1 - headroom)
```

### Compaction vs Clearing — Don't Mix Them Up

| | Clearing | Compaction |
|---|-----------------|-------------------|
| Action | Drop tool results wholesale | Rewrite everything into a summary |
| Information | Gone; refetch if needed | Substance kept, verbatim detail lost |
| Cost | Nearly zero | One extra model call, usually blocking |
| When | **Do this by default** | When still near the limit after clearing |

---

## 10.5 Tool Three: Structured Note-taking

The first two tools are subtraction. Note-taking **moves information outside the context**:

> The Agent periodically writes notes to persistent storage outside the context window, and fetches them back when needed. ([source](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents))

Claude Code's todo list is exactly this pattern. Anthropic gives a fun example: a Claude Agent playing Pokémon used this pattern to accurately maintain its goals, explored areas, and battle strategy across thousands of game steps and multiple context resets.

### Complete Code

```python
# progress_notes.py — structured note-taking
from pathlib import Path
from datetime import datetime

PROGRESS_FILE = Path("agent-progress.md")

TEMPLATE = """# Agent work progress

## Goal and hard constraints
{goal}

## Completed
{done}

## In progress
{doing}

## To-do
{todo}

## Key facts (numbers / paths / IDs, kept verbatim)
{facts}

## Last updated
{ts}
"""


class ProgressNotes:
    """
    Write progress to a file on disk instead of leaving it in the context.
    Benefit: after a context reset, a new Agent can read the file and pick up where it left off.
    """

    def __init__(self, path: Path = PROGRESS_FILE):
        self.path = path
        self.data = {"goal": "", "done": [], "doing": "", "todo": [], "facts": []}
        if path.exists():
            self._load()

    def _load(self):
        """Restore state from the markdown. Simple section parsing, to avoid extra dependencies."""
        text = self.path.read_text(encoding="utf-8")
        section_map = {
            "## Goal and hard constraints": "goal",
            "## Completed": "done",
            "## In progress": "doing",
            "## To-do": "todo",
            "## Key facts": "facts",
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
                goal=self.data["goal"] or "(not set)",
                done="\n".join(f"- {x}" for x in self.data["done"]) or "(none)",
                doing=self.data["doing"] or "(none)",
                todo="\n".join(f"- {x}" for x in self.data["todo"]) or "(none)",
                facts="\n".join(f"- {x}" for x in self.data["facts"]) or "(none)",
                ts=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
            encoding="utf-8",
        )

    def brief(self) -> str:
        """
        Inject only "what to do right now" into the context, not the whole note.
        This is the key to the note-taking pattern: writes can be detailed, reads must be brief.
        """
        return (
            f"Goal: {self.data['goal']}\n"
            f"In progress: {self.data['doing']}\n"
            f"Next step: {self.data['todo'][0] if self.data['todo'] else '(none)'}"
        )
```

### Turning It into an Agent Tool

```python
@mcp.tool()   # expose it with the Chapter 9 MCP style; without MCP, register it in the Chapter 6 mapping table
def update_progress(done: str = "", next_step: str = "", fact: str = "") -> str:
    """
    Update work progress. Call it once per completed subtask.
    done: what was just finished; next_step: what to do next; fact: a key fact worth remembering long term.
    """
    notes = ProgressNotes()
    if done:
        notes.data["done"].append(done)
    if next_step:
        notes.data["doing"] = next_step
    if fact:
        notes.data["facts"].append(fact)
    notes.save()
    return "Progress recorded"
```

**Write in detail, read in brief** — those few words are the whole essence of the note-taking pattern.

---

## 10.6 Tool Four: Sub-agent Isolation

The first three tools all manage **one Agent's own** context. Subagents go to the root:

> Let specialized subagents handle focused tasks in a **clean context window**. The main agent keeps the high-level plan; subagents do the deep technical work.
> A subagent may burn tens of thousands of tokens exploring, but **returns only a 1000–2000 token condensed summary**. ([source](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents))

The key difference:

> **Compaction is lossy; isolation is not.** The main agent's context **never contained** that exploration, so nothing is "lost".

![Sub-agent isolation](../assets/fig-16-subagent-isolation.png)

<details>
<summary>Original ASCII diagram</summary>

```text
Main agent context (clean)
├── Plan: map the dependencies, then change the interface, then add tests
├── Subagent A returns: "12 files reference the old function, list follows…" (800 tokens)
└── Subagent B returns: "Test coverage gaps are at X and Y" (400 tokens)

Subagent A's own context (discarded after use)
└── 37 greps, 19 read_file calls, 42000 tokens in total — the main agent saw none of it
```

</details>

### Complete Code

```python
# subagent.py — subagent isolation
import os

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.2-sol")

# The subagent's system prompt: the hard constraint on "output shape" matters most
WORKER_SYSTEM = """You are a read-only research assistant. Work until you can answer the question, then stop.

Reply strictly in this format:
FINDINGS:
- one finding per line, with the source file or command
UNCERTAIN:
- anything you could not confirm

Hard limits:
- at most 400 words in total
- never paste raw file contents
- never ask questions back; put missing information in UNCERTAIN
"""


def run_subagent(task_spec: str, tools: list, tool_executor, max_turns: int = 12) -> str:
    """
    Run a subtask in an independent context and bring only the conclusion back to the main agent.

    Note that messages is a local variable inside the function — that IS the physical
    implementation of "isolation". The main agent's message list is untouched.
    """
    messages = [{"role": "user", "content": task_spec}]   # a brand new context

    for _ in range(max_turns):
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": WORKER_SYSTEM}] + messages,
            tools=tools,
        )
        msg = resp.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            return msg.content   # return only this condensed conclusion

        for call in msg.tool_calls:
            result = tool_executor(call.function.name, call.function.arguments)
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": str(result)}
            )

    return "UNCERTAIN: the subagent hit the turn limit without a definite conclusion"
```

### Which Tasks Belong to a Subagent

| Suitable ✅ | Not suitable ❌ |
|--------|----------|
| "Find every file that references this deprecated function" | "Considering everything we just discussed, should this refund be approved?" |
| "Research the pros and cons of three candidate approaches" | Decisions that need the main agent to reason step by step |
| Clearly bounded subquestions answerable independently | Tasks that must share a lot of conversation state |

The criterion in one sentence: **can this subquestion be answered on its own without disturbing the main agent's step-by-step reasoning?**

### Don't Forget to Suppress "Over-delegation"

Newer models have the opposite problem: **they love opening subagents too much**. The official docs explicitly warn that a model may open a subagent in a case where a plain `grep` would do — slower and more expensive. ([source](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices))

Add a suppression rule to the system prompt:

```text
Subagent usage rules:
- Use a subagent only when the task is parallelizable, needs an isolated context, or belongs to an independent workflow that shares no state.
- For simple tasks, sequential operations, single-file edits, and tasks that need context preserved across steps, do it yourself; do not delegate.
```

---

## 10.7 Going Further: Relaying Across Context Windows

Compaction solves the problem "within one session". But what if the task runs for hours and spans dozens of context windows?

In its long-running Agent practice, Anthropic found that **compaction alone is not enough**: two typical failures appear. ([source](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents))

1. **Biting off more than it can chew**: trying to build the whole app in one go, so when the context runs out the feature is half done and unrecorded, and the next session can only guess.
2. **Mistaking progress for completion**: a later Agent looks around, sees that there is already progress, and declares "task complete".

Their solution has two roles:

| Role | Responsibility |
|------|------|
| **Initializer Agent** | The first session only sets up the environment: generate `init.sh`, create a `progress.txt` log, make an initial git commit |
| **Coding Agent** | Every later session makes **incremental progress** only, and leaves a structured update at the end, keeping the environment in a clean state that is "ready to merge into main" |

The core insight: **let a new Agent quickly figure out where things stand from "the progress file + git history".** That is exactly what a good engineer does every day.

### Implementing It in This Tutorial

```python
# session_bootstrap.py — the opening prompt for every new session
BOOTSTRAP_PROMPT = """You are taking over a project in progress, and this is a brand new context window.

Before you start working, you must do the following in order:
1. Read agent-progress.md to learn the goal, what is done, and what is pending
2. Run git log --oneline -10 to learn the recent changes
3. Run the tests to confirm the environment is currently clean

Working rules:
- Advance exactly ONE to-do item in this session; do not try to finish everything at once
- Before finishing you must: update agent-progress.md, make the tests pass, and create one git commit
- Do not declare the task complete just because it "looks about done"; the to-do list is the source of truth

About context: your context will be compacted automatically when it nears the limit, so you can keep working.
Do not stop early to save tokens; when you approach the limit, write the progress to agent-progress.md first.
"""
```

That last paragraph "about context" is not optional. The official docs specifically warn: **if you do not tell the model its context will be compacted automatically, it may decide on its own to end the task early when approaching the limit.** ([source](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices))

---

## 10.8 Choosing Among the Four Tools

| Tool | What it solves | Cost | When to use |
|------|---------|------|-----------|
| **Tool result clearing** | Stale output taking up space | Nearly zero | **On by default** |
| **Compaction** | The whole conversation nearing the limit | One model call + loss of verbatim detail | Still tight after clearing |
| **Structured notes** | Continuity across sessions and resets | Must maintain the file and read/write tools | Iterative development with clear milestones |
| **Subagent isolation** | Context explosion from exploratory tasks | Coordination complexity, extra calls | Clearly bounded, parallelizable research/search |

The official intuition for choosing:

- **Compaction** suits tasks with lots of back-and-forth, preserving the flow of conversation;
- **Note-taking** suits iterative development with clear milestones;
- **Multi-agent architectures** suit complex research and analysis where parallel exploration pays off.

([source](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents))

### In Passing: Progressive Disclosure

The same idea applies to loading tools and skills. The Agent Skills specification uses tiered loading: at startup only each skill's name and description (about 100 tokens) go into the system prompt; the full `SKILL.md` (recommended under 5000 tokens) is loaded only when a task matches; scripts and reference material are read on demand. ([source](https://github.com/agentskills/agentskills))

This is the same principle as Chapter 9's "don't turn everything into a Tool": **context is a budget, not a warehouse.**

---

## 10.9 Pitfall Records

**Pitfall 1: deleting `role="tool"` messages outright makes the API fail**

The OpenAI format requires a matching tool message for every `tool_call_id`. **Replace the content**; do not delete messages.

**Pitfall 2: a too-vague compaction prompt loses key numbers**

A prompt like "please summarize the conversation" will abstract away version numbers, paths, and IDs. You must **list item by item what to keep**, as in 10.4, and stress that quantitative facts are kept verbatim.

**Pitfall 3: compacting too aggressively, and only twenty steps later finding a key constraint is gone**

Follow the "recall first, precision later" tuning order. A longer summary is better than a lost constraint.

**Pitfall 4: the subagent returns a huge pile of raw text**

You must hard-code the output format and word limit in the subagent's system prompt, and state explicitly "never paste raw file contents". Otherwise isolation was wasted.

**Pitfall 5: the model delegates everything to subagents, making it slower**

Add the suppression rule at the end of 10.6.

**Pitfall 6: a new session's Agent sees progress and declares the job done**

Use the opening prompt from 10.7 and bind the criterion for "done" to the to-do list, not to the model's subjective impression.

---

## 10.10 Hands-On Exercises

### Exercise 1: Add Clearing to the Chapter 5 Agent (Difficulty: Easy)

Wire `clear_stale_tool_results` into Chapter 5's short-term memory management, and compare the token estimates of a 20-round conversation before and after clearing.

### Exercise 2: Tune the Compaction Prompt (Difficulty: Medium)

Prepare a conversation trajectory containing 5 key numbers; compact it with "please summarize the conversation" and with the full prompt from 10.4, and count how many numbers each kept. Then iterate your own version, aiming to keep all of them with a shorter total length.

### Exercise 3: Implement Progress Relaying (Difficulty: Hard)

Use `ProgressNotes` + `BOOTSTRAP_PROMPT` to rework Chapter 7's Plan-and-Solve Agent so that after a **forced process restart midway**, it recovers from `agent-progress.md` and continues the unfinished plan.

Acceptance criteria: after the restart it neither repeats completed steps nor skips unfinished ones.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Call the clearing function before every LLM call; rough-estimate tokens with len(json.dumps(messages)) and compare before/after.
- **Ex2**: Write the 5 numbers as an answer key first, then score both compactions item by item; iterate toward "enumerate what to keep + preserve quantitative facts verbatim".
- **Ex3**: Persist ProgressNotes after each step; on restart read agent-progress.md and inject BOOTSTRAP_PROMPT; the acceptance focus is "no redoing completed steps".

</details>


---

## 10.11 Summary

| Topic | Core content |
|--------|---------|
| **Attention budget** | Context is a workbench, not a hard drive; long inputs thin out attention |
| **Main cause of pollution** | Stale tool results, not user instructions |
| **Clearing** | Lightest; replace content instead of deleting messages; on by default |
| **Compaction** | Rewrite the whole conversation as a summary; maximize recall before precision |
| **Note-taking** | Write in detail, read in brief, persist to a file on disk |
| **Isolation** | The subagent burns tens of thousands of tokens and returns 1–2 thousand |
| **Relaying** | Initializer Agent + progress file + git history |

This chapter in one sentence:

> **Context engineering is not about fitting more in; it is about deciding what does not deserve to stay on the bench.**

---

## Next Chapter Preview

At this point you can build by hand an Agent with tools, memory, planning, and stamina.

So here is the question: **since you now understand it all, why use a framework at all? With so many frameworks in 2026, which one should you pick?**

In **Chapter 11: The 2026 Agent Framework Landscape and How to Choose**, we will:
- See the positioning differences among mainstream frameworks such as LangGraph, OpenAI Agents SDK, Claude Agent SDK, Microsoft Agent Framework, and Google ADK
- Understand how "ecosystem changes" such as the AutoGen archive affect your choice
- Give a way to choose by scenario, instead of memorizing leaderboards

---

> Previous: [Chapter 9: MCP — Plug-and-Play Tools](../09-mcp/README.en-US.md)
>
> Next: [Chapter 11: The 2026 Agent Framework Landscape and How to Choose](../11-frameworks-2026/README.en-US.md)

# Chapter 3: The Core Components of an Agent

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> [简体中文](README.md) | **English** (this page)

---

If you compare an Agent to a person, then:

- **The brain (LLM)** thinks and decides — just like your own brain
- **The hands (Tools)** carry out actions — just like your hands can pick things up, type, and make phone calls
- **Memory** remembers information — just like your brain remembers what happened yesterday
- **Strategy (Planning)** plans the actions — just like you think through the steps before doing something

All four components are indispensable. Without a brain, the Agent cannot think; without hands, the Agent can only "fight on paper"; without memory, the Agent acts as if it has amnesia every time; without strategy, the Agent panics when facing a complex task.

In this chapter we take the four core components apart one by one, so you build a complete picture of Agent architecture.

---

## 3.1 The Brain (LLM): the Agent's Thinking Engine

In Chapter 2 we studied how LLMs work and how to call them. Here is a brief recap.

### What Is an LLM?

The **LLM (Large Language Model)** is the Agent's "brain". It is responsible for:

1. **Understanding user intent** — when the user says "check the weather for me", the LLM understands that this means looking up the weather
2. **Making decisions** — deciding which tool to call and what arguments to pass
3. **Generating answers** — turning tool results into a natural-language reply for the user
4. **Reasoning** — reasoning and judging across multi-step tasks

### Why Is the LLM the Agent's Brain?

You can think of the LLM as a "super smart expert who cannot lift a finger":

![The LLM brain: can and cannot](../assets/fig-04-llm-brain.png)

<details>
<summary>Original ASCII diagram</summary>

```text
┌──────────────────────────────────────────┐
│              LLM (the brain)             │
│                                          │
│   Can do:                                │
│   - Understand natural language  ✓       │
│   - Logical reasoning            ✓       │
│   - Answer knowledge questions  ✓       │
│   - Generate code               ✓       │
│   - Make decisions              ✓       │
│                                          │
│   Cannot do:                             │
│   - Search the web               ✗       │
│   - Execute code                 ✗       │
│   - Read and write files         ✗       │
│   - Call APIs                    ✗       │
│                                          │
└──────────────────────────────────────────┘
```

</details>

The LLM itself is "locked" inside a server: it can only take text in and put text out. It cannot browse the web, run code, or manipulate files. But through the **Function Calling** mechanism, the LLM can "direct" external code to perform those operations.

That is why we need **tools**.

---

## 3.2 Tools: the Agent's Hands

### Why Does an Agent Need Tools?

An LLM's knowledge has a cutoff date, and it cannot fetch information in real time; it cannot execute code, manipulate files, or access databases. If an Agent only has an LLM, it is just an "encyclopedia", not an "assistant".

**Tools turn an Agent from "only talks" into "gets things done".**

For example:

| Without tools | With tools |
|-------------|-------------------|
| "What's the weather in Beijing today?" → "Sorry, I don't know the real-time weather" | "What's the weather in Beijing today?" → calls the weather API → "Beijing is sunny today, 25°C" |
| "Calculate 1234 * 5678 for me" → may get it wrong | "Calculate 1234 * 5678 for me" → calls a calculator → "The result is 7006652" |
| "Check my order status" → "I can't access the database" | "Check my order status" → queries the database → "Your order has shipped" |

### Types of Tools

Agents can use many kinds of tools. Here are the common categories:

![The Agent toolbox](../assets/fig-05-toolbox.png)

<details>
<summary>Original ASCII diagram</summary>

```text
┌───────────────────────────────────────────────────────────────┐
│                     The Agent's toolbox                         │
│                                                                │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌───────────┐  │
│  │ API calls │  │ Run code  │  │ File ops  │  │ Database  │  │
│  │           │  │           │  │           │  │ queries   │  │
│  │ - weather │  │ - Python  │  │ - read /  │  │ - SQL     │  │
│  │ - search  │  │ - JS      │  │   write   │  │ - NoSQL   │  │
│  │ - translate│ │ - Shell   │  │ - mkdir   │  │ - vector  │  │
│  │ - email   │  │           │  │ - CSV     │  │   stores  │  │
│  └───────────┘  └───────────┘  └───────────┘  └───────────┘  │
│                                                                │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐                 │
│  │ Web       │  │ Image     │  │ System    │                 │
│  │ browsing  │  │ processing│  │ operations│                 │
│  │           │  │           │  │           │                 │
│  │ - scraping│  │ - generate│  │ - notify  │                 │
│  │ - forms   │  │ - OCR     │  │ - calendar│                 │
│  │ - summary │  │ - charts  │  │ - send mail│                │
│  └───────────┘  └───────────┘  └───────────┘                 │
│                                                                │
└───────────────────────────────────────────────────────────────┘
```

</details>

### A Brief Introduction to Function Calling

**Function Calling** is the "bridge" between the LLM and your tools. The principle is simple:

```
In plain words:

1. You tell the LLM: "You have these tools available (weather lookup, calculator...),
   and here is how each one is used..."
2. The user asks a question
3. The LLM thinks and says: "For this question I need to call the weather tool
   with city='Beijing'"
4. Your code receives that instruction and actually performs the weather lookup
5. You tell the LLM the result: "Beijing is sunny today, 25°C"
6. The LLM generates the final answer from the result: "Beijing is sunny today
   at 25°C — a good day to go out!"

Key point: the LLM never executes any code itself; it only "tells" your code what to execute.
```

To understand it in code:

```python
"""
A demonstration of the basic Function Calling flow
"""
import os
import json
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

# Step 1: define the tools (tell the LLM what tools are available)
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name, e.g. Beijing, Shanghai",
                    }
                },
                "required": ["city"],
            },
        },
    }
]

# Step 2: the user asks a question
user_question = "What's the weather like in Beijing?"

# Step 3: the LLM decides whether to call a tool
response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-6.2-sol"),
    messages=[
        {"role": "system", "content": "You are an assistant that can look up the weather."},
        {"role": "user", "content": user_question},
    ],
    tools=tools,       # pass in the tool definitions
    tool_choice="auto", # let the LLM decide whether to call one
)

# Step 4: inspect the LLM's decision
message = response.choices[0].message

if message.tool_calls:
    # The LLM wants to call a tool
    tool_call = message.tool_calls[0]
    print(f"LLM wants to call: {tool_call.function.name}")
    print(f"Arguments: {tool_call.function.arguments}")

    # Step 5: your code actually executes the tool
    args = json.loads(tool_call.function.arguments)
    city = args["city"]
    result = f"{city} is sunny today, 25°C"  # simulated result

    # Step 6: return the result to the LLM
    final_response = client.chat.completions.create(
        model=os.getenv("MODEL", "gpt-6.2-sol"),
        messages=[
            {"role": "system", "content": "You are an assistant."},
            {"role": "user", "content": user_question},
            message,  # the earlier message in which the LLM requested the tool call
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            },
        ],
    )
    print(f"Final answer: {final_response.choices[0].message.content}")
else:
    # The LLM answered directly; no tool needed
    print(f"Answer: {message.content}")
```

> **Note**: in Chapter 4 we will hand-write a complete Agent, and practice Function Calling in more depth. For now, just understand the flow "LLM decides → code executes → result returned".

---

## 3.3 Memory: the Agent's Memory

Human memory is divided into short-term and long-term memory, and an Agent is no different.

### Short-Term Memory: the Current Conversation Context

Short-term memory is what the Agent remembers within the **current conversation**. It is implemented by maintaining a **message list**:

```python
# Short-term memory = the message list
messages = [
    {"role": "system", "content": "You are an assistant"},
    {"role": "user", "content": "My name is Ming"},          # the user says their name is Ming
    {"role": "assistant", "content": "Hello, Ming!"},        # the Agent remembers
    {"role": "user", "content": "What is my name?"},         # the user asks for the name
    # The Agent can answer "Your name is Ming" because it "sees" it in the message list
]
```

**Characteristics**:
- Valid only within the current conversation
- Gone once the conversation ends
- Limited by the LLM's context window size (usually thousands to tens of thousands of tokens)

### Long-Term Memory: Knowledge Stored Across Conversations

Long-term memory lets the Agent remember information **across conversations**. If you told the Agent your name yesterday, it still remembers today.

There are many ways to implement long-term memory:

![Ways to implement long-term memory](../assets/fig-06-long-term-memory.png)

<details>
<summary>Original ASCII diagram</summary>

```text
┌──────────────────────────────────────────────────┐
│         Ways to implement long-term memory        │
│                                                   │
│  Simple → complex:                                │
│                                                   │
│  1. File storage (simplest)                       │
│     - Save important information to JSON/TXT      │
│     - Read it at the start of every conversation  │
│                                                   │
│  2. Database storage                              │
│     - SQLite / PostgreSQL                         │
│     - Structured storage, supports complex queries│
│                                                   │
│  3. Vector databases (most powerful)              │
│     - Chroma / Pinecone / Milvus                  │
│     - Supports semantic search                    │
│     - Good for storing large amounts of text      │
│                                                   │
└──────────────────────────────────────────────────┘
```

</details>

> In **Chapter 5** we will specifically learn how to add a memory system to an Agent, including a complete implementation.

---

## 3.4 Planning: the Agent's Strategy

> **Terminology note**: the "planning" in this section and in the rest of the tutorial means **task decomposition and step generation** (splitting a goal into steps and deciding their order).
>
> Planning in RL has a different, specific meaning: **searching for an optimal action sequence inside the model when the environment model (the MDP's transition and reward functions) is known**; representative methods are value iteration, policy iteration, and Monte Carlo tree search (MCTS). Both answer "what to do next", but the former is heuristic decomposition that needs no environment model and guarantees no optimality, while the latter is a formal solution that depends on the model and aims at optimal cumulative return. See [Chapter 1, section 1.4](../01-what-is-agent/README.en-US.md) for the full discussion.

### Task Decomposition

Faced with a complex task, an Agent needs to "think before acting". If the user says "help me plan a trip to Japan", the Agent cannot start operating immediately; it has to plan first:

```
User task: help me plan a trip to Japan

The Agent's plan:
  Step 1: Find out the user's budget and dates
  Step 2: Search for flights
  Step 3: Search for hotels
  Step 4: Plan the day-by-day itinerary
  Step 5: Estimate the total cost
  Step 6: Compile everything into a travel plan document
```

This is **task decomposition** — splitting one big task into several small steps and then executing them one at a time.

### A Brief Introduction to the ReAct Pattern

**ReAct (Reasoning + Acting)** is currently the most popular Agent working pattern. Its core idea is to have the Agent **think while acting**:

![The ReAct loop](../assets/fig-07-react-intro.png)

<details>
<summary>Original ASCII diagram</summary>

```text
The ReAct loop:

         ┌──────────────────────────────────────┐
         │                                      │
         ▼                                      │
    ┌─────────┐    ┌─────────┐    ┌─────────┐   │
    │ Reason  │───→│  Act    │───→│ Observe │──┘
    │         │    │         │    │         │
    └─────────┘    └─────────┘    └─────────┘
         │
         │ if there is enough information
         ▼
    ┌─────────┐
    │ Answer  │
    │         │
    └─────────┘
```

</details>

To understand it with a concrete example:

```
User: Which is better for a weekend trip, Beijing or Shanghai?

Round 1 - Reason: I need the weather in Beijing and Shanghai
Round 1 - Act:    call get_weather("Beijing")
Round 1 - Observe: Beijing is sunny, 35°C

Round 2 - Reason: Beijing is too hot; let me check Shanghai
Round 2 - Act:    call get_weather("Shanghai")
Round 2 - Observe: Shanghai is cloudy, 28°C

Round 3 - Reason: I have the weather for both cities, so I can advise
Round 3 - Answer: Shanghai is better! It is 28°C and cloudy, which is
                  comfortable; Beijing at 35°C is too hot.
```

> In **Chapter 4** we will hand-write a complete ReAct Agent, and in **Chapter 7** we will learn more advanced planning strategies.

---

## 3.5 Agent Architecture at a Glance

Put the four components together and you get a complete Agent architecture:

![Agent architecture overview](../assets/fig-08-agent-architecture.png)

<details>
<summary>Original ASCII diagram</summary>

```text
┌──────────────────────────────────────────────────────────────┐
│                       AI Agent architecture                   │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                     User input                        │   │
│  └──────────────────────┬───────────────────────────────┘   │
│                         │                                    │
│                         ▼                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                   Brain (LLM)                        │   │
│  │                                                       │   │
│  │   understand intent → make a plan → pick tools →      │   │
│  │   generate the answer                                 │   │
│  │                                                       │   │
│  │   Input:  user message + memory context + tool defs   │   │
│  │   Output: natural-language answer / tool-call request │   │
│  └──────┬───────────────────────────────┬───────────────┘   │
│         │                               │                    │
│         ▼                               ▼                    │
│  ┌───────────────┐              ┌───────────────┐           │
│  │   Planning    │              │    Tools      │           │
│  │               │              │               │           │
│  │ - decompose   │              │ - API calls   │           │
│  │ - order steps │              │ - run code    │           │
│  │ - ReAct loop  │              │ - file ops    │           │
│  │ - reflect     │              │ - DB queries  │           │
│  └───────────────┘              └───────┬───────┘           │
│                                          │                    │
│                                          ▼                    │
│                                  ┌───────────────┐           │
│                                  │    Memory     │           │
│                                  │               │           │
│                                  │ - short term  │           │
│                                  │   (context)   │           │
│                                  │ - long term   │           │
│                                  │   (knowledge) │           │
│                                  └───────────────┘           │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

</details>

In one sentence:

> **Agent = LLM (thinking) + Tools (acting) + Memory (remembering) + Planning (strategy)**

These four components work together, letting an Agent understand requests, make plans, use tools, and remember experience like a person — and ultimately complete complex tasks.

---

## 3.6 Which Chapter Covers Which Component

So that you have a clear expectation of the learning path ahead, here is the chapter for each component:

| Component | Core content | Chapters |
|------|---------|---------|
| **Brain (LLM)** | API calls, prompt engineering | Chapter 2 (done) |
| **Tools** | Function Calling, custom tools, tool chains | Chapters 4 + 6 |
| **Memory** | Short-term memory, long-term memory, vector databases | Chapter 5 |
| **Planning** | ReAct, Plan-and-Solve, reflection | Chapters 4 + 7 |

---

## 3.7 Hands-On Exercises

Before moving on, think about a few questions to consolidate this chapter:

### Exercise 1: Identifying Components

Which core components does the Agent use in each of these scenarios?

1. The user says "check tomorrow's weather in Beijing" → the Agent calls a weather API and returns the result
2. The user says "what was that project I mentioned last time?" → the Agent recalls the earlier conversation
3. The user says "write me a market analysis report" → the Agent first searches for data, then analyzes it, then writes the report
4. The user says "save the analysis you just did to a file" → the Agent writes the content to a file

### Exercise 2: Designing a Tool

If you were to add a "send email" tool to an Agent, how would you design its parameters? Try writing them in JSON Schema format.

Tip: sending an email usually needs the recipient address, subject, body, and so on.

### Exercise 3: Planning Practice

Suppose the user says to the Agent: "Plan a 3-day trip to Hangzhou for me, budget 5000 yuan."

List how you think the Agent should decompose this task, and write out its planning steps.

> **Tip**: no code needed — just describe the steps in natural language. Think about which steps need tools and which the LLM can do on its own.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Scenario 1 = brain + tools; 2 = memory; 3 = planning + tools; 4 = tools. Note the brain participates in every scenario.
- **Ex2**: Required: to / subject / body; then consider cc, and whether the send action needs a "user confirmation" gate (Chapter 8).
- **Ex3**: Decompose into gather info → draft itinerary → check budget → output; mark which steps need tools (search, math) and which the LLM can do alone.

</details>


---

## 3.8 Pitfalls: Common Component-Design Misconceptions

**Trap 1: Implementing "memory" as "stuff the entire history into the context"**

The attention budget is finite; the longer the history, the easier key facts get drowned out. Memory needs layers and clearing — see Chapters 5 and 10.

**Trap 2: The more tools, the better**

Every tool definition consumes context; with too many tools the model is more likely to pick the wrong one or pass wrong arguments. Start small and precise, and write good descriptions (Chapter 6).

**Trap 3: Treating planning as a one-shot step**

Plans must be replanned from execution feedback; a fixed plan breaks as soon as the environment changes (Chapter 7).

**Trap 4: Watching only the model, ignoring the harness**

The same model behaves very differently under different harnesses (prompt structure, tool protocol, gating) — see Chapters 8 and 11.

## 3.9 Summary

Starting from the "person" analogy, this chapter covered the four core components of an Agent:

| Component | Analogy | Role | Key technology |
|------|------|------|---------|
| **Brain (LLM)** | A person's brain | Understand, reason, decide, generate | LLM API, prompt engineering |
| **Tools** | A person's hands | Carry out real actions | Function Calling |
| **Memory** | A person's memory | Store and recall information | Message lists, file storage, vector databases |
| **Planning** | A person's strategy | Decompose tasks, decide steps | ReAct, Plan-and-Solve |

Once you understand these four components, you understand the complete Agent architecture. In the chapters that follow, we will go deep into each component and hand-write a complete Agent from scratch.

---

## Next Chapter Preview

You now know the four core components, but reading is not enough — you have to practice.

In **Chapter 4: Writing Your First Agent**, we will:
- Build a complete Agent from zero in pure Python, with no framework
- Implement the full ReAct loop (reason → act → observe)
- Master practical Function Calling
- Make the Agent actually "do things"

This is the most important chapter of the whole tutorial — be sure to follow along hands-on!

---

> Previous: [Chapter 2: LLM Basics](../02-llm-basics/README.en-US.md) | Next: [Chapter 4: Writing Your First Agent](../04-first-agent/README.en-US.md)

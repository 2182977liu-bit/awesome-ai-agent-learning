# Chapter 1: What Is an AI Agent

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> [简体中文](README.md) | **English** (this page)

---

## 1.1 Starting with a Story

Imagine you have a very smart assistant.

You say to it: "Check tomorrow's weather in Beijing for me. If it's going to rain, order an umbrella and have it delivered to my office."

An ordinary chatbot might reply: "Okay, there's moderate rain in Beijing tomorrow, so I suggest bringing an umbrella~" — and then? Nothing. It gave you a paragraph of text, and the rest is still up to you.

But if you have an **AI Agent**, things are different:

1. It first understands your request (check the weather + maybe buy an umbrella)
2. It automatically calls a weather API to look up tomorrow's weather in Beijing
3. It finds that it will indeed rain tomorrow
4. It opens a shopping site, searches for umbrellas, compares prices, and places an order
5. It fills in your office address and completes the payment
6. Finally it tells you: "There's moderate rain in Beijing tomorrow. I've ordered an automatic folding umbrella for you, expected to arrive at your office tomorrow morning."

See the difference? **An ordinary chatbot only "talks", while an AI Agent "does".**

That is the charm of Agents.

---

## 1.2 Defining an Agent

An **AI Agent** is an AI system that can **autonomously perceive its environment, make decisions, call tools, and execute actions**.

In short: Agent = LLM (brain) + tools (hands) + memory (experience) + planning (strategy).

It is no longer just a tool for "chatting", but an intelligent assistant that can **independently complete complex tasks**.

### A Terminology Note: the Agent Here Is Not the Agent in Reinforcement Learning

If you have a reinforcement learning (RL) background, it is worth separating the two first, otherwise the same word will trip you up.

**The Agent in RL**: the decision-making entity in a Markov decision process (MDP). It observes state `s` in an Environment, chooses action `a` according to policy `π(a∣s)`, receives reward `r` from the environment, and aims to maximize cumulative return. This usage has existed in control theory and RL for decades and has nothing to do with whether large models exist.

**The AI Agent in this tutorial**: an agent that uses an LLM as its decision core. It also lives in an "observe → act → feedback" loop, except that observations come from natural language and tool return values, actions are calling tools, writing files, and sending requests, and the policy is given implicitly by the LLM's reasoning process.

In one sentence: **the RL agent is an abstract entity; an LLM Agent is one concrete implementation of that abstract entity.** So the claim that "Agent is a new word that only appeared in 2023" does not hold — the skeleton has been in RL all along; what changed in 2023 is that "the decision core was swapped for an LLM".

The elements of the two correspond roughly (**an analogy, not a strict equivalence**):

| RL / Control Theory | The LLM Agent in This Tutorial |
|---|---|
| Environment | The outside world: APIs, file systems, web pages, users |
| State `s` | Conversation history in the context window + tool return values |
| Action `a` | One tool call / one reply |
| Policy `π(a∣s)` | The LLM's reasoning process that generates the next action from context |
| Reward `r` | Whether the task is done, user feedback, whether tests pass |
| Episode | One task session |
| Planning | Task decomposition + step generation (the meaning differs; see the terminology note in 1.4) |

---

## 1.3 How an Agent Differs from an Ordinary Chatbot

Many people confuse Agents with chatbots like ChatGPT. Both do use large language models, but they are fundamentally different:

| Dimension | Ordinary Chatbot | AI Agent |
|---------|-------------|----------|
| **Core capability** | Can only generate text replies | Can understand, plan, and execute tasks |
| **Tool use** | Cannot use any external tools | Can call APIs, run code, manipulate files, etc. |
| **Autonomy** | You ask one question, it answers one | Can decompose tasks on its own and execute multiple steps |
| **Memory** | Only the short-term memory of the current conversation | Can have long-term memory and remember historical information |
| **Goal** | Answer questions, chat | Complete tasks, solve problems |
| **Example** | "What is photosynthesis?" → gives an explanation | "Make me a PPT about photosynthesis" → automatically searches, organizes, and generates the PPT |

In one sentence: **a chatbot is an "encyclopedia"; an Agent is a "personal assistant".**

---

## 1.4 The Four Core Capabilities of an Agent

A complete AI Agent usually has the following four core capabilities:

![Four core capabilities of an AI Agent](../assets/fig-01-agent-capabilities.png)

<details>
<summary>Original ASCII diagram</summary>

```text
┌──────────────────────────────────────────────────────────┐
│                        AI Agent                          │
│                                                          │
│  Perception → Planning → Action → Memory                 │
│                                                          │
│  - Perception: understand user intent and environment    │
│  - Planning:   work out the strategy and steps           │
│  - Action:     call tools, execute operations            │
│  - Memory:     store and recall historical information   │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

</details>

Let's take them one by one:

### Perception

An Agent needs to "read" what the user wants. This includes understanding natural-language instructions, recognizing image content, parsing structured data, and so on. Perception is the starting point of everything an Agent does.

### Planning

Faced with a complex task, an Agent needs to "think about what to do first and what to do next", just like a person. If you say "help me plan a trip to Japan", the Agent will plan out steps such as: check flights → book hotels → plan the itinerary → estimate the budget.

> **Terminology note**: the "planning" in this tutorial means **task decomposition and plan generation** — the focus is "split the goal into a few steps, and which step comes first".
>
> This is not the same thing as **planning** in RL. RL planning usually means **searching for an optimal action sequence inside a known (or learned) environment model** — once you have the MDP transition function `P(s'∣s,a)` and reward function `R(s,a)`, you solve for the optimal policy with value iteration, policy iteration, MCTS lookahead search, and the like. It depends on an explicit model, pursues optimal cumulative return, and comes with convergence results.
>
> LLM Agent "planning", by contrast, has no explicit environment model; it does heuristic decomposition in the space of natural language and tool actions, with no optimality guarantee and no convergence guarantee. The only thing the two kinds of "planning" share is that both answer "what should I do next".

### Action

Thinking without doing is useless. An Agent needs to be able to actually perform operations: search for information, call APIs, send emails, manipulate files, and so on. The ability to act is what distinguishes an Agent from an ordinary chatbot.

### Memory

A good assistant should "remember" what happened before. Short-term memory helps the Agent keep context within the current conversation; long-term memory lets the Agent accumulate experience across sessions.

---

## 1.5 How Agents Evolved

Agents did not appear out of nowhere; they evolved step by step.

Before the LLM-era timeline, here is the origin that is most often skipped — and that readers with an RL background should skip least:

**1950s–2010s: Agents in Cybernetics and Reinforcement Learning**
The framework of "an agent interacts with an environment, observes states, takes actions, and adjusts its policy from feedback" has been refined over decades in cybernetics and reinforcement learning — MDPs, value iteration, policy gradients, and Q-learning all belong to this lineage. Back then an agent could be a robot, a game AI, or a scheduling system, with no language model at all. This history explains why "agent" is an everyday word in the RL community rather than a 2023 coinage.

Below is the LLM-era timeline. It describes the evolution *after* "the decision core was swapped for a large model", not the birth of the agent concept:

![The evolution of Agents](../assets/fig-02-agent-timeline.png)

<details>
<summary>Original ASCII diagram</summary>

```text
Before 2022        Late 2022          Early 2023         Mid 2023
    │                  │                  │                  │
    ▼                  ▼                  ▼                  ▼
┌─────────┐     ┌───────────┐     ┌───────────┐     ┌───────────┐
│ Rule    │     │ ChatGPT   │     │ AutoGPT   │     │ LangChain │
│ engines │     │ ignites   │     │ BabyAGI   │     │ CrewAI    │
│         │     │ LLMs      │     │ Year One  │     │ mature    │
└─────────┘     └───────────┘     └───────────┘     └───────────┘
                                                                │
                                                                ▼
                                                            2024
                                                    ┌───────────┐
                                                    │ Multi-agent│
                                                    │ boom       │
                                                    └───────────┘
                                                                │
                                                                ▼
                                                            2025
                                                    ┌───────────┐
                                                    │ Agents in │
                                                    │ production│
                                                    └───────────┘
```

</details>

### Each Stage in Detail

**Before 2022: the rule-engine era**
Early "intelligent assistants" were all rule-based. Developers pre-wrote rules like "if the user says X, reply Y". This approach is rigid and brittle: rephrase something slightly and it no longer recognizes it.

**Late 2022: ChatGPT ignites LLMs**
OpenAI released ChatGPT, and the capability of large language models (LLMs) stunned the world. For the first time, people saw AI understand and generate human language so naturally. But ChatGPT at that point was still just a chatbot.

**Early 2023: AutoGPT/BabyAGI open the first year of Agents**
Some developers started asking: can we let an LLM use tools and complete complex tasks autonomously? AutoGPT, BabyAGI, and similar projects appeared, and the Agent concept entered the public eye.

**Mid 2023: LangChain/CrewAI frameworks mature**
To make it easier for developers to build Agents, all kinds of frameworks emerged. LangChain became the most popular Agent development framework, while CrewAI made multi-agent collaboration simple.

**2024: multi-agent collaboration and the Agent ecosystem boom**
Agents were no longer lone wolves. Multiple Agents could form teams and divide labor to finish complex projects. Meanwhile, Agent platforms and applications sprang up everywhere.

**2025: Agents enter production**
Agents moved from experiments to real applications. More and more companies began deploying Agents in production for customer service, data analysis, code development, and other scenarios. Agents were turning from "toys" into "tools".

### 2025–2026 Addendum: from "Everyone Writes Their Own" to "Standards Exist"

> This section was added in the 2026-11 update. The facts come from official protocol announcements and specifications; see [SOURCES.md](../../SOURCES.en-US.md) for sources.

If the keyword of 2023–2025 was "capability", the keyword from late 2025 into 2026 is **"standards" and "reliability"**.

![From ad-hoc to standards](../assets/fig-03-standards-timeline.png)

<details>
<summary>Original ASCII diagram</summary>

```text
2024.11        2025.10-12          2026.04           2026.07-08        2026.11
    │               │                  │                  │                │
    ▼               ▼                  ▼                  ▼                ▼
┌────────┐   ┌─────────────┐   ┌─────────────┐   ┌──────────────┐  ┌──────────┐
│ MCP    │   │ Agent Skills│   │ A2A 1 year  │   │ MCP 2026-07-28│  │ Ecosystem│
│ ships  │   │ open standard│  │ 150+ orgs   │   │ goes stateless│  │ converges│
│        │   │ MCP → AAIF  │   │             │   │ A2A → AAIF   │  │          │
└────────┘   └─────────────┘   └─────────────┘   └──────────────┘  └──────────┘
```

</details>

**November 2024: MCP is released**
Anthropic proposed the Model Context Protocol, trying to define one unified interface for "how an Agent connects to tools". Before that, every external system you connected required another round of glue code.

**October–December 2025: capabilities get packaged as standards**
Agent Skills first landed inside Claude products, then were published as a cross-vendor open standard — a folder containing a `SKILL.md` is enough to teach an Agent a specialized skill. In December of the same year, **MCP was donated to the newly formed Agentic AI Foundation (AAIF) under the Linux Foundation**, so it no longer belongs to any single company. ([source](https://blog.modelcontextprotocol.io/))

**April 2026: A2A turns one, 150+ organizations**
The A2A protocol — initiated by Google and later donated to the Linux Foundation — grew from 50-odd supporting organizations to more than 150, with SDKs covering five languages. It solves the half that MCP does not cover: **how Agents from different vendors, opaque to each other, collaborate**. ([source](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year))

**July–August 2026: the protocols mature**
MCP published the `2026-07-28` specification, making the protocol core **stateless** — the biggest revision since its birth. The goal is practical: let MCP Servers scale up and down like ordinary HTTP services. ([source](https://blog.modelcontextprotocol.io/posts/2026-07-28/)) In August, A2A also joined AAIF, becoming a sibling project of MCP. ([source](https://agent2agent.info/blog/a2a-joins-aaif/))

**2026: the ecosystem converges, engineering topics take the stage**
Microsoft merged AutoGen and Semantic Kernel into the Microsoft Agent Framework, and the AutoGen repository was archived. Meanwhile, the center of community discussion shifted from "how to write prompts" to **context engineering** (how to keep an Agent on track over long work) and **evaluation** (how to prove it actually got better).

This history gives you two judgments:

1. **Protocols outlive frameworks.** Make your tools MCP and your collaboration interface A2A, and those assets don't need rewriting when you switch frameworks. See [Chapter 9](../09-mcp/README.en-US.md) and [Chapter 12](../12-multi-agent-a2a/README.en-US.md).
2. **Working once is not the same as being shippable.** The most important engineering insight of 2026 is that the reliability metric (pass^k) matters far more than single-run success rate. See [Chapter 13](../13-agent-evals/README.en-US.md).

---

## 1.6 A Quick Reference to the Hot Agent Terms of 2026

> Added in December 2026. When you are just starting out, you will run into these words again and again in articles, launch events, and job descriptions. Each term gets one sentence here, plus a pointer to the chapter that covers it in depth; just get familiar with them — no memorizing needed. Details of each term follow the official sources and hands-on checks in the later chapters.

**Protocols and standards**

- **MCP (Model Context Protocol)**: a common interface for how an Agent connects to tools and data; the 2026-07-28 specification turned the protocol core stateless. → [Chapter 9](../09-mcp/README.en-US.md)
- **A2A (Agent2Agent)**: lets Agents from different vendors, opaque to each other, delegate tasks; each publishes an **Agent Card** describing its capabilities and endpoint. → [Chapter 12](../12-multi-agent-a2a/README.en-US.md)
- **Agent Skills**: a folder containing `SKILL.md` is one skill, loaded only when the Agent needs it. → [Chapter 8](../08-agent-behavior-engineering/README.en-US.md), [Chapter 11](../11-frameworks-2026/README.en-US.md), [Chapter 19](../19-skills-practice/README.en-US.md)
- **AGENTS.md**: an instructions file kept in a code repository for coding Agents, covering build commands, coding conventions, and the like.
- **A2UI / AG-UI**: the former has the Agent emit declarative UI component descriptions (instead of executing arbitrary code); the latter streams Agent events to the frontend. → Chapter 12, section 12.10

**Architecture and paradigms**

- **Workflow vs Agent**: if the path is fixed in advance it is a workflow; if the model decides the next step itself it is an Agent. → Section 1.3
- **ReAct**: the classic loop that alternates reasoning (Reason) and acting (Act). → [Chapter 4](../04-first-agent/README.en-US.md)
- **Plan-and-Execute / Reflection**: make a plan first and then execute it; and check and correct your own work afterwards. → [Chapter 7](../07-agent-planning/README.en-US.md)
- **Multi-Agent**: several Agents dividing work and collaborating, in four common patterns — supervisor–worker, pipeline, debate, and peer delegation. → [Chapter 12](../12-multi-agent-a2a/README.en-US.md)
- **Agent Harness**: the ready-made "execution shell" around the model, with planning, context management, and subagent orchestration built in. → [Chapter 11](../11-frameworks-2026/README.en-US.md)
- **Deep Research Agent**: searches, reads, and synthesizes over many rounds into a long report with citations.
- **Context Rot**: the longer the context gets, the more likely the model is to miss or confuse information in it — exactly the problem context engineering addresses. → [Chapter 10](../10-context-engineering/README.en-US.md)
- **Vibe Coding / Spec-driven Development**: the former means describing intent in natural language and letting AI write and revise the code; the latter means writing the specification clearly first and having AI implement it.

**Context and memory**

- **Context Engineering**: managing "what the model can see at each step", including clearing old tool results, compaction, structured note-taking, subagent isolation, and relaying across context windows. → [Chapter 10](../10-context-engineering/README.en-US.md)
- **Prompt Caching**: model providers reuse computation for repeated input prefixes, cutting latency and cost.
- **Short-term / long-term memory**: context within a conversation vs. experience and preferences kept across sessions. → [Chapter 5](../05-agent-memory/README.en-US.md)
- **Agentic RAG / GraphRAG**: RAG where the Agent decides what to search and retrieves over multiple rounds; and RAG that organizes retrieval with a knowledge graph. → [Chapter 16](../16-rag-agent/README.en-US.md)
- **Memory frameworks**: open-source projects focused on storing and retrieving long-term memory, such as Mem0 and Letta. → [Chapter 11](../11-frameworks-2026/README.en-US.md)

**Tools and execution**

- **Function Calling / Tool Use**: the model "names" a function or tool and calls it in an agreed format. → [Chapter 6](../06-agent-tools/README.en-US.md)
- **Computer Use / Browser Use**: letting an Agent look at the screen, move the mouse, and drive a browser like a person.
- **Code Interpreter / Sandbox**: running Agent-generated code in an isolated environment.
- **Human-in-the-loop (HITL)**: pausing at key steps to wait for human approval before continuing; in LangGraph this is implemented with `interrupt`. → [Chapter 14](../14-langgraph/README.en-US.md)

**Evaluation and observability**

- **pass@k and pass^k**: at least one success in k tries vs. all k succeeding — the first measures the capability ceiling, the second measures reliability. → [Chapter 13](../13-agent-evals/README.en-US.md)
- **Trajectory evaluation**: checks not only the final answer but whether every step the Agent took was compliant.
- **LLM-as-Judge**: having another large model grade results against a rubric.
- **Trace / Span and OpenTelemetry GenAI semantic conventions**: recording the full call chain of a run and standardizing field names. → [Chapter 13](../13-agent-evals/README.en-US.md)
- **Guardrails**: mechanisms that filter, restrict, and block inputs and outputs.
- **Benchmarks**: public multi-turn tool-calling benchmarks such as τ²-bench. → [Chapter 13](../13-agent-evals/README.en-US.md)

**Frameworks**

- **LangGraph**: orchestrating Agent flows as a graph, with state persistence and human-in-the-loop support. → [Chapter 14](../14-langgraph/README.en-US.md)
- **Dify**: a low-code Agent / workflow platform. → [Chapter 15](../15-dify/README.en-US.md)
- Other common frameworks include CrewAI, AutoGen (archived), OpenAI Agents SDK, Claude Agent SDK, Google ADK, Pydantic AI, smolagents, Strands, Mastra, and more; see the comparison in [Chapter 11](../11-frameworks-2026/README.en-US.md).

**A few easily confused terms**

- **AI Agent**: a system that decides its own next step toward a goal and can call tools.
- **Agentic AI**: the umbrella term for this whole class of AI technology that can plan and act.
- **Autonomous Agent**: an Agent dialed to higher autonomy, able to run for longer stretches without human approval.
- **Agentic Commerce**: having Agents handle price comparison, ordering, and payment on behalf of users; related payment protocols (such as Google's AP2) are still evolving.

---

## 1.7 Where Agents Are Used

After all this theory, what can an Agent actually do? Here are some real use cases:

### 1. Customer-Service Agents
Not just answering FAQs, but genuinely solving user problems: checking order status, processing refunds, changing shipping addresses — all done automatically.

### 2. Code-Development Agents
You describe the requirement; the Agent writes the code, runs the tests, and fixes the bugs. Products like GitHub Copilot Workspace and Devin are examples.

### 3. Data-Analysis Agents
You upload a sales spreadsheet; the Agent analyzes trends, generates charts, and writes the report. You don't need to know Python or Excel.

### 4. Research-Assistant Agents
You give a research topic; the Agent searches papers, reads the literature, summarizes it, and produces a review. It greatly accelerates research work.

### 5. Personal-Productivity Agents
Manages your calendar, replies to email, organizes notes, and reminds you of to-dos — like a real private secretary.

### 6. Content-Creation Agents
Writes articles, generates illustrations, formats and publishes, all according to your requirements. A productivity weapon for independent creators.

### 7. Ops-Monitoring Agents
Monitors server status 24/7, automatically investigates anomalies, raises alerts, and even fixes them. A good helper for ops engineers.

### 8. Education-Tutoring Agents
Generates questions, grades homework, explains mistakes, and makes study plans based on each student's level. An AI teacher that teaches to the individual.

---

## 1.8 Hands-On Exercises

Before writing any code, think about a few questions:

1. **In your work or life, which repetitive tasks could you hand over to an Agent?** Try listing three.
2. **If you were to build an Agent, what would you most want it to do for you?** Think about which capabilities it would need.
3. **What do you think today's AI Agents still lack?** Keep these questions in mind as you continue — maybe you will be the one to solve them.

> **Tip**: don't rush to write perfect answers. These thoughts will help you better understand Agent design in the chapters that follow.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Q1**: Start from tasks whose inputs/outputs are describable but whose middle needs judgment, e.g. weekly-report rollups or ticket triage; use the Workflow-vs-Agent test in 1.6 to decide whether an Agent is really needed.
- **Q2**: Write capabilities as a tool list: which external systems to read, which to write, and where human confirmation is required (Chapters 6 and 8).
- **Q3**: Think along three lines: stability (pass^k, Chapter 13), cost (attention budget, Chapter 10), and trustworthiness (citation audit, Chapter 17).

</details>


---

## 1.9 Pitfalls: Common Conceptual Traps

**Trap 1: Calling an "API-calling chatbot" an Agent**

The test is not how many APIs it touches, but whether it runs an autonomous perceive → decide → act → observe loop. An LLM node embedded in a fixed pipeline is a Workflow (see the 1.6 quick reference), not an Agent.

**Trap 2: Reading LLM-Agent articles with reinforcement-learning terminology**

"Agent" and "planning" mean different things in RL (see the distinctions in 1.2 / 1.4). Check the context before importing RL conclusions such as "planning guarantees optimality".

**Trap 3: Assuming more autonomy is always better**

Production systems often deliberately reduce autonomy: gating (Chapter 8) and human confirmation (HITL in Chapter 13). Autonomy is a trade-off, not the goal itself.

**Trap 4: Judging an Agent by a single demo**

One success says nothing about stability. The probability of succeeding across repeated runs (pass^k) is what should gate a launch — see Chapter 13.

## 1.10 Summary

In this chapter we learned:

- **What an AI Agent is**: an AI system that can autonomously perceive its environment, make decisions, call tools, and execute actions
- **How it differs from the RL Agent**: the RL agent is the abstract decision entity in an MDP; an LLM Agent is one concrete implementation of it; what changed in 2023 was the decision core, not the concept itself
- **Agent vs chatbot**: a chatbot only "talks", an Agent "does"
- **Four core capabilities**: perception, planning, action, memory
- **Evolution**: from rule engines to LLMs, from working alone to multi-agent collaboration
- **Hot terms of 2026**: one-sentence explanations and chapter pointers for MCP, A2A, Agent Skills, context engineering, ReAct, multi-agent, pass^k, and more (see the quick reference in section 1.6)
- **Use cases**: customer service, development, analysis, research, productivity, creation, ops, education

---

## Next Chapter Preview

Now you know what an Agent is, but how does the Agent's "brain" — the large language model (LLM) — actually work?

In **Chapter 2: LLM Basics**, we will:
- Learn what an LLM is and what it can do
- Learn to call an LLM API (with complete runnable code)
- Master the basic techniques of prompt engineering

This is the first step of building an Agent, and the most important one. Let's keep going!

---

> Previous: [Table of Contents](../../README.en-US.md) | Next: [Chapter 2: LLM Basics](../02-llm-basics/README.en-US.md)

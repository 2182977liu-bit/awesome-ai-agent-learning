# Chapter 5: Giving Agents Memory

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> [简体中文](README.md) | **English** (this page)

---

<details>
<summary>📑 Table of contents (click to expand)</summary>

- [5.1 Why Memory Is Needed](#51-why-memory-is-needed)
- [5.2 Short-Term Memory](#52-short-term-memory)
- [5.3 Long-Term Memory](#53-long-term-memory)
- [5.4 Complete Code: an Agent with Memory](#54-complete-code-an-agent-with-memory)
- [5.5 Running Demo](#55-running-demo)
- [5.6 Pitfall Records](#56-pitfall-records)
- [5.7 Hands-On Exercises](#57-hands-on-exercises)
- [5.8 Summary](#58-summary)
- [Next Chapter Preview](#next-chapter-preview)

</details>

## 5.1 Why Memory Is Needed

In Chapter 4 we hand-wrote a ReAct Agent. It is cool, but it has a fatal flaw — **it has no memory**.

Look at this conversation:

```
You: Hello, my name is Ming and I am a Python developer.

Agent: Hello Ming! Nice to meet you — Python is a great language.

You: What is my name?

Agent: Sorry, I don't know your name.
```

See the problem? The Agent just said "Hello Ming" and forgot it a second later. That is because our Agent only passes the current message to the LLM each time, without sending the earlier conversation history along.

Here is another scenario:

```
# First conversation (Monday)
You: Check the weather in Beijing for me.

Agent: Beijing is sunny today, 25°C.

# Second conversation (Wednesday)
You: Has the Beijing weather you checked last time changed?

Agent: Sorry, I have no record of the earlier query.
```

This is an Agent without memory — every conversation feels like "meeting for the first time".

**An Agent with memory should behave like this:**

```
You: Hello, my name is Ming and I am a Python developer.

Agent: Hello Ming! Nice to meet you — Python is a great language.

You: What is my name?

Agent: Your name is Ming, and you are a Python developer.

You: Based on my job, recommend a tech stack that suits me.

Agent: Since you are a Python developer, I recommend learning the following stack: ...
```

In this chapter we solve this problem by adding **short-term memory** and **long-term memory** to the Agent.

---

## 5.2 Short-Term Memory

### What Is Short-Term Memory?

Short-term memory is **the message history of the current conversation**. The principle is simple: every time you call the LLM, send the earlier messages along with it.

```
Without short-term memory:
  the LLM only sees the current message → it has no idea what was discussed before

With short-term memory:
  the LLM sees the full conversation history → it knows what was discussed before
```

### Managing the Message List

The core of short-term memory is maintaining a `messages` list:

```python
# Short-term memory = an ever-growing message list
messages = [
    {"role": "system", "content": "You are an assistant"},
    {"role": "user", "content": "My name is Ming"},
    {"role": "assistant", "content": "Hello Ming!"},
    {"role": "user", "content": "What is my name?"},
    # The LLM can see all the messages above, so it can answer "Your name is Ming"
]
```

On every turn:
1. The user sends a new message → append it to `messages`
2. Call the LLM (passing the complete `messages`)
3. The LLM replies → append the reply to `messages`
4. If a tool was called → append the tool message to `messages` as well

### The Context Window Limit

The amount of text an LLM can process is limited; this limit is called the **context window**:

| Model | Context window | Roughly how much text |
|------|-----------|--------------|
| GPT-6.2 Sol | 1.05M tokens | ~800k characters |
| Claude Sonnet 5.5 | 1M tokens | ~750k characters |
| DeepSeek-V4.1-Flash | 1M tokens | ~750k characters |
| GLM-5.4 | 1M tokens | ~750k characters |

> Model names and context windows come from each vendor's official documentation (checked 2026-12-17; sources in [SOURCES.en-US.md](../../SOURCES.en-US.md)). Character counts are a rough estimate at about 0.75 characters per token, just to give a sense of scale.

That looks large, but with long conversations or tools that return a lot of data, it runs out quickly. When the messages exceed the context window, the LLM either errors out or truncates the input.

**Solution**: when the message list gets too long, keep only the most recent messages and drop the oldest ones. This is called a **sliding window**.

```python
def trim_messages(messages: list, max_messages: int = 20) -> list:
    """
    Keep the message list within the given length.
    Always keep the system message (the first one).
    """
    if len(messages) <= max_messages:
        return messages
    # Keep the system message + the most recent max_messages-1 messages
    return [messages[0]] + messages[-(max_messages - 1):]
```

### Complete Code Example

Now let's add short-term memory on top of the Chapter 4 ReAct Agent:

```python
# agent_with_short_memory.py
"""
A ReAct Agent with short-term memory
Adds message-history management on top of Chapter 4
"""
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ==================== Tool definitions ====================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name"},
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "A mathematical expression"},
                },
                "required": ["expression"],
            },
        },
    },
]

# ==================== Tool implementations ====================
def get_weather(city: str) -> str:
    """Get the weather (mock data)"""
    data = {
        "Beijing": {"temperature": 35, "weather": "sunny", "humidity": 40},
        "Shanghai": {"temperature": 28, "weather": "cloudy", "humidity": 65},
        "Guangzhou": {"temperature": 32, "weather": "showers", "humidity": 80},
    }
    result = data.get(city, {"temperature": 25, "weather": "unknown", "humidity": 50})
    return json.dumps(result, ensure_ascii=False)


def calculate(expression: str) -> str:
    """Safely evaluate a mathematical expression"""
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": "disallowed characters"})
        return json.dumps({"result": eval(expression)})
    except Exception as e:
        return json.dumps({"error": str(e)})


TOOL_MAP = {"get_weather": get_weather, "calculate": calculate}

# ==================== Memory management ====================
class ConversationMemory:
    """
    Conversation memory manager
    Maintains the message list and handles the context window limit
    """

    def __init__(self, system_prompt: str, max_messages: int = 30):
        """
        Initialize the memory

        Arguments:
            system_prompt: the system prompt
            max_messages: the maximum number of messages (to stay inside the context window)
        """
        self.messages = [{"role": "system", "content": system_prompt}]
        self.max_messages = max_messages

    def add_user_message(self, content: str):
        """Add a user message"""
        self.messages.append({"role": "user", "content": content})
        self._trim()

    def add_assistant_message(self, content: str):
        """Add an assistant message"""
        self.messages.append({"role": "assistant", "content": content})
        self._trim()

    def add_tool_message(self, tool_call_id: str, content: str):
        """Add a tool result message"""
        self.messages.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": content,
        })
        self._trim()

    def add_assistant_tool_calls(self, message):
        """
        Add an assistant message that contains tool_calls
        (the whole message object must be stored, because it carries the tool_call_id)
        """
        self.messages.append(message)
        self._trim()

    def get_messages(self) -> list:
        """Get all current messages"""
        return self.messages

    def _trim(self):
        """Trim the message list: keep the system message + the most recent messages"""
        if len(self.messages) > self.max_messages:
            self.messages = [self.messages[0]] + self.messages[-(self.max_messages - 1):]

    def clear(self):
        """Clear the conversation history (keeping the system message)"""
        self.messages = [self.messages[0]]


# ==================== The Agent core ====================
SYSTEM_PROMPT = (
    "You are a smart assistant that can look up the weather and do math.\n"
    "Choose tools sensibly based on the user's question and solve the problem step by step.\n"
    "Once you have enough information, give the final answer in natural language.\n"
    "Important: remember the personal information the user mentions during the conversation."
)


def run_agent(memory: ConversationMemory, max_rounds: int = 5) -> str:
    """
    Run the Agent (memory version)

    Arguments:
        memory: the conversation memory manager
        max_rounds: the maximum number of rounds
    """
    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=memory.get_messages(),
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        # Case 1: the LLM called no tool → the task is done
        if not msg.tool_calls:
            memory.add_assistant_message(msg.content)
            return msg.content

        # Case 2: the LLM wants to call tools
        memory.add_assistant_tool_calls(msg)

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [tool call] {name}({args})")

            result = TOOL_MAP[name](**args)
            print(f"  [tool result] {result}")

            memory.add_tool_message(tc.id, result)

    return "The Agent reached the maximum number of rounds and could not finish the task."


# ==================== Interactive entry point ====================
if __name__ == "__main__":
    memory = ConversationMemory(SYSTEM_PROMPT)
    print("Agent started (with short-term memory)! Type 'quit' to exit, 'clear' to wipe memory\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if user_input.lower() == "clear":
            memory.clear()
            print("Memory cleared!\n")
            continue
        if not user_input:
            continue

        memory.add_user_message(user_input)
        print()
        answer = run_agent(memory)
        print(f"\nAgent: {answer}\n")
```

### Running Demo

```bash
python agent_with_short_memory.py
```

```
Agent started (with short-term memory)! Type 'quit' to exit, 'clear' to wipe memory

You: Hello, my name is Ming and I am a Python developer.

Agent: Hello Ming! Nice to meet you. As a Python developer, you must be passionate about programming. How can I help you?

You: What is my name? What do I do?

Agent: Your name is Ming, and you are a Python developer.

You: What's the weather like in Beijing?

  [tool call] get_weather({'city': 'Beijing'})
  [tool result] {"temperature": 35, "weather": "sunny", "humidity": 40}

Agent: Beijing is sunny today, 35°C with 40% humidity. It is quite hot, Ming — remember sunscreen and stay hydrated!

You: Which city's weather did you just check?

Agent: I just checked the weather in Beijing.

You: quit
Goodbye!
```

Notice the last two questions — the Agent answers both correctly, because it has the complete conversation memory.

---

## 5.3 Long-Term Memory

### Why Is Long-Term Memory Needed?

Short-term memory only lives within the current conversation. Once you close the program and restart it, the whole conversation is gone.

But often we want the Agent to **remember information across sessions**:

- The user's personal information (name, job, preferences)
- Topics discussed earlier
- The user's past requests

That is what long-term memory is for.

### Simple File Storage

The simplest way to implement long-term memory is a file. At the end of each conversation, save the important information to a file; at the start of the next conversation, read it back.

```python
# long_memory_file.py
"""
File-based long-term memory
Stores the user's personal information in a JSON file
"""
import os
import json

MEMORY_FILE = "user_memory.json"


class LongTermMemory:
    """
    File-based long-term memory
    Uses a JSON file to store the user's personal information and preferences
    """

    def __init__(self, filepath: str = MEMORY_FILE):
        self.filepath = filepath
        self.data = self._load()

    def _load(self) -> dict:
        """Load the memory from the file"""
        if os.path.exists(self.filepath):
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"user_info": {}, "preferences": {}, "history": []}

    def _save(self):
        """Save the memory to the file"""
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def save_user_info(self, key: str, value: str):
        """Save a piece of user information"""
        self.data["user_info"][key] = value
        self._save()

    def get_user_info(self, key: str) -> str | None:
        """Get a piece of user information"""
        return self.data["user_info"].get(key)

    def get_all_user_info(self) -> str:
        """Get all user information (to be appended to the system prompt)"""
        if not self.data["user_info"]:
            return ""
        info_lines = [f"- {k}: {v}" for k, v in self.data["user_info"].items()]
        return "Known user information:\n" + "\n".join(info_lines)

    def add_history(self, content: str):
        """Add a history entry"""
        self.data["history"].append(content)
        # Keep only the most recent 50 entries
        self.data["history"] = self.data["history"][-50:]
        self._save()
```

### A Brief Introduction to Vector Databases

When you need to store a large amount of text (say hundreds of articles or thousands of conversation records), simple file storage is no longer enough. That is where a **vector database** comes in.

**What is a vector database?**

```
Traditional database: exact matching
  Query "weather" → only finds records containing the word "weather"

Vector database: semantic matching
  Query "weather" → also finds semantically related records such as
  "it's sunny today", "it's raining outside", "the temperature is 35°C"
```

The principle is simple:
1. Convert the text into a string of numbers (a vector) using an embedding model
2. Store the vector in the database
3. At query time, convert the query text into a vector too, then find the "closest" vectors in the database

![From text to vectors](../assets/fig-23-embedding.png)

<details>
<summary>Original ASCII diagram</summary>

```text
Text → embedding model → [0.12, -0.34, 0.56, ...]  ← this is the vector
                              │
                              ▼
                        Vector database
                        (storage and retrieval)
```

</details>

Common vector databases:
- **Chroma**: lightweight, good for learning and small projects
- **FAISS**: open-sourced by Facebook, fast
- **Pinecone**: a managed cloud service, no self-hosting needed
- **Milvus**: open-source, Chinese, feature-rich

> **Note**: vector databases are a big topic; we will study them in depth in Chapter 11 (the RAG knowledge-base Agent). For now, knowing the concept is enough.

### Complete Code Example

Now let's implement an Agent with long-term memory using file storage:

```python
# agent_with_long_memory.py
"""
A ReAct Agent with long-term memory
Uses file storage for user information that persists across sessions
"""
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ==================== Long-term memory ====================
MEMORY_FILE = "user_memory.json"


class LongTermMemory:
    """File-based long-term memory"""

    def __init__(self, filepath: str = MEMORY_FILE):
        self.filepath = filepath
        self.data = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.filepath):
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"user_info": {}, "history": []}

    def _save(self):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def save_info(self, key: str, value: str):
        self.data["user_info"][key] = value
        self._save()

    def get_context(self) -> str:
        """Get the long-term memory context (appended to the system prompt)"""
        if not self.data["user_info"]:
            return ""
        lines = [f"- {k}: {v}" for k, v in self.data["user_info"].items()]
        return "\n\nWhat you already know about the user:\n" + "\n".join(lines)


# ==================== Tool definitions ====================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name"},
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_user_info",
            "description": "Save the user's personal information to long-term memory",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "Information category, e.g. name, job, city"},
                    "value": {"type": "string", "description": "The information itself"},
                },
                "required": ["key", "value"],
            },
        },
    },
]


def get_weather(city: str) -> str:
    data = {
        "Beijing": {"temperature": 35, "weather": "sunny", "humidity": 40},
        "Shanghai": {"temperature": 28, "weather": "cloudy", "humidity": 65},
        "Guangzhou": {"temperature": 32, "weather": "showers", "humidity": 80},
    }
    result = data.get(city, {"temperature": 25, "weather": "unknown", "humidity": 50})
    return json.dumps(result, ensure_ascii=False)


def save_user_info(key: str, value: str) -> str:
    """Save user information to long-term memory"""
    long_memory.save_info(key, value)
    return f"Saved: {key} = {value}"


TOOL_MAP = {
    "get_weather": get_weather,
    "save_user_info": save_user_info,
}

# The global long-term memory instance
long_memory = LongTermMemory()

# ==================== The Agent core ====================
def build_system_prompt() -> str:
    """Build the system prompt (including the long-term memory context)"""
    base = (
        "You are a smart assistant that can look up the weather.\n"
        "When the user tells you something about themselves (name, job, likes, etc.), "
        "proactively use the save_user_info tool to store it.\n"
        "Use what you already know to give personalized replies."
    )
    memory_context = long_memory.get_context()
    return base + memory_context


def run_agent(messages: list, max_rounds: int = 5) -> str:
    """Run the Agent"""
    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            messages.append({"role": "assistant", "content": msg.content})
            return msg.content

        messages.append(msg)

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [tool call] {name}({args})")

            result = TOOL_MAP[name](**args)
            print(f"  [tool result] {result}")

            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "The Agent reached the maximum number of rounds."


# ==================== Interactive entry point ====================
if __name__ == "__main__":
    print("Agent started (with long-term memory)! Type 'quit' to exit\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not user_input:
            continue

        messages = [
            {"role": "system", "content": build_system_prompt()},
            {"role": "user", "content": user_input},
        ]

        print()
        answer = run_agent(messages)
        print(f"\nAgent: {answer}\n")
```

---

## 5.4 Complete Code: an Agent with Memory

Now let's combine short-term and long-term memory into a complete "Agent with memory":

```python
# full_memory_agent.py
"""
A complete Agent with memory — short-term memory + long-term memory
Authors: Qingsong & Sangye
"""
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ==================== Long-term memory (file storage) ====================
MEMORY_FILE = "user_memory.json"


class LongTermMemory:
    """File-based long-term memory management"""

    def __init__(self, filepath: str = MEMORY_FILE):
        self.filepath = filepath
        self.data = self._load()

    def _load(self) -> dict:
        if os.path.exists(self.filepath):
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"user_info": {}}

    def _save(self):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def save_info(self, key: str, value: str):
        self.data["user_info"][key] = value
        self._save()

    def get_context(self) -> str:
        if not self.data["user_info"]:
            return ""
        lines = [f"- {k}: {v}" for k, v in self.data["user_info"].items()]
        return "\n\nWhat you already know about the user (from long-term memory):\n" + "\n".join(lines)


# ==================== Short-term memory (message list) ====================
class ShortTermMemory:
    """Short-term conversation memory management"""

    def __init__(self, system_prompt: str, max_messages: int = 30):
        self.messages = [{"role": "system", "content": system_prompt}]
        self.max_messages = max_messages

    def add(self, message: dict):
        self.messages.append(message)
        self._trim()

    def get(self) -> list:
        return self.messages

    def clear(self):
        self.messages = [self.messages[0]]

    def _trim(self):
        if len(self.messages) > self.max_messages:
            self.messages = [self.messages[0]] + self.messages[-(self.max_messages - 1):]


# ==================== Tools ====================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "City name"},
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "A mathematical expression"},
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_user_info",
            "description": "Save the user's personal information to long-term memory",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "Information category, e.g. name, job, city"},
                    "value": {"type": "string", "description": "The information itself"},
                },
                "required": ["key", "value"],
            },
        },
    },
]


def get_weather(city: str) -> str:
    data = {
        "Beijing": {"temperature": 35, "weather": "sunny", "humidity": 40},
        "Shanghai": {"temperature": 28, "weather": "cloudy", "humidity": 65},
        "Guangzhou": {"temperature": 32, "weather": "showers", "humidity": 80},
    }
    result = data.get(city, {"temperature": 25, "weather": "unknown", "humidity": 50})
    return json.dumps(result, ensure_ascii=False)


def calculate(expression: str) -> str:
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": "disallowed characters"})
        return json.dumps({"result": eval(expression)})
    except Exception as e:
        return json.dumps({"error": str(e)})


def save_user_info(key: str, value: str) -> str:
    long_memory.save_info(key, value)
    return f"Saved to long-term memory: {key} = {value}"


TOOL_MAP = {
    "get_weather": get_weather,
    "calculate": calculate,
    "save_user_info": save_user_info,
}

# ==================== Initialization ====================
long_memory = LongTermMemory()

SYSTEM_PROMPT = (
    "You are a smart assistant that can look up the weather and do math.\n"
    "When the user tells you something about themselves (name, job, likes, etc.), "
    "proactively use the save_user_info tool to store it.\n"
    "Use what you know to give personalized replies."
)


def run_agent(short_memory: ShortTermMemory, max_rounds: int = 5) -> str:
    """Run the Agent"""
    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=short_memory.get(),
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            short_memory.add({"role": "assistant", "content": msg.content})
            return msg.content

        short_memory.add(msg)
        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [tool call] {name}({args})")
            result = TOOL_MAP[name](**args)
            print(f"  [tool result] {result}")
            short_memory.add({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "The Agent reached the maximum number of rounds."


# ==================== Interactive entry point ====================
if __name__ == "__main__":
    # Build a system prompt that includes the long-term memory
    full_prompt = SYSTEM_PROMPT + long_memory.get_context()
    short_memory = ShortTermMemory(full_prompt)

    print("Agent started (short-term + long-term memory)!")
    print("Type 'quit' to exit, 'clear' to wipe short-term memory\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if user_input.lower() == "clear":
            short_memory.clear()
            print("Short-term memory cleared (long-term memory remains)\n")
            continue
        if not user_input:
            continue

        short_memory.add({"role": "user", "content": user_input})
        print()
        answer = run_agent(short_memory)
        print(f"\nAgent: {answer}\n")
```

---

## 5.5 Running Demo

### First Run

```bash
python full_memory_agent.py
```

```
Agent started (short-term + long-term memory)!
Type 'quit' to exit, 'clear' to wipe short-term memory

You: Hello, my name is Ming, I am a Python developer, and I live in Shanghai.

  [tool call] save_user_info({'key': 'name', 'value': 'Ming'})
  [tool result] Saved to long-term memory: name = Ming
  [tool call] save_user_info({'key': 'job', 'value': 'Python developer'})
  [tool result] Saved to long-term memory: job = Python developer
  [tool call] save_user_info({'key': 'city', 'value': 'Shanghai'})
  [tool result] Saved to long-term memory: city = Shanghai

Agent: Hello Ming! Nice to meet you. As a Python developer in Shanghai, you must be passionate about technology. How can I help you?

You: quit
Goodbye!
```

### Second Run (after restarting the program)

```bash
python full_memory_agent.py
```

```
Agent started (short-term + long-term memory)!
Type 'quit' to exit, 'clear' to wipe short-term memory

You: Do you still remember who I am?

Agent: Of course! You are Ming, a Python developer living in Shanghai. How can I help?

You: Check the weather in my city.

  [tool call] get_weather({'city': 'Shanghai'})
  [tool result] {"temperature": 28, "weather": "cloudy", "humidity": 65}

Agent: Ming, Shanghai is cloudy today, 28°C with 65% humidity. The weather is comfortable — good for going out!
```

See that? Even after restarting the program, the Agent still remembers who you are and where you live. That is the power of long-term memory.

---

## 5.6 Pitfall Records

### Pitfall 1: The Message List Grows Without Bound and Then Errors

**Symptom**: after the conversation goes on for a while, you suddenly get `This model's maximum context length is...`

**Cause**: the message list exceeded the LLM's context window.

**Fix**: use a sliding window to cap the number of messages:

```python
# Always keep the system message + the most recent N messages
if len(messages) > max_messages:
    messages = [messages[0]] + messages[-(max_messages - 1):]
```

### Pitfall 2: Tool Messages Lose the tool_call_id

**Symptom**: the LLM errors with `tool_call_id not found`

**Cause**: when adding the tool result message, `tool_call_id` does not match the `tool_call.id` the LLM returned earlier.

**Fix**: make sure you use the same `tool_call.id`:

```python
# Correct: take the tool_call_id from the LLM's response
for tc in msg.tool_calls:
    messages.append({
        "role": "tool",
        "tool_call_id": tc.id,  # must match the id returned by the LLM
        "content": result,
    })
```

### Pitfall 3: Encoding Problems in the Long-Term Memory File

**Symptom**: non-ASCII text turns into garbled characters when saved.

**Fix**: specify `encoding="utf-8"` when reading and writing:

```python
with open(filepath, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

### Pitfall 4: The Agent Does Not Proactively Save User Information

**Symptom**: the user tells the Agent their name, but the Agent never calls `save_user_info`.

**Fix**: explicitly instruct the Agent in the system prompt to save user information:

```python
"When the user tells you something about themselves (name, job, likes, etc.), "
"proactively use the save_user_info tool to store it."
```

### Pitfall 5: The JSON File Gets Overwritten Accidentally

**Symptom**: after the program exits abnormally, `user_memory.json` is empty.

**Fix**: write to a temporary file first, then rename:

```python
import tempfile

def _save(self):
    # Write to a temporary file first
    tmp_path = self.filepath + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(self.data, f, ensure_ascii=False, indent=2)
    # Then rename (an atomic operation)
    os.replace(tmp_path, self.filepath)
```

---

## 5.7 Hands-On Exercises

### Exercise 1: Add a Memory Query Tool (Difficulty: Easy)

Add a `get_user_info` tool so the user can ask for information that was saved:

```python
# Tip: add a new tool definition
{
    "type": "function",
    "function": {
        "name": "get_user_info",
        "description": "Look up saved user information",
        "parameters": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "description": "The category of information to look up"},
            },
            "required": ["key"],
        },
    },
}
```

### Exercise 2: Implement Conversation Summarization (Difficulty: Medium)

When the message list is about to exceed the limit, instead of simply dropping old messages, have the LLM summarize them into a "summary", then keep the summary plus the recent messages.

Tips:
1. Detect whether the number of messages is close to the limit
2. If so, send the old messages to the LLM and ask for a summary
3. Replace the old messages with the summary

### Exercise 3: Replace File Storage with SQLite (Difficulty: Medium)

Change long-term memory from a JSON file to a SQLite database, supporting queries of the history by time range.

Tip:
```python
import sqlite3
conn = sqlite3.connect("agent_memory.db")
conn.execute("""
    CREATE TABLE IF NOT EXISTS user_info (
        key TEXT PRIMARY KEY,
        value TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")
```

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: The tool takes a key (or no args to return everything) and reads long-term memory; the description should say "use when the user asks what you know about me".
- **Ex2**: The summary prompt must enumerate what to keep (names, numbers, commitments) — reuse the compaction prompt from Chapter 10; keep the summary as a system message.
- **Ex3**: Schema messages(role, content, ts); range queries via WHERE ts BETWEEN; the standard-library sqlite3 is enough.

</details>


---

## 5.8 Summary

In this chapter we learned how to add a memory system to an Agent:

| Memory type | Implementation | Lifetime | Use case |
|---------|---------|---------|---------|
| **Short-term memory** | Message list | The current conversation | Keep the context continuous |
| **Long-term memory** | File / database | Across sessions | Remember user information |

Key points:
1. **Short-term memory** = maintain the `messages` list and pass the full history on every LLM call
2. The **context window** is finite, so you need a sliding window to trim messages
3. **Long-term memory** can be as simple as a JSON file, good for storing personal information
4. **Vector databases** suit large amounts of text and support semantic search (covered in depth later)
5. Use a `save_user_info` tool to let the Agent proactively save user information

---

## Next Chapter Preview

Memory lets the Agent "know you", but the Agent also needs stronger "hands" to get more done for you.

In **Chapter 6: Giving Agents Tools**, we will:
- Understand the principles of Function Calling in depth
- Learn how to define all kinds of tools
- Implement built-in tools (a code executor, file operations)
- Build custom tools (search, database queries)
- Learn about tool chains — combining several tools to finish complex tasks

---

> Previous: [Chapter 4: Writing Your First Agent](../04-first-agent/README.en-US.md) | Next: [Chapter 6: Giving Agents Tools](../06-agent-tools/README.en-US.md)

# Chapter 4: Writing Your First Agent

> **Authors**: Qingsong & Sangye (青松与桑叶)
> **Difficulty**: Beginner
> **Prerequisites**: Python basics, a rough idea of what an LLM is
> **Goal of this chapter**: build an Agent that can think and call tools from scratch in pure Python, with no framework

> [简体中文](README.md) | **English** (this page)

---

<details>
<summary>📑 Table of contents (click to expand)</summary>

- [4.1 Goal of This Chapter](#41-goal-of-this-chapter)
- [4.2 Setting Up the Environment](#42-setting-up-the-environment)
- [4.3 Step 1: Get the LLM Running](#43-step-1-get-the-llm-running)
- [4.4 Step 2: Give the Agent Tools](#44-step-2-give-the-agent-tools)
- [4.5 Step 3: Implement the ReAct Loop (the Core!)](#45-step-3-implement-the-react-loop-the-core)
- [4.6 The Complete Code](#46-the-complete-code)
- [4.7 Running Demo](#47-running-demo)
- [4.8 Pitfall Records](#48-pitfall-records)
- [4.9 Hands-On Exercises](#49-hands-on-exercises)
- [4.10 Summary](#410-summary)

</details>

## 4.1 Goal of This Chapter

After this chapter, you will:

1. **Understand the core principle of Agents** — an Agent is not magic; it is a "think → act → observe" loop
2. **Master the ReAct pattern** — Reasoning + Acting, letting an LLM think about problems like a person
3. **Hand-write a complete Agent from zero** — no LangChain, no CrewAI, pure Python
4. **Learn Function Calling** — letting an LLM call external tools

> **In one sentence**: Agent = LLM + tools + a loop. That simple.

---

## 4.2 Setting Up the Environment

### Installing Dependencies

```bash
pip install openai python-dotenv
```

### Configuring Environment Variables

Create a `.env` file:

```bash
# contents of the .env file
API_KEY=your-api-key-here
BASE_URL=https://api.openai.com/v1
MODEL=gpt-6.2-sol
```

> **Note**: `BASE_URL` and `MODEL` work with any OpenAI-compatible API — DeepSeek, Zhipu, Qwen, and so on. Just fill in the corresponding endpoint and model name.

---

## 4.3 Step 1: Get the LLM Running

Before building the Agent, let's review the most basic LLM call. This is the foundation of the whole Agent.

### Complete Code

```python
# step1_basic_llm.py
"""
Step 1: the most basic LLM call
This is the foundation of the Agent — make sure you understand every line
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

# Load the environment variables from the .env file
load_dotenv()

# Create the OpenAI client (works with any OpenAI-format API)
client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# Call the LLM
response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello, please introduce yourself in one sentence."},
    ],
)

# Print the reply
print(response.choices[0].message.content)
```

### Line by Line

| Code | Explanation |
|------|------|
| `load_dotenv()` | Reads environment variables from the `.env` file, so the API key is not hard-coded |
| `OpenAI(api_key=..., base_url=...)` | Creates the client; `base_url` lets you switch API providers |
| `client.chat.completions.create(...)` | Sends the chat request; `messages` is the conversation history |
| `response.choices[0].message.content` | Extracts the LLM's reply text |

### How to Run It

```bash
python step1_basic_llm.py
```

### Expected Output

```
Hello! I am an AI assistant, happy to help you.
```

> **Key insight**: an LLM is essentially a function — the input is a piece of text (messages), and the output is also a piece of text. An Agent adds "tools" and a "loop" on top of that.

---

## 4.4 Step 2: Give the Agent Tools

An LLM can only "talk"; it cannot "do". We use **Function Calling** to let it call external tools.

### What Is Function Calling?

Function Calling is a mechanism that lets the LLM "tell" you which function it wants to call and what arguments it needs. Note: **the LLM does not execute the function itself**; it only tells you which function should be called, and your code actually executes it.

The flow:

```
User asks → LLM thinks → LLM returns "I want to call function xxx with arguments yyy"
→ your code executes the function → the result goes back to the LLM → the LLM writes the final answer
```

### Complete Code

```python
# step2_function_calling.py
"""
Step 2: give the LLM tools
A demonstration of the basic usage of Function Calling
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ============================================
# 1. Define the tools (described with JSON Schema)
# ============================================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a given city",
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
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A mathematical expression, e.g. 32 * 15",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]

# ============================================
# 2. Define what the tools actually do
# ============================================
def get_weather(city: str) -> str:
    """Simulate fetching weather information (wire up a real weather API in a real project)"""
    # Mock data here; in practice you would call QWeather, OpenWeather, or similar APIs
    weather_data = {
        "Beijing": {"temperature": 35, "weather": "sunny", "humidity": 40},
        "Shanghai": {"temperature": 28, "weather": "cloudy", "humidity": 65},
        "Guangzhou": {"temperature": 32, "weather": "showers", "humidity": 80},
    }
    data = weather_data.get(city, {"temperature": 25, "weather": "unknown", "humidity": 50})
    return f"Weather in {city}: {data['weather']}, temperature: {data['temperature']}°C, humidity: {data['humidity']}%"


def calculate(expression: str) -> str:
    """Evaluate a mathematical expression"""
    try:
        # Safe evaluation: allow only digits and basic operators
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return "Error: the expression contains disallowed characters"
        result = eval(expression)
        return f"Result: {expression} = {result}"
    except Exception as e:
        return f"Calculation error: {e}"


# Map tool names to functions
tool_map = {
    "get_weather": get_weather,
    "calculate": calculate,
}

# ============================================
# 3. Send the request and let the LLM decide whether to call a tool
# ============================================
user_message = "What's the weather like in Beijing?"

response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {"role": "system", "content": "You are a helpful assistant that can look up the weather and do math."},
        {"role": "user", "content": user_message},
    ],
    tools=tools,  # pass the tool definitions to the LLM
    tool_choice="auto",  # let the LLM decide whether to call a tool
)

# ============================================
# 4. Handle the LLM's response
# ============================================
message = response.choices[0].message

# Check whether the LLM wants to call a tool
if message.tool_calls:
    print(f"User: {user_message}")
    print(f"LLM wants to call: {message.tool_calls[0].function.name}\n")

    for tool_call in message.tool_calls:
        # Get the function name and arguments
        function_name = tool_call.function.name
        function_args = json.loads(tool_call.function.arguments)

        print(f"  Function: {function_name}")
        print(f"  Arguments: {function_args}")

        # Execute the function
        result = tool_map[function_name](**function_args)
        print(f"  Result: {result}\n")

        # Return the tool result to the LLM so it can write the final answer
        final_response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": user_message},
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
    # The LLM did not call a tool and answered directly
    print(f"Answer: {message.content}")
```

### Line by Line

| Code | Explanation |
|------|------|
| `tools = [...]` | Defines the tools in JSON Schema format, telling the LLM which tools exist and what arguments each needs |
| `"description"` | **Crucial!** This is the only way the LLM understands what a tool is for; the clearer the description, the less likely the LLM picks the wrong tool |
| `"required"` | Marks which arguments are mandatory |
| `tool_map = {...}` | Maps tool names to the actual Python functions for easy dispatch |
| `message.tool_calls` | If the LLM decides to call a tool, this has content; otherwise it is None |
| `json.loads(tool_call.function.arguments)` | The arguments returned by the LLM are a JSON string and must be parsed into a dict |
| `role: "tool"` | Sends the tool result back to the LLM with the `tool` role; `tool_call_id` links it to the request |

### How to Run It

```bash
python step2_function_calling.py
```

### Expected Output

```
User: What's the weather like in Beijing?
LLM wants to call: get_weather

  Function: get_weather
  Arguments: {'city': 'Beijing'}
  Result: Weather in Beijing: sunny, temperature: 35°C, humidity: 40%

Final answer: Beijing is sunny today, 35°C with 40% humidity. It is quite hot — remember sunscreen and stay hydrated!
```

> **Key insight**: Function Calling is essentially the LLM emitting a structured "call instruction"; your code executes it and feeds the result back. The LLM never executes code by itself.

---

## 4.5 Step 3: Implement the ReAct Loop (the Core!)

This is the most important part of the chapter. We combine what we have learned into a complete **ReAct (Reasoning + Acting) loop**.

### What Is ReAct?

ReAct is a pattern that lets an Agent solve problems like a person:

```
How a person solves a problem:
  Thought: "I need to know the weather in Beijing" → Action: check the weather → Observation: 35°C, sunny
  Thought: "It's above 30°C, I need to calculate" → Action: compute 32*15 → Observation: 480
  Thought: "I have enough information" → Answer: ...

The Agent's ReAct loop:
  LLM thinks → decides to call a tool → the tool runs → the result is fed back to the LLM → it keeps thinking → ...
  until the LLM believes it can give a final answer
```

**Core idea**: keep the LLM in a loop of "think → act → observe" until the task is done.

### Complete Code

```python
# step3_react_loop.py
"""
Step 3: implement the ReAct loop
This is the heart of an Agent! Understand this and you understand the essence of every Agent framework.
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ============================================
# 1. Define the tools
# ============================================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a given city",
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
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a mathematical expression",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "A mathematical expression, e.g. 32 * 15",
                    }
                },
                "required": ["expression"],
            },
        },
    },
]


# ============================================
# 2. Tool implementation functions
# ============================================
def get_weather(city: str) -> str:
    """Get weather information (mock data)"""
    weather_data = {
        "Beijing": {"temperature": 35, "weather": "sunny", "humidity": 40},
        "Shanghai": {"temperature": 28, "weather": "cloudy", "humidity": 65},
        "Guangzhou": {"temperature": 32, "weather": "showers", "humidity": 80},
    }
    data = weather_data.get(city, {"temperature": 25, "weather": "unknown", "humidity": 50})
    return json.dumps(data, ensure_ascii=False)


def calculate(expression: str) -> str:
    """Evaluate a mathematical expression"""
    try:
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            return json.dumps({"error": "the expression contains disallowed characters"})
        result = eval(expression)
        return json.dumps({"expression": expression, "result": result})
    except Exception as e:
        return json.dumps({"error": str(e)})


tool_map = {
    "get_weather": get_weather,
    "calculate": calculate,
}


# ============================================
# 3. The ReAct loop (core logic)
# ============================================
def run_agent(user_message: str, max_rounds: int = 5) -> str:
    """
    Run the Agent's ReAct loop

    Arguments:
        user_message: the user's question
        max_rounds: the maximum number of rounds (to prevent infinite loops)

    Returns:
        the Agent's final answer
    """
    # Maintain the conversation history
    messages = [
        {
            "role": "system",
            "content": (
                "You are a smart assistant that can look up the weather and do math.\n"
                "Choose suitable tools to gather information based on the user's question.\n"
                "If multiple steps are needed, go step by step.\n"
                "Once you have enough information, give the final answer."
            ),
        },
        {"role": "user", "content": user_message},
    ]

    print(f"{'='*60}")
    print(f"User: {user_message}")
    print(f"{'='*60}\n")

    # The ReAct loop
    for round_num in range(1, max_rounds + 1):
        print(f"--- Round {round_num} ---")

        # Call the LLM
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )

        message = response.choices[0].message

        # Case 1: the LLM called no tool → the task is done
        if not message.tool_calls:
            print(f"Agent answer: {message.content}\n")
            return message.content

        # Case 2: the LLM wants to call tools → run them and keep looping
        # Add the LLM's message to the history
        messages.append(message)

        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"  Thought: need to call {function_name} with {function_args}")

            # Execute the tool
            result = tool_map[function_name](**function_args)
            print(f"  Observation: {result}")

            # Add the tool result to the history
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

        print()  # blank line as a separator

    return "Reached the maximum number of rounds; the Agent could not finish the task."


# ============================================
# 4. Run the tests
# ============================================
if __name__ == "__main__":
    # Test 1: a simple question (needs only one tool)
    print("\n[Test 1: simple question]")
    run_agent("What's the weather like in Beijing?")

    # Test 2: a complex question (needs several tools and multi-step reasoning)
    print("\n[Test 2: complex question]")
    run_agent("What's the weather like in Beijing? If it's above 30°C, also compute 32*15 for me")

    # Test 3: a question that needs no tool
    print("\n[Test 3: no tool needed]")
    run_agent("Hello, what is your name?")
```

### The ReAct Loop Explained

Here is a flow chart of the loop:

![ReAct loop in detail](../assets/fig-09-react-detail.png)

<details>
<summary>Original ASCII diagram</summary>

```text
                    ┌──────────────────┐
                    │   User asks      │
                    └────────┬─────────┘
                             ▼
                    ┌──────────────────┐
                    │  Call the LLM    │◄───────────┐
                    └────────┬─────────┘            │
                             ▼                      │
                    ┌──────────────────┐            │
                    │ Does the LLM want│            │
                    │ to call a tool?  │            │
                    └────────┬─────────┘            │
                      ┌──────┴──────┐               │
                      │ Yes         │ No            │
                      ▼             ▼               │
               ┌───────────┐  ┌───────────┐        │
               │ Run the   │  │ Return the│        │
               │ tool      │  │ final     │        │
               │           │  │ answer    │        │
               └─────┬─────┘  └───────────┘        │
                     │                             │
                     │ add the result to history   │
                     └─────────────────────────────┘
```

</details>

### How to Run It

```bash
python step3_react_loop.py
```

### Expected Output

```
[Test 1: simple question]
============================================================
User: What's the weather like in Beijing?
============================================================

--- Round 1 ---
  Thought: need to call get_weather with {'city': 'Beijing'}
  Observation: {"temperature": 35, "weather": "sunny", "humidity": 40}

--- Round 2 ---
Agent answer: Beijing is sunny today, 35°C with 40% humidity. It is quite hot — remember sunscreen and stay hydrated!

[Test 2: complex question]
============================================================
User: What's the weather like in Beijing? If it's above 30°C, also compute 32*15 for me
============================================================

--- Round 1 ---
  Thought: need to call get_weather with {'city': 'Beijing'}
  Observation: {"temperature": 35, "weather": "sunny", "humidity": 40}

--- Round 2 ---
  Thought: need to call calculate with {'expression': '32*15'}
  Observation: {"expression": "32*15", "result": 480}

--- Round 3 ---
Agent answer: Beijing is sunny today, 35°C with 40% humidity. Since it is above 30°C, 32*15 = 480.

[Test 3: no tool needed]
============================================================
User: Hello, what is your name?
============================================================

--- Round 1 ---
Agent answer: Hello! I am an AI assistant — you can call me Little Assistant. How can I help you?
```

> **Key insight**: the ReAct loop is essentially a `while` loop; each iteration lets the LLM decide what to do next. If the LLM stops calling tools, it means it believes the task is done. That is all there is to it!

---

## 4.6 The Complete Code

Below is the complete Agent with all steps integrated — about 100 lines, ready to copy and use:

```python
# agent.py
"""
A complete ReAct Agent — hand-written from scratch, with no framework dependency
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

# ==================== Tool definitions ====================

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a given city (temperature, conditions, humidity)",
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
            "description": "Evaluate a mathematical expression; supports +, -, *, / and parentheses",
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
    """Get the weather (mock data; wire up a real API in practice)"""
    data = {
        "Beijing": {"temperature": 35, "weather": "sunny", "humidity": 40},
        "Shanghai": {"temperature": 28, "weather": "cloudy", "humidity": 65},
        "Guangzhou": {"temperature": 32, "weather": "showers", "humidity": 80},
        "Shenzhen": {"temperature": 30, "weather": "overcast", "humidity": 75},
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

# ==================== The Agent core ====================

SYSTEM_PROMPT = (
    "You are a smart assistant that can look up the weather and do math.\n"
    "Choose tools sensibly based on the user's question and solve the problem step by step.\n"
    "Once you have enough information, give the final answer in natural language."
)


def run_agent(user_message: str, max_rounds: int = 5) -> str:
    """Run the Agent"""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            return msg.content

        messages.append(msg)
        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [tool call] {name}({args})")
            result = TOOL_MAP[name](**args)
            print(f"  [tool result] {result}")
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "The Agent reached the maximum number of rounds and could not finish the task."


# ==================== Interactive entry point ====================

if __name__ == "__main__":
    print("Agent started! Type 'quit' to exit\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not user_input:
            continue

        print()
        answer = run_agent(user_input)
        print(f"\nAgent: {answer}\n")
```

---

## 4.7 Running Demo

### Starting the Agent

```bash
python agent.py
```

### Example Interaction

```
Agent started! Type 'quit' to exit

You: What's the weather like in Beijing? If it's above 30°C, also compute 32*15 for me

  [tool call] get_weather({'city': 'Beijing'})
  [tool result] {"temperature": 35, "weather": "sunny", "humidity": 40}
  [tool call] calculate({'expression': '32*15'})
  [tool result] {"result": 480}

Agent: Beijing is sunny today, 35°C with 40% humidity. Since it is above 30°C, as you asked, 32×15 = 480.

You: What about Shanghai?

  [tool call] get_weather({'city': 'Shanghai'})
  [tool result] {"temperature": 28, "weather": "cloudy", "humidity": 65}

Agent: Shanghai is cloudy today, 28°C with 65% humidity. It is not above 30°C, so no extra calculation is needed. The weather is quite comfortable!

You: quit
Goodbye!
```

---

## 4.8 Pitfall Records

### Pitfall 1: API Key Misconfigured

**Error**: `AuthenticationError: Incorrect API key provided`

**Fix**:
1. Check that the `.env` file exists
2. Check that `API_KEY` is correct
3. Check the `.env` path (`load_dotenv()` looks for `.env` in the current directory by default)

### Pitfall 2: Malformed BASE_URL

**Error**: `ConnectionError` or `404 Not Found`

**Fix**:
1. Do not end `BASE_URL` with `/`
2. Make sure the URL includes the `/v1` path (most compatible APIs need it)
3. Common formats:
   - OpenAI: `https://api.openai.com/v1`
   - DeepSeek: `https://api.deepseek.com/v1`
   - Zhipu: `https://open.bigmodel.cn/api/paas/v4`

### Pitfall 3: The Model Does Not Support Function Calling

**Error**: `tool_calls` from the model is always None

**Fix**:
1. Confirm the model supports Function Calling (`gpt-6.2-sol`, `deepseek-flash`, `qwen3.8-flash`, `glm-4.7-flash` and other mainstream models do); also confirm the API style supports tool calling — for example, `gpt-6.1-terra` does not support tool calling on Chat Completions and requires the Responses API
2. Some small or old models do not; try another model (and do not use the retired `deepseek-chat`)
3. Check that the `tools` parameter is formatted correctly

### Pitfall 4: The Agent Loops Forever

**Symptom**: the Agent keeps calling tools and never stops

**Fix**:
1. Set `max_rounds` to cap the number of rounds (already done in the code)
2. Improve the system prompt and tell the LLM explicitly when to give the final answer
3. Check that the tool results are formatted correctly

### Pitfall 5: Tool Arguments Fail to Parse

**Error**: `json.loads` raises an error

**Fix**:
1. The arguments returned by the LLM may not be valid JSON; wrap the parsing in `try-except`
2. Give argument examples in the tool description to help the LLM understand the format

---

## 4.9 Hands-On Exercises

### Exercise 1: Add a Search Tool (Difficulty: Easy)

Add a `search` tool so the Agent can search for information:

```python
# Tip: define a new tool
{
    "type": "function",
    "function": {
        "name": "search",
        "description": "Search for information on the internet",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search keywords"},
            },
            "required": ["query"],
        },
    },
}

# Then implement the search function; mock data is fine at first
def search(query: str) -> str:
    # Simulated search results
    return f"Search results for '{query}': ..."
```

### Exercise 2: Improve the System Prompt (Difficulty: Easy)

Modify `SYSTEM_PROMPT` so the Agent:
1. First restates the user's question before answering
2. Shows its reasoning step by step
3. Ends the answer with a suggestion

### Exercise 3: Add Logging (Difficulty: Medium)

Add logging to the Agent that records, for every round:
1. The LLM's complete response
2. The arguments and results of each tool call
3. How long each round took

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Copy the shape of an existing tool: schema + implementation, then register it in the dispatch dict; write "when to use it" in the description.
- **Ex2**: Turn the three requirements into explicit output-format clauses in SYSTEM_PROMPT, and compare before/after on the same question.
- **Ex3**: Wrap the LLM call and tool execution: time.perf_counter() before/after, append JSON lines to a log file; do not touch the main loop logic.

</details>


---

## 4.10 Summary

Congratulations! You have hand-written a complete Agent from scratch. Let's review the core ideas:

| Concept | One-sentence explanation |
|------|-----------|
| **Agent** | LLM + tools + a loop |
| **Function Calling** | The LLM emits a structured tool-call instruction; your code executes it |
| **ReAct loop** | Think → act → observe → think → ... until the task is done |
| **Tool definition** | JSON Schema telling the LLM what tools exist and what arguments they need |
| **max_rounds** | A safety mechanism that prevents the Agent from looping forever |

### The Essence of an Agent

![The essence of an Agent](../assets/fig-10-agent-essence.png)

<details>
<summary>Original ASCII diagram</summary>

```text
┌───────────────────────────────────────────────┐
│                                               │
│   User ──→ LLM ──→ call tools ──→ LLM ──→ answer │
│              ↑              │                 │
│              └──────────────┘                 │
│              (loop until done)                │
│                                               │
└───────────────────────────────────────────────┘
```

</details>

Every fancy Agent framework (LangChain, CrewAI, AutoGen...) is built on this logic. Once you understand it, you have grasped the essence of Agents.

### Next Chapter Preview

**Chapter 5: Giving Agents Memory**

The Agent so far has a fatal flaw: it has no memory. After each conversation it forgets everything. In the next chapter we will add short-term and long-term memory, turning it into an assistant that truly "knows you".

---

> **Authors**: Qingsong & Sangye (青松与桑叶)
> **Next**: [Chapter 5: Giving Agents Memory](../05-agent-memory/README.en-US.md)
> **Previous**: [Chapter 3: The Core Components of an Agent](../03-agent-components/README.en-US.md)

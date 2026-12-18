# Chapter 6: Giving Agents Tools

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> [简体中文](README.md) | **English** (this page)

---

<details>
<summary>📑 Table of contents (click to expand)</summary>

- [6.1 The Essence of Tools: Function Calling Explained](#61-the-essence-of-tools-function-calling-explained)
- [6.2 Defining Tools: JSON Schema Explained](#62-defining-tools-json-schema-explained)
- [6.3 Built-In Tools: a Code Executor and File Operations](#63-built-in-tools-a-code-executor-and-file-operations)
- [6.4 Custom Tools: Search and Database Queries](#64-custom-tools-search-and-database-queries)
- [6.5 The Art of Writing Tool Descriptions](#65-the-art-of-writing-tool-descriptions)
- [6.6 Tool Chains: Combining Several Tools](#66-tool-chains-combining-several-tools)
- [6.7 Complete Code: the Multi-Purpose Agent](#67-complete-code-the-multi-purpose-agent)
- [6.8 Running Demo](#68-running-demo)
- [6.9 Hands-On Exercises](#69-hands-on-exercises)
- [6.10 Pitfalls](#610-pitfalls)
- [6.11 Summary](#611-summary)
- [Next Chapter Preview](#next-chapter-preview)

</details>

## 6.1 The Essence of Tools: Function Calling Explained

In Chapter 4 we already used Function Calling, but the underlying principle may still be unclear. In this chapter we start from the principle and build a feature-rich "multi-purpose Agent" step by step.

### What Exactly Is Function Calling?

**Function Calling is not about letting the LLM execute code**; it is a mechanism that makes the LLM emit "structured instructions".

```
An ordinary LLM call:
  Input:  "What's the weather like in Beijing?"
  Output: "Beijing is sunny today, 25°C..." (plain text)

A Function Calling call:
  Input:  "What's the weather like in Beijing?" + tool definitions
  Output: {
    "function": "get_weather",
    "arguments": {"city": "Beijing"}
  } (a structured call instruction)
```

The LLM did not actually look up the weather; it merely "told" your code: **"you should call the get_weather function with city='Beijing'"**.

### The Complete Interaction Flow

![Function Calling sequence](../assets/fig-11-function-calling-sequence.png)

<details>
<summary>Original ASCII diagram</summary>

```text
┌────────────┐     ┌──────────┐     ┌────────────┐     ┌──────────┐
│  Your code │     │   LLM    │     │  Your code │     │   LLM    │
└─────┬──────┘     └────┬─────┘     └─────┬──────┘     └────┬─────┘
      │                 │                 │                 │
      │ 1. send message │                 │                 │
      │ + tool defs     │                 │                 │
      │ ───────────────→│                 │                 │
      │                 │                 │                 │
      │ 2. return the   │                 │                 │
      │    tool call    │                 │                 │
      │←─────────────── │                 │                 │
      │                 │                 │                 │
      │ 3. your code runs the function    │                 │
      │    and gets the result            │                 │
      │                 │                 │                 │
      │ 4. send the tool result           │                 │
      │ ─────────────────────────────────→│                 │
      │                 │                 │                 │
      │ 5. return the final answer        │                 │
      │←──────────────────────────────────│                 │
      │                 │                 │                 │
```

</details>

Key points:
- **Step 2**: what the LLM returns is not plain text but a `tool_calls` object
- **Step 3**: your code is responsible for actually executing the function
- **Step 4**: send the result back to the LLM with `role: "tool"`
- **Step 5**: the LLM turns the tool result into a natural-language answer

---

## 6.2 Defining Tools: JSON Schema Explained

Tool definitions use the **JSON Schema** format. Don't be put off by the name — it is simple.

### Basic Structure

```python
tool_definition = {
    "type": "function",                    # always "function"
    "function": {
        "name": "tool_name",                 # function name (English, words joined by underscores)
        "description": "A detailed description of the tool",  # very important! this is how the LLM understands the tool
        "parameters": {                     # argument definitions (JSON Schema format)
            "type": "object",               # the arguments as a whole are an object
            "properties": {                 # the definition of each argument
                "arg_name": {
                    "type": "string",       # argument type: string/number/boolean/array
                    "description": "What this argument means",
                    "enum": ["option1", "option2"],  # optional: restrict the allowed values
                },
            },
            "required": ["mandatory_arg"],   # list of mandatory arguments
        },
    },
}
```

### Argument Types

JSON Schema supports these common types:

| Type | Meaning | Example |
|------|------|------|
| `string` | A string | `"Beijing"`, `"hello"` |
| `number` | A number (integer or decimal) | `25`, `3.14` |
| `integer` | An integer | `1`, `100` |
| `boolean` | A boolean | `true`, `false` |
| `array` | An array | `["Beijing", "Shanghai"]` |
| `object` | An object (nested) | `{"city": "Beijing", "date": "2025-01-01"}` |

### Real Examples

```python
# Example 1: a single argument
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather for a given city, including temperature, conditions, and humidity",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "City name, e.g. Beijing, Shanghai, Guangzhou",
                },
            },
            "required": ["city"],
        },
    },
}

# Example 2: several arguments + enum
{
    "type": "function",
    "function": {
        "name": "search_flights",
        "description": "Search for flight information",
        "parameters": {
            "type": "object",
            "properties": {
                "departure": {
                    "type": "string",
                    "description": "Departure city",
                },
                "destination": {
                    "type": "string",
                    "description": "Destination city",
                },
                "date": {
                    "type": "string",
                    "description": "Departure date, format: YYYY-MM-DD",
                },
                "class_type": {
                    "type": "string",
                    "description": "Cabin class",
                    "enum": ["economy", "business", "first"],
                },
            },
            "required": ["departure", "destination", "date"],
        },
    },
}

# Example 3: an array argument
{
    "type": "function",
    "function": {
        "name": "calculate_statistics",
        "description": "Compute statistics for a list of numbers (mean, max, min)",
        "parameters": {
            "type": "object",
            "properties": {
                "numbers": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": "A list of numbers, e.g. [1, 2, 3, 4, 5]",
                },
                "operation": {
                    "type": "string",
                    "description": "The statistical operation to perform",
                    "enum": ["mean", "max", "min", "sum"],
                },
            },
            "required": ["numbers", "operation"],
        },
    },
}
```

---

## 6.3 Built-In Tools: a Code Executor and File Operations

### Code Executor

Letting the Agent execute Python code is a very powerful — and very dangerous — capability (the implementation below only has a timeout, not a sandbox; see the pitfalls in 6.10):

```python
# tool_code_executor.py
"""
Code executor tool
Lets the Agent run Python code
"""
import subprocess
import json


def execute_python_code(code: str) -> str:
    """
    Execute Python code (subprocess + 30s timeout; NOT a security sandbox — see the pitfalls in 6.10)

    Arguments:
        code: the Python code as a string

    Returns:
        the result (stdout) or the error message (stderr)
    """
    try:
        # Run the code with subprocess and set a timeout
        result = subprocess.run(
            ["python3", "-c", code],
            capture_output=True,
            text=True,
            timeout=30,  # run for at most 30 seconds
        )

        output = result.stdout.strip()
        error = result.stderr.strip()

        if error:
            return f"Execution error:\n{error}"
        if output:
            return f"Execution result:\n{output}"
        return "The code ran successfully with no output."

    except subprocess.TimeoutExpired:
        return "Execution timed out (over 30 seconds); the code may contain an infinite loop."
    except Exception as e:
        return f"Execution exception: {e}"


# The corresponding tool definition
code_executor_tool = {
    "type": "function",
    "function": {
        "name": "execute_python",
        "description": (
            "Execute Python code and return the result. "
            "Useful for math, data processing, string manipulation, and similar tasks. "
            "The code should use print() to output the result."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The Python code to execute",
                },
            },
            "required": ["code"],
        },
    },
}
```

### File Operation Tools

```python
# tool_file_operations.py
"""
File operation tools
Let the Agent read and write files
"""
import os


def read_file(filepath: str) -> str:
    """Read the content of a file"""
    try:
        if not os.path.exists(filepath):
            return f"Error: file '{filepath}' does not exist"
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        # Cap the returned length so it does not blow up the context window
        if len(content) > 5000:
            return content[:5000] + "\n\n... (content too long, truncated)"
        return content
    except Exception as e:
        return f"Error reading file: {e}"


def write_file(filepath: str, content: str) -> str:
    """Write to a file"""
    try:
        # Make sure the directory exists
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote file: {filepath} ({len(content)} characters)"
    except Exception as e:
        return f"Error writing file: {e}"


def list_files(directory: str = ".") -> str:
    """List the files in a directory"""
    try:
        files = os.listdir(directory)
        if not files:
            return f"Directory '{directory}' is empty"
        result = []
        for f in sorted(files)[:50]:  # show at most 50 entries
            full_path = os.path.join(directory, f)
            if os.path.isdir(full_path):
                result.append(f"[dir] {f}")
            else:
                size = os.path.getsize(full_path)
                result.append(f"[file] {f} ({size} bytes)")
        return "\n".join(result)
    except Exception as e:
        return f"Error listing files: {e}"


# The corresponding tool definitions
file_tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the content of a given file",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "File path"},
                },
                "required": ["filepath"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a given file (overwrites existing content)",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "File path"},
                    "content": {"type": "string", "description": "The content to write"},
                },
                "required": ["filepath", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List the files and subdirectories in a given directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Directory path; defaults to the current directory"},
                },
                "required": [],
            },
        },
    },
]
```

---

## 6.4 Custom Tools: Search and Database Queries

### Search Tool

```python
# tool_search.py
"""
Search tool
Simulates web search (wire up a real search API in a real project)
"""
import json
import random


def web_search(query: str) -> str:
    """
    Simulate a web search

    In a real project you can plug in:
    - DuckDuckGo API (free)
    - SerpAPI (paid, high quality)
    - Bing Search API
    - Tavily (a search API designed for AI Agents)
    """
    # Mock search results (replace with real API calls in a real project)
    mock_results = {
        "Python": [
            {"title": "Python official documentation", "url": "python.org", "snippet": "Python is an interpreted, object-oriented, high-level programming language."},
            {"title": "Python tutorial", "url": "runoob.com", "snippet": "A Python 3 tutorial suitable for beginners."},
        ],
        "AI Agent": [
            {"title": "What is an AI Agent", "url": "example.com", "snippet": "An AI Agent is an AI system that can autonomously perceive its environment and make decisions."},
            {"title": "Getting started with Agent development", "url": "example.com", "snippet": "Learn AI Agent development from scratch."},
        ],
    }

    # Find matching results
    results = []
    for keyword, items in mock_results.items():
        if keyword.lower() in query.lower():
            results.extend(items)

    if not results:
        results = [
            {"title": f"Search results for '{query}'", "url": "example.com",
             "snippet": f"This is a mock search result for '{query}'. Use a real search API in a real project."},
        ]

    return json.dumps(results[:3], ensure_ascii=False, indent=2)


# The corresponding tool definition
search_tool = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": (
            "Search for information on the internet. "
            "Use this tool when you need real-time information, the latest data, or knowledge you are unsure about."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search keywords"},
            },
            "required": ["query"],
        },
    },
}
```

### Database Query Tool

```python
# tool_database.py
"""
Database query tool
Demonstrates database access with SQLite
"""
import sqlite3
import json


def init_demo_db():
    """Initialize the demo database"""
    conn = sqlite3.connect(":memory:")  # use an in-memory database
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL,
            stock INTEGER
        )
    """)
    # Insert sample data
    products = [
        ("Learning Python", "books", 59.9, 100),
        ("Mechanical keyboard", "electronics", 299.0, 50),
        ("Sports water bottle", "daily goods", 39.9, 200),
        ("Bluetooth earbuds", "electronics", 199.0, 80),
        ("AI Agent Development in Practice", "books", 79.9, 30),
    ]
    conn.executemany(
        "INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
        products,
    )
    conn.commit()
    return conn


# The global database connection
db_conn = init_demo_db()


def query_database(sql: str) -> str:
    """
    Run a SQL query (only SELECT statements are allowed, for safety)

    Arguments:
        sql: the SQL query

    Returns:
        the query result as a JSON string
    """
    try:
        # Safety check: only SELECT statements are allowed
        sql_upper = sql.strip().upper()
        if not sql_upper.startswith("SELECT"):
            return "Error: only SELECT queries are allowed"

        cursor = db_conn.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()

        # Convert to a list of dicts
        results = [dict(zip(columns, row)) for row in rows]

        if not results:
            return "The query returned no rows"

        return json.dumps(results, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"Query error: {e}"


# The corresponding tool definition
database_tool = {
    "type": "function",
    "function": {
        "name": "query_database",
        "description": (
            "Query the product database. "
            "The database has a products table with the columns: id, name, category, price, stock. "
            "Only SELECT queries are supported."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "sql": {"type": "string", "description": "A SQL SELECT query"},
            },
            "required": ["sql"],
        },
    },
}
```

---

## 6.5 The Art of Writing Tool Descriptions

A tool's `description` is the **only way** the LLM understands what the tool is for. How well you write it directly determines whether the LLM selects and uses the tool correctly.

### Good vs Bad Descriptions

```python
# Bad — too short; the LLM has no idea when to use it
{
    "name": "search",
    "description": "Search for information",
}

# Good — explains the purpose, when to use it, and the input requirements
{
    "name": "web_search",
    "description": (
        "Search for information on the internet. "
        "Use it when you need real-time information, the latest data, news, or knowledge you are unsure about. "
        "Do not use it for simple common-knowledge questions."
    ),
}

# Bad — says nothing about what the arguments mean or their format
{
    "name": "get_weather",
    "description": "Get the weather",
    "parameters": {
        "properties": {
            "city": {"type": "string"},
            "date": {"type": "string"},
        },
    },
}

# Good — clear argument descriptions with examples
{
    "name": "get_weather",
    "description": "Get the weather for a given city and date",
    "parameters": {
        "properties": {
            "city": {
                "type": "string",
                "description": "City name, e.g. Beijing, Shanghai, Guangzhou",
            },
            "date": {
                "type": "string",
                "description": "The date, format YYYY-MM-DD, e.g. 2025-01-15. Defaults to today if omitted.",
            },
        },
    },
}
```

### Tips for Writing Tool Descriptions

1. **Say clearly "what it does"**: what is the tool's function
2. **Say clearly "when to use it"**: in which scenarios this tool should be used
3. **Say clearly "when not to use it"**: keep the LLM from overusing the tool
4. **Add examples to the arguments**: help the LLM understand the argument format
5. **English names, prose descriptions**: name tools in English, describe them in the language that suits your model

---

## 6.6 Tool Chains: Combining Several Tools

Sometimes a task needs several tools working together; that is a **tool chain**.

```
User: Search for a Python beginner tutorial, then save the results to a file

Tool chain:
  Step 1: call web_search("Python beginner tutorial") → get the search results
  Step 2: call write_file("search_results.txt", the results) → save them to a file
```

You do not have to orchestrate a tool chain by hand — **the ReAct loop handles it automatically**. The LLM decides on its own which tools to call and in what order, based on the task.

You only need to:
1. Define all the available tools
2. Tell the LLM in the system prompt which tools it has
3. Let the ReAct loop run

The LLM figures out by itself:
- Search first or write the file first? → search first
- Do the search results need processing? → just save them
- Are other tools needed? → no, the task is done

---

## 6.7 Complete Code: the Multi-Purpose Agent

Now let's put all the tools together into a "multi-purpose Agent":

```python
# multi_tool_agent.py
"""
Multi-purpose Agent — several tools integrated
Authors: Qingsong & Sangye
"""
import os
import json
import sqlite3
import subprocess
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
)

# ==================== Tool implementations ====================

def get_weather(city: str) -> str:
    """Get the weather (mock data)"""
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


def execute_python(code: str) -> str:
    """Execute Python code"""
    try:
        result = subprocess.run(
            ["python3", "-c", code],
            capture_output=True, text=True, timeout=30,
        )
        if result.stderr:
            return f"Error:\n{result.stderr}"
        return result.stdout if result.stdout else "Ran successfully, no output."
    except subprocess.TimeoutExpired:
        return "Execution timed out (30 seconds)"
    except Exception as e:
        return f"Exception: {e}"


def web_search(query: str) -> str:
    """Simulate a web search"""
    mock = {
        "Python": [
            {"title": "Python official documentation", "snippet": "Python is a high-level programming language."},
            {"title": "Python beginner tutorial", "snippet": "Learn Python programming from scratch."},
        ],
    }
    for keyword, items in mock.items():
        if keyword.lower() in query.lower():
            return json.dumps(items, ensure_ascii=False)
    return json.dumps([{
        "title": f"Search results for '{query}'",
        "snippet": f"This is a mock result for '{query}'.",
    }], ensure_ascii=False)


def read_file(filepath: str) -> str:
    """Read a file"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return content[:5000] if len(content) > 5000 else content
    except FileNotFoundError:
        return f"File '{filepath}' does not exist"
    except Exception as e:
        return f"Read error: {e}"


def write_file(filepath: str, content: str) -> str:
    """Write a file"""
    try:
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Wrote {filepath} ({len(content)} characters)"
    except Exception as e:
        return f"Write error: {e}"


def list_files(directory: str = ".") -> str:
    """List the files in a directory"""
    try:
        files = os.listdir(directory)
        if not files:
            return f"'{directory}' is empty"
        return "\n".join(
            f"[{'dir' if os.path.isdir(os.path.join(directory, f)) else 'file'}] {f}"
            for f in sorted(files)[:30]
        )
    except Exception as e:
        return f"Error: {e}"


# Initialize the demo database
db_conn = sqlite3.connect(":memory:")
db_conn.execute("""
    CREATE TABLE products (
        id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL, stock INTEGER
    )
""")
db_conn.executemany(
    "INSERT INTO products VALUES (?,?,?,?,?)",
    [(1, "Learning Python", "books", 59.9, 100),
     (2, "Mechanical keyboard", "electronics", 299.0, 50),
     (3, "Bluetooth earbuds", "electronics", 199.0, 80),
     (4, "AI Agent in Practice", "books", 79.9, 30)],
)
db_conn.commit()


def query_database(sql: str) -> str:
    """Query the database (SELECT only)"""
    try:
        if not sql.strip().upper().startswith("SELECT"):
            return "Error: only SELECT queries are supported"
        cursor = db_conn.execute(sql)
        cols = [d[0] for d in cursor.description]
        rows = [dict(zip(cols, r)) for r in cursor.fetchall()]
        return json.dumps(rows, ensure_ascii=False) if rows else "The query returned no rows"
    except Exception as e:
        return f"Query error: {e}"


# Tool mapping
TOOL_MAP = {
    "get_weather": get_weather,
    "calculate": calculate,
    "execute_python": execute_python,
    "web_search": web_search,
    "read_file": read_file,
    "write_file": write_file,
    "list_files": list_files,
    "query_database": query_database,
}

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
                    "city": {"type": "string", "description": "City name, e.g. Beijing, Shanghai"},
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
    {
        "type": "function",
        "function": {
            "name": "execute_python",
            "description": "Execute Python code. Useful for complex math, data processing, and similar tasks. The code should use print() to output the result.",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "Python code"},
                },
                "required": ["code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the internet. Use it when you need real-time data, the latest news, or knowledge you are unsure about.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search keywords"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the content of a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "File path"},
                },
                "required": ["filepath"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file (overwrite mode)",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "File path"},
                    "content": {"type": "string", "description": "The content to write"},
                },
                "required": ["filepath", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List the files and subdirectories in a directory",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Directory path; defaults to the current directory"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_database",
            "description": (
                "Query the product database. The products table has the columns: id, name, category, price, stock. "
                "Only SELECT is supported."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "sql": {"type": "string", "description": "A SQL SELECT statement"},
                },
                "required": ["sql"],
            },
        },
    },
]

# ==================== The Agent core ====================
SYSTEM_PROMPT = (
    "You are a multi-purpose assistant with the following capabilities:\n"
    "- Look up the weather\n"
    "- Do math\n"
    "- Execute Python code\n"
    "- Search the internet\n"
    "- Read and write files\n"
    "- Query a database\n\n"
    "Choose suitable tools to complete the user's task.\n"
    "If multiple steps are needed, go step by step.\n"
    "Once you have enough information, give the final answer in natural language."
)


def run_agent(user_message: str, max_rounds: int = 8) -> str:
    """Run the multi-purpose Agent"""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    print(f"{'='*60}")
    print(f"User: {user_message}")
    print(f"{'='*60}\n")

    for i in range(max_rounds):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            print(f"Agent: {msg.content}\n")
            return msg.content

        messages.append(msg)

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"  [tool] {name}({json.dumps(args, ensure_ascii=False)})")

            result = TOOL_MAP[name](**args)
            # Truncate overly long results
            if len(result) > 2000:
                result = result[:2000] + "\n... (result truncated)"
            print(f"  [result] {result}\n")

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })

    return "Reached the maximum number of rounds."


# ==================== Interactive entry point ====================
if __name__ == "__main__":
    print("Multi-purpose Agent started! Type 'quit' to exit\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not user_input:
            continue
        run_agent(user_input)
```

---

## 6.8 Running Demo

```bash
python multi_tool_agent.py
```

### Test 1: A Single Tool Call

```
You: What's the weather like in Beijing?

============================================================
User: What's the weather like in Beijing?
============================================================

  [tool] get_weather({"city": "Beijing"})
  [result] {"temperature": 35, "weather": "sunny", "humidity": 40}

Agent: Beijing is sunny today, 35°C with 40% humidity. It is quite hot — remember sunscreen and stay hydrated!
```

### Test 2: A Tool Chain (Several Tools Combined)

```
You: Check which books are in the database, then save the result to books.txt

============================================================
User: Check which books are in the database, then save the result to books.txt
============================================================

  [tool] query_database({"sql": "SELECT name, price, stock FROM products WHERE category = 'books'"})
  [result] [{"name": "Learning Python", "price": 59.9, "stock": 100}, {"name": "AI Agent in Practice", "price": 79.9, "stock": 30}]

  [tool] write_file({"filepath": "books.txt", "content": "Book list:\n1. Learning Python - price: 59.9, stock: 100\n2. AI Agent in Practice - price: 79.9, stock: 30\n"})

Agent: Here are the books in the database:
1. **Learning Python** - price: 59.9, stock: 100
2. **AI Agent in Practice** - price: 79.9, stock: 30

The result has been saved to books.txt.
```

### Test 3: Code Execution + Calculation

```
You: Print a 9x9 multiplication table in Python for me

============================================================
User: Print a 9x9 multiplication table in Python for me
============================================================

  [tool] execute_python({"code": "for i in range(1, 10):\n    for j in range(1, i+1):\n        print(f'{j}x{i}={i*j}', end='\\t')\n    print()"})
  [result] 1x1=1
1x2=2	2x2=4
1x3=3	2x3=6	3x3=9
...

Agent: Here is the 9x9 multiplication table:
1x1=1
1x2=2	2x2=4
1x3=3	2x3=6	3x3=9
...
```

---

## 6.9 Hands-On Exercises

### Exercise 1: Add a Time Tool (Difficulty: Easy)

Add a tool that gets the current time:

```python
# Tip
from datetime import datetime

def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
```

### Exercise 2: Add a Translation Tool (Difficulty: Easy)

Add a translation tool that translates between Chinese and English:

```python
# Tip: you can use the LLM itself to translate
def translate(text: str, target_lang: str) -> str:
    # Call the LLM to translate
    ...
```

### Exercise 3: Add Safety Mechanisms (Difficulty: Medium)

Add a safety sandbox to the code executor:
1. Forbid network requests (`import requests`, `urllib`, etc.)
2. Forbid file-system operations (`open()`, the `os` module, etc.)
3. Limit memory usage

Tip: you can use the `preexec_fn` parameter of `subprocess` to restrict the child process's permissions.

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: datetime.now().isoformat(); even with no parameters, write a clear description.
- **Ex2**: Parameters text + target_lang; without a real translation API, mock with a dictionary first — the point is schema and dispatch.
- **Ex3**: preexec_fn can set resource limits (resource.setrlimit), but an import blacklist is not a real sandbox — see the pitfalls in 6.10; use container-level isolation in production.

</details>


---

## 6.10 Pitfalls

**Trap 1: Vague tool descriptions make the model pick the wrong tool or pass wrong arguments**

The `description` and parameter docs are the model's only basis for deciding. Spell out "when to use it, when not to, and the argument format" — that beats adding more tools.

**Trap 2: Feeding raw tool results straight back into the context**

One search can return thousands of words; a few rounds eat the whole attention budget. Truncate or summarize before appending — see tool-result clearing in Chapter 10.

**Trap 3: Treating "subprocess + timeout" as a security sandbox**

This chapter's `execute_python_code` runs code via `subprocess.run` with only a 30-second timeout; the code still runs with the current user's permissions and can read/write files and access the network. Untrusted code needs process/container-level isolation and least privilege — see the security checklist in Chapter 18.

**Trap 4: Forgetting to return results with `role="tool"`**

The OpenAI-compatible format requires a paired tool message for every `tool_call_id`; omitting or deleting it errors out (same pitfall as in Chapter 10).

## 6.11 Summary

In this chapter we studied the Agent's tool system in depth:

| Topic | Core content |
|--------|---------|
| **How Function Calling works** | The LLM emits structured instructions; your code executes them |
| **JSON Schema** | The standard format for tool definitions |
| **Built-in tools** | Code executor, file operations |
| **Custom tools** | Search, database queries |
| **Tool descriptions** | `description` is the key to the LLM understanding a tool |
| **Tool chains** | The ReAct loop orchestrates multi-tool combinations automatically |

Key points:
1. **Write good descriptions and the LLM uses tools correctly** — spend time polishing `description`
2. **Pick the right granularity** — too coarse is inflexible, too fine makes selection harder
3. **Tool chains are orchestrated by ReAct** — no need to design the flow by hand
4. **Safety first** — code execution and file operations both need proper restrictions

---

## Next Chapter Preview

The Agent now has tools and can do a lot. But on complex tasks it sometimes "can't think straight" — it doesn't know what to do first or next, and it can't tell whether its answer is right.

In **Chapter 7: Teaching Agents to Plan**, we will:
- Learn the Plan-and-Solve pattern — make a plan first, then execute
- Implement reflection — the Agent checks and corrects itself
- Make the Agent calmer when facing complex tasks

---

> 📌 **2026 addendum**: the tool system you hand-wrote in this chapter (JSON Schema + mapping table + argument validation) now has a standard replacement — **MCP**.
> It folds all the glue code you wrote here into a protocol and SDK, and tools become reusable across frameworks and projects.
> Write it by hand once to feel the pain points, then read [Chapter 9: MCP — Plug-and-Play Tools](../09-mcp/README.en-US.md); you will appreciate what "standards" are worth.

---

> Previous: [Chapter 5: Giving Agents Memory](../05-agent-memory/README.en-US.md) | Next: [Chapter 7: Teaching Agents to Plan](../07-agent-planning/README.en-US.md)

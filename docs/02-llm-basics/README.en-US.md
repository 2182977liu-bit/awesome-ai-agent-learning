# Chapter 2: LLM Basics

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> **简体中文** | **English** (this page)

---

## 2.1 Starting with an Analogy

Before building an Agent, we need to understand the Agent's "brain" — the **large language model (LLM)**.

Imagine a huge library in front of you, holding almost all the text on the internet: books, papers, blogs, forum posts, news, code, Wikipedia… billions of pages in total.

Now imagine someone spent years reading all of it. Not merely "having read" it, but truly understanding the logic, grammar, and knowledge inside, and even learning to reason and create.

That person is the LLM.

When you ask it a question, it gives you the most reasonable answer based on "everything it has read". It is not searching for an answer; it "understands your question" and then "generates" a new answer.

That is the essence of an LLM: **a super AI that has read massive amounts of text and learned to understand and generate human language.**

---

## 2.2 What Is an LLM

An **LLM (Large Language Model)** is an AI model trained on large-scale text data that can understand and generate human language.

Breaking the name down:

- **Large**: the model has a huge number of parameters, usually billions to hundreds of billions. More parameters generally means a "smarter" model.
- **Language**: it is trained specifically on human language and supports Chinese, English, and many other languages.
- **Model**: an AI system that learns patterns from data through mathematical methods.

### Common LLMs

| Model | Developer | Strengths |
|---------|--------|------|
| GPT-4o / GPT-4o-mini | OpenAI | Strong all-round capability, mature ecosystem |
| Claude 3.5 | Anthropic | Excellent long-text understanding, good safety |
| DeepSeek-V3 | DeepSeek | Open-source Chinese model, extremely cost-effective |
| Qwen (通义千问) | Alibaba Cloud | Chinese model, strong Chinese-language ability |
| GLM-4 | Zhipu AI | Open-source Chinese model, strong multimodal ability |
| Llama 3 | Meta | Open-source benchmark, active community |

> **Good news**: most of these models provide OpenAI-compatible APIs. Once you learn to call one, the rest follow the same pattern.

---

## 2.3 The Core Capabilities of an LLM

What can an LLM actually do? There are four main capabilities:

### 1. Text Generation

This is the most basic capability. Give it an opening and it continues the article; give it a topic and it writes a complete blog post.

```
Input: Write a short poem about spring
Output: The spring breeze combs the willows green,
        Fine rain blushes the petals red.
        The swallows are back early this year,
        Peach and plum blossoms fill the garden.
```

### 2. Following Instructions

An LLM can accurately understand your intent and complete tasks as requested. If you ask it to "explain quantum mechanics in words a primary-school student can understand", it will avoid technical jargon.

```
Input: Explain what a black hole is in one sentence
Output: A black hole is like a super vacuum cleaner in the universe — not even light can escape its gravity.
```

### 3. Logical Reasoning

An LLM has a degree of reasoning ability: it can analyze problems and derive conclusions.

```
Input: Ming is 3 years older than Hong. Hong is 10 this year. How old is Ming?
Output: Hong is 10, and Ming is 3 years older, so Ming is 10 + 3 = 13 years old.
```

### 4. Code Generation

An LLM can write, explain, and debug code in mainstream languages such as Python, JavaScript, and Java.

```
Input: Write a Python function that checks whether a number is prime
Output:
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True
```

---

## 2.4 How to Call an LLM API

Enough theory — let's write code! We will call an LLM API and have the AI answer our question.

### 2.4.1 Setting Up the Environment

First, install the OpenAI Python SDK:

```bash
pip install openai
```

> **Note**: we call it the "OpenAI SDK", but it supports every service that follows the OpenAI API format, including Chinese models such as DeepSeek and Qwen.

### 2.4.2 Your First LLM Call

Create a file `chat.py` with the following code:

```python
"""
Chapter 2 example: calling the LLM API
Works with OpenAI / DeepSeek / Qwen and other compatible endpoints
"""
import os
from openai import OpenAI

# ============================================================
# Step 1: configure the API client
# ============================================================
# Read the configuration from environment variables, falling back to defaults.
# You can set the environment variables like this:
#   Option 1 (temporary): export API_KEY="your-api-key"
#   Option 2 (in code):   replace the default values below directly
client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),       # replace with your API key
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),  # API endpoint
)

# ============================================================
# Step 2: build the conversation messages
# ============================================================
# messages is a list; each element is a dict with role and content.
# There are three roles:
#   - "system":    the system prompt, setting the AI's role and behavior rules
#   - "user":      the user's message
#   - "assistant": the AI's reply (provides context in multi-turn conversations)
messages = [
    {"role": "system", "content": "You are a helpful AI assistant."},
    {"role": "user", "content": "What is an AI Agent? Explain in one sentence."},
]

# ============================================================
# Step 3: call the LLM
# ============================================================
response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),  # model name
    messages=messages,                          # the list of conversation messages
    temperature=0.7,                            # creativity (0-2, higher = more creative)
)

# ============================================================
# Step 4: read and print the result
# ============================================================
# response.choices is a list; each element is one possible reply.
# We usually take the first one (choices[0]).
answer = response.choices[0].message.content
print(answer)
```

### 2.4.3 How to Run It

```bash
# Option 1: use environment variables (recommended)
export API_KEY="sk-your-actual-api-key"
export BASE_URL="https://api.deepseek.com/v1"    # DeepSeek users
export MODEL="deepseek-chat"                      # DeepSeek model name
python chat.py

# Option 2: edit the default values in the code
# Replace "your-api-key" with your real API key
python chat.py
```

### 2.4.4 Expected Output

```
An AI Agent is an intelligent system that can autonomously perceive its environment, make decisions, and use tools to execute tasks.
```

> **Note**: LLM output is stochastic, so your exact wording may differ, but the meaning should be similar.

### 2.4.5 Configuration Reference for Different Platforms

| Platform | BASE_URL | MODEL | Get an API Key |
|------|----------|-------|-------------|
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` | [platform.openai.com](https://platform.openai.com) |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` | [platform.deepseek.com](https://platform.deepseek.com) |
| Qwen | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-turbo` | [dashscope.console.aliyun.com](https://dashscope.console.aliyun.com) |
| Zhipu AI | `https://open.bigmodel.cn/api/paas/v4` | `glm-4-flash` | [open.bigmodel.cn](https://open.bigmodel.cn) |

> **Money-saving tip**: if you are just learning, DeepSeek or Qwen are recommended — they are very cheap, and new users usually get a free quota.

---

## 2.5 Prompt Engineering Basics

A **prompt** is the "instruction" you give the LLM. Writing good prompts is the key skill for getting the most out of an LLM. This is called **prompt engineering**.

Here are the three most practical techniques:

### Technique 1: Role Setting (System Prompt)

Give the LLM a clear role and its answers become more professional and precise.

```python
"""
Example: setting a role through the system prompt
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

# An answer with no role setting
response_normal = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "user", "content": "What is the difference between Python and JavaScript?"},
    ],
)
print("[Plain answer]")
print(response_normal.choices[0].message.content)
print()

# An answer with a role setting — a senior backend engineer
response_expert = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {
            "role": "system",
            "content": "You are a senior software architect with 20 years of experience. "
                       "Analyze questions from the perspective of technical architecture, "
                       "use professional but accessible language, and give practical advice.",
        },
        {"role": "user", "content": "What is the difference between Python and JavaScript?"},
    ],
)
print("[Expert answer]")
print(response_expert.choices[0].message.content)
```

**Comparison**: without a role, the LLM gives a generic comparison; with a role, it analyzes deeply from an architect's perspective and gives a more substantive answer.

### Technique 2: Few-Shot Prompting

Give the LLM a few "examples" so it follows your format. This is especially useful when you need a specific output format.

```python
"""
Example: few-shot prompting
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {
            "role": "system",
            "content": "You are a sentiment analysis assistant. Judge the sentiment of a user review "
                       "and reply with only \"positive\" or \"negative\".",
        },
        # Provide a few examples (few-shot)
        {"role": "user", "content": "This product is great, highly recommended!"},
        {"role": "assistant", "content": "positive"},
        {"role": "user", "content": "Poor quality, I returned it, never buying again."},
        {"role": "assistant", "content": "negative"},
        {"role": "user", "content": "It's okay, nothing special."},
        {"role": "assistant", "content": "positive"},
        # Now let the LLM judge a new review
        {"role": "user", "content": "The packaging was damaged and support was rude. Bad review!"},
    ],
)

print(response.choices[0].message.content)
# Expected output: negative
```

**Key point**: with just 2–3 examples, the LLM accurately grasps the output format and judgment criteria you want.

### Technique 3: Chain of Thought

Have the LLM "think step by step" instead of jumping straight to the answer. This significantly improves accuracy on complex reasoning tasks.

```python
"""
Example: chain of thought
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

question = (
    "A shop is running a 20% off sale, and an item originally costs 250 yuan. "
    "Ming has a membership card that gives an extra 10% off the discounted price. "
    "How much does Ming pay for the item?"
)

# Without chain of thought — answer directly
response_direct = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {"role": "user", "content": question + "\nPlease give the answer directly."},
    ],
)
print("[Direct answer]")
print(response_direct.choices[0].message.content)
print()

# With chain of thought — reason step by step
response_cot = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=[
        {
            "role": "user",
            "content": question + "\nPlease think step by step and show the calculation.",
        },
    ],
)
print("[Chain-of-thought answer]")
print(response_cot.choices[0].message.content)
```

**Expected output**:

```
[Chain-of-thought answer]
Let's calculate step by step:

1. First, the original price is 250 yuan
2. The shop gives 20% off, so the discounted price = 250 × 0.8 = 200 yuan
3. Ming's membership card gives an extra 10% off that price
4. The final price = 200 × 0.9 = 180 yuan

So Ming pays 180 yuan for the item.
```

> **Why does chain of thought work?** Just like when we do math, writing out the steps makes mistakes less likely than writing only the answer. The same holds for an LLM: "thinking step by step" helps it organize its reasoning.

---

## 2.6 Multi-Turn Conversations

In real applications we usually need multi-turn conversations. An LLM is "stateless" by itself (it does not remember previous turns), so we have to send the history along with each request:

```python
"""
Example: multi-turn conversation
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)

# Keep a message list holding the full conversation history
messages = [
    {"role": "system", "content": "You are a programming mentor who explains technical concepts in simple language."},
]

# First turn
messages.append({"role": "user", "content": "What is a function?"})
response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=messages,
)
assistant_reply = response.choices[0].message.content
print(f"AI: {assistant_reply}\n")

# Add the AI's reply to the message list as well (important!)
messages.append({"role": "assistant", "content": assistant_reply})

# Second turn — the AI can remember what was discussed before
messages.append({"role": "user", "content": "Can you give me an everyday-life example?"})
response = client.chat.completions.create(
    model=os.getenv("MODEL", "gpt-4o-mini"),
    messages=messages,
)
print(f"AI: {response.choices[0].message.content}")
```

**Key point**: every API call must send the complete conversation history, including the AI's earlier replies. That is why it is called a "message list" rather than a "single message".

---

## 2.7 Hands-On Exercises

Your turn! Complete the following exercises:

### Exercise 1: Role Play

Modify the code in section 2.4.2 so the LLM answers "What is an AI Agent" while playing these roles:

1. **A primary-school teacher**: explain in words a young pupil can understand
2. **A science-fiction novelist**: describe it in imaginative language
3. **A technical architect**: analyze it in depth from a technical angle

Tip: you only need to change the `system` content in `messages`.

### Exercise 2: A Few-Shot Classifier

Write a program that uses few-shot prompting to classify news articles (tech / sports / entertainment / finance). Provide at least three examples, then have it classify a new article.

### Exercise 3: A Chain-of-Thought Calculator

Use chain-of-thought prompting to have the LLM solve a complex word problem. Compare the results of "answer directly" and "think step by step".

> **Tip**: the more complex the problem, the clearer the advantage of chain of thought. Try this one:
> "Hua has 15 apples. He gives Ming one third of the total, then gives Hong half of what is left, and finally buys 4 more. How many apples does Hua have now?"

---

## 2.8 Pitfall Records

In practice you may run into the following common problems. Here is how to defuse them in advance:

### Pitfall 1: Wrong API Key

```
Error: AuthenticationError: Incorrect API key provided
```

**Cause**: the API key is wrong or not set.

**Fix**:
1. Check that the API key was copied in full (no leading or trailing spaces)
2. Confirm the environment variable is set correctly: `echo $API_KEY`
3. Confirm the API key is activated (some platforms require a top-up before use)

### Pitfall 2: Wrong Model Name

```
Error: ModelNotFound: The model 'gpt-4' does not exist
```

**Cause**: the model name is misspelled or the model is unavailable.

**Fix**:
1. Check the platform's documentation for the list of available models
2. Note that model names are case-sensitive
3. Confirm your account has permission to use that model

### Pitfall 3: Network Timeout

```
Error: APITimeoutError: Request timed out
```

**Cause**: an unstable network connection or a slow API service.

**Fix**:
1. Check your network connection
2. If you use a proxy, make sure it is configured correctly
3. Set a longer timeout in the code:
```python
client = OpenAI(
    api_key="your-api-key",
    base_url="https://api.openai.com/v1",
    timeout=60.0,  # set the timeout to 60 seconds
)
```

### Pitfall 4: Empty Output

```
Symptom: response.choices[0].message.content is None
```

**Cause**: the model may have triggered content filtering, or the request parameters are wrong.

**Fix**:
1. Check whether the input contains sensitive information
2. Try a different model
3. Check `response.choices[0].finish_reason`; if it is `content_filter`, the output was filtered

### Pitfall 5: Costs Higher Than Expected

**Cause**: LLM APIs are billed by "token", and both input and output count.

**Money-saving tips**:
1. Use a cheap, small model while developing and debugging (e.g. `gpt-4o-mini`, `deepseek-chat`)
2. Control the `max_tokens` parameter to avoid overly long replies
3. Use caching to avoid repeated calls

---

## 2.9 Summary

In this chapter we learned:

- **What an LLM is**: a super AI that has read massive amounts of text and learned to understand and generate human language
- **Core capabilities**: text generation, following instructions, logical reasoning, code generation
- **Calling an LLM API**: with the OpenAI-compatible SDK, a single call is all it takes
- **Three prompt-engineering techniques**:
  - Role setting (system prompt): have the AI play an expert
  - Few-shot prompting: teach the AI the format with examples
  - Chain of thought: have the AI think step by step
- **Multi-turn conversation**: keep context continuous by maintaining a message list
- **Common pitfalls**: API key errors, model names, network timeouts, and so on

---

## Next Chapter Preview

You now know how to use an LLM, but that is only the Agent's "brain". A complete Agent also needs "hands" (tools), "memory", and "strategy".

In **Chapter 3: The Core Components of an Agent**, we will:
- Learn the four core components: brain, tools, memory, planning
- Learn the Function Calling mechanism — letting an LLM call external tools
- Understand the ReAct pattern — how an Agent "thinks while acting"
- See what a complete Agent architecture looks like

See you in the next chapter!

---

> Previous: [Chapter 1: What Is an AI Agent](../01-what-is-agent/README.en-US.md) | Next: [Chapter 3: The Core Components of an Agent](../03-agent-components/README.en-US.md)

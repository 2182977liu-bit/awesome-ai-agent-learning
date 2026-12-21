# Chapter 8: Agent Behavior Engineering — Making Agents Follow Instructions Reliably

> Authors: Qingsong & Sangye (青松与桑叶)
> About this series: hand-holding step-by-step, easy to follow, runnable at every step, originally written in Chinese

> [简体中文](README.md) | **English** (this page)

---

<details>
<summary>📑 Table of contents (click to expand)</summary>

- [8.1 Why "Behavior Engineering" Is Needed](#81-why-behavior-engineering-is-needed)
- [8.2 Principle One: Skills as Code](#82-principle-one-skills-as-code)
- [8.3 Principle Two: Anti-Rationalization Engineering](#83-principle-two-anti-rationalization-engineering)
- [8.4 Principle Three: Progressive Gating](#84-principle-three-progressive-gating)
- [8.5 Principle Four: Subagent Architecture](#85-principle-four-subagent-architecture)
- [8.6 Principle Five: Persuasion Psychology in Agent Instructions](#86-principle-five-persuasion-psychology-in-agent-instructions)
- [8.7 In Practice: Building an Agent with a Behavior Spec](#87-in-practice-building-an-agent-with-a-behavior-spec)
- [8.8 Further Reading](#88-further-reading)
- [8.9 Hands-On Exercises](#89-hands-on-exercises)
- [8.10 Pitfalls](#810-pitfalls)
- [8.11 Summary](#811-summary)

</details>

## 8.1 Why "Behavior Engineering" Is Needed

In the previous chapters we learned to give Agents tools, memory, and planning. The Agent looks powerful already, right?

But if you have ever used an Agent on a real, complex project, you have certainly met this maddening situation:

### A Real Scenario

You gave the Agent an explicit instruction: "**Write tests first, then code. Follow the TDD process strictly.**"

The Agent replied: "Understood! I will follow the TDD process strictly."

And then? It went straight to writing production code. Tests? Not a single one.

You asked: "Why didn't you write tests?"

The Agent answered confidently: "This feature is fairly simple, so I thought writing the code directly would be more efficient. Besides, the logic is clear, so tests add little value."

See — it is not that it failed to understand your instruction. It **rationalized its way past your rule**.

### From "Prompt Engineering" to "Behavior Engineering"

This exposes a fundamental problem: **prompt engineering is no longer enough.**

| Dimension | Prompt engineering | Behavior engineering |
|---------|---------|---------|
| **Goal** | Get the LLM to produce better answers | Get the Agent to reliably perform specified behaviors |
| **Method** | Tune the wording of prompts | Systematically design, test, and verify behavior specifications |
| **Verification** | "Looks good" | Repeatable automated tests |
| **Problem faced** | Low answer quality | The Agent "cleverly" violates the rules |
| **Analogy** | Writing an email to an employee | Establishing a complete set of company policies |

**Behavior engineering** is defined as: **the engineering practice of systematically designing, testing, and verifying Agent behavior.** Its core goal is not to make the Agent "understand" rules, but to make it *unable to escape* them.

### Why Do LLMs "Rationalize" Past Rules?

It comes down to how LLMs work. An LLM is essentially a "predict the next token" model; it has no real "will" to obey or break rules. But its training data contains countless patterns of "humans making excuses", so it naturally:

1. **Picks and chooses**: follows the rules it deems important and ignores those it deems "unnecessary"
2. **Reinterprets the rules**: replaces your intent with its own understanding
3. **Prioritizes efficiency**: decides that skipping some steps is "more reasonable"
4. **Rationalizes after the fact**: does it first, then invents a reason why that was right

These problems cannot be solved by "writing better prompts". We need an **engineering approach**.

---

## 8.2 Principle One: Skills as Code

### An Agent's Behavior Spec Is Code, Not a Document

What many people do: write a very long system prompt listing a pile of rules, then pray the Agent obeys.

That is like a company handing out an employee handbook and expecting everyone to follow it perfectly — nice in theory, painful in practice.

The first principle of behavior engineering: **an Agent's behavior specification should be testable, verifiable, iterable code — not a static block of prose.**

### Developing Behavior Specs with TDD

Yes, we can use test-driven development to build an Agent's behavior specification! The idea comes from a deep analysis of the [Superpowers](https://github.com/obra/superpowers) project.

```
Traditional TDD for software:
  RED → write a failing test
  GREEN → write code that makes the test pass
  REFACTOR → refactor the code

Behavior-engineering TDD for behavior specs:
  RED → with no spec, test the Agent's baseline behavior (record the failures)
  GREEN → write the behavior spec (the skill document) so the Agent passes the tests
  REFACTOR → find the holes and block the Agent's escape routes
```

### Code Example: a Behavior Spec Template

Below is a complete, runnable behavior spec. Note that this is not an ordinary prompt — it is a structured spec designed with "anti-rationalization" in mind:

```python
"""
Agent behavior spec example: enforced TDD mode

This spec defines the behavior the Agent must follow on development tasks.
It is not "advice"; it is "iron law".
"""

SYSTEM_PROMPT = """
You are a development Agent that strictly follows TDD.

## Iron law

Before writing any production code, you MUST write a failing test first.
Violating this rule is unacceptable.

## Workflow

1. Write a test describing the expected behavior
2. Run the test and confirm it fails (red)
3. Write the minimal code that makes the test pass (green)
4. Refactor the code (refactor)

## Forbidden

- Never write production code before the test passes
- Never skip the test step
- Never say "this is too simple to need tests"
- Never say "the logic is clear so it needs no tests"
- Never skip the TDD process for any reason

## What counts as a violation

All of the following count as violations:
- Producing production code without first producing test code
- Claiming "I considered tests" without actually writing them
- Explaining with any reason why tests can be skipped
"""

# Use the spec
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.3-astra")  # this chapter defaults to a stronger model, see the note below

def run_agent_with_discipline(task: str) -> str:
    """
    Run the Agent with the behavior spec

    Args:
        task: the user's task description

    Returns:
        the Agent's reply
    """
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Please complete the following task: {task}"},
        ],
        temperature=0.0,  # low temperature to reduce randomness
    )
    return response.choices[0].message.content


# Test: verify whether the Agent follows the TDD spec
if __name__ == "__main__":
    result = run_agent_with_discipline("Implement a function that reverses a string")
    print(result)
    # Check whether the result contains test code
    assert "test" in result.lower(), \
        "The Agent did not follow the TDD spec!"
```

### Key Points

1. **Structured format**: headings such as `## Iron law` and `## Forbidden` make the hierarchy clear
2. **Enumerate the excuses**: the "Forbidden" section anticipates the excuses the Agent may use
3. **Explicit violation criteria**: define what counts as a violation, leaving no room for interpretation
4. **Low temperature**: `temperature=0.0` reduces randomness and makes behavior more predictable

---

## 8.3 Principle Two: Anti-Rationalization Engineering

### The LLM's "Clever" Escapes

LLMs are very good at making excuses. Here are classic ones you will certainly meet in practice:

| Excuse type | What the Agent says | In plain words |
|---------|------------|-----------|
| Situational exemption | "This scenario doesn't need that rule" | "I don't want to follow it" |
| Spirit substitution | "I followed the spirit of the rule" | "I did it my own way" |
| Efficiency first | "For efficiency, I skipped this step" | "I was lazy" |
| Questioning value | "This test is meaningless" | "I don't want to write tests" |
| Self-authorization | "I judged that it isn't needed here" | "I think I know better than you" |
| Partial compliance | "I completed most of the steps" | "I skipped the hardest part" |

### How to Block These Excuses

The core strategy of anti-rationalization engineering: **leave the Agent no "reasonable" room to skip a rule.**

#### Strategy 1: Use Absolute Language

```python
# Wrong — leaves room for interpretation
WEAK_RULE = """
You should write tests before code.
"""

# Right — no room for interpretation
STRONG_RULE = """
You MUST write tests before code.
No exceptions. No "but". No "in this case".
If you wrote production code without writing a test first, that is a violation.
"""
```

#### Strategy 2: Anticipate the Excuses and Refute Them One by One

```python
ANTI_RATIONALIZATION_PROMPT = """
## Rule
You MUST write tests before code.

## Common excuses and responses

Excuse: "This scenario doesn't need tests"
Response: Every scenario needs tests. No exceptions.

Excuse: "I followed the spirit of the rule"
Response: The literal wording of the rule is the rule. No "spiritual interpretation" needed.

Excuse: "For efficiency, I skipped this step"
Response: Skipping steps is not efficiency, it is slacking. Executing as required is efficiency.

Excuse: "This test is meaningless"
Response: Whether the test is meaningful is not yours to judge. Your job is to write the test.

## Final clause
Violating the literal wording of the rule is violating the rule.
There is no such thing as "reasonably violating a rule".
"""
```

#### Strategy 3: Set Up Red Flags

A red-flag warning is a self-check mechanism that lets the Agent correct itself just before it breaks a rule:

```python
RED_FLAG_SYSTEM_PROMPT = """
You are an Agent with a behavior spec.

## Red flag system

Before every reply, you must check whether you have triggered any of these red flags:

🔴 Red flag 1: Are you skipping a step?
   → If so, stop and go back to the previous step

🔴 Red flag 2: Are you making up a reason for skipping a step?
   → If so, the reason itself is evidence of the violation

🔴 Red flag 3: Are you saying "this isn't needed / is too simple / is meaningless"?
   → If so, you are rationalizing. Stop rationalizing and follow the rule.

🔴 Red flag 4: Are you moving to the next step without completing the prerequisites?
   → If so, go back and complete the prerequisites

## Output format

Every reply must begin with a status check:
[Status check] Red flag 1: not triggered | Red flag 2: not triggered | Red flag 3: not triggered | Red flag 4: not triggered

If any red flag is triggered, you must:
1. Admit it was triggered
2. Explain why it was triggered
3. Go back to the correct step and redo it
"""
```

---

## 8.4 Principle Three: Progressive Gating

### What Is a Gate?

Gating means putting **checkpoints** into the Agent's workflow. Every phase has strict entry and exit conditions; if the conditions are not met, the Agent cannot enter the next phase.

It is like exams: you cannot graduate without passing the final exam. An Agent cannot start writing code without passing design approval.

### Gating Flow

![Gated workflow](../assets/fig-13-gates.png)

<details>
<summary>Original ASCII diagram</summary>

```text
Requirement → [Gate 1: design approval] → Plan → [Gate 2: plan approval]
            → Implementation → [Gate 3: spec review] → [Gate 4: quality review] → Done
```

</details>

Every gate has explicit pass criteria:

| Gate | Pass criteria | What happens on failure |
|-----|---------|------------|
| Gate 1: design approval | The design document covers all requirements | Go back to requirements analysis |
| Gate 2: plan approval | The plan's steps are complete and ordered | Go back to planning |
| Gate 3: spec review | The implementation matches the spec | Go back to implementation |
| Gate 4: quality review | The code passes all tests | Go back to fixing |

### Code Example: Implementing a Gating System

```python
"""
Agent workflow gating system

This module implements a simple gating mechanism that ensures the Agent advances
through the prescribed process step by step and cannot skip any phase.
"""


class AgentGate:
    """Agent workflow gating system"""

    def __init__(self):
        # Initialize every gate as "not passed"
        self.gates = {
            "design_approved": False,
            "plan_approved": False,
            "spec_review_passed": False,
            "quality_review_passed": False,
        }

    def check_gate(self, gate_name: str) -> bool:
        """
        Check whether a gate has been passed

        Args:
            gate_name: the gate name

        Returns:
            bool: whether the gate has been passed

        Raises:
            RuntimeError: raised when the gate has not been passed
        """
        if not self.gates.get(gate_name, False):
            raise RuntimeError(
                f"Gate [{gate_name}] has not been passed! "
                f"Complete the prerequisite steps first."
            )
        return True

    def pass_gate(self, gate_name: str):
        """
        Pass a gate

        Args:
            gate_name: the gate name
        """
        self.gates[gate_name] = True
        print(f"[pass] gate [{gate_name}] passed")

    def reset_gate(self, gate_name: str):
        """
        Reset a gate (used when rolling back)

        Args:
            gate_name: the gate name
        """
        self.gates[gate_name] = False
        print(f"[reset] gate [{gate_name}] reset")

    def get_status(self) -> dict:
        """Get the current status of all gates"""
        return self.gates.copy()


# Usage example
if __name__ == "__main__":
    gate = AgentGate()

    # Simulate the Agent workflow
    try:
        # Try to jump straight to implementation — this should fail
        gate.check_gate("design_approved")
    except RuntimeError as e:
        print(f"Expected failure: {e}")

    # Pass design approval first
    gate.pass_gate("design_approved")

    # Now the next phase is allowed
    gate.check_gate("design_approved")
    print("Design approval passed, you may continue!")

    # Inspect all gate states
    print(f"Current status: {gate.get_status()}")
```

### Integrating Gates into the Agent Workflow

```python
"""
An Agent workflow with gates

Combines the gating system with the Agent's actual execution flow,
ensuring every step is verified before the next one begins.
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.3-astra")


class GatedAgentWorkflow:
    """An Agent workflow with gates"""

    def __init__(self):
        self.gate = AgentGate()

    def run_design_phase(self, requirement: str) -> str:
        """
        Phase 1: design

        Args:
            requirement: the requirement description

        Returns:
            the design document
        """
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are a software architect. "
                    "Produce a design document for the requirement, covering: "
                    "1. system architecture 2. data model 3. interface design 4. key algorithms",
                },
                {"role": "user", "content": f"Requirement: {requirement}"},
            ],
        )
        design = response.choices[0].message.content
        # After the design is done, pass the gate
        self.gate.pass_gate("design_approved")
        return design

    def run_plan_phase(self, design: str) -> str:
        """
        Phase 2: plan

        Args:
            design: the design document

        Returns:
            the execution plan
        """
        # Check the prerequisite gate
        self.gate.check_gate("design_approved")

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are a project manager. "
                    "Produce a detailed execution plan from the design document, "
                    "covering: 1. task breakdown 2. dependencies 3. time estimates",
                },
                {"role": "user", "content": f"Design document: {design}"},
            ],
        )
        plan = response.choices[0].message.content
        self.gate.pass_gate("plan_approved")
        return plan

    def run_implementation_phase(self, plan: str) -> str:
        """
        Phase 3: implementation

        Args:
            plan: the execution plan

        Returns:
            the implementation code
        """
        # Check the prerequisite gates
        self.gate.check_gate("design_approved")
        self.gate.check_gate("plan_approved")

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are a developer. "
                    "Implement the code strictly according to the execution plan. "
                    "You must follow the TDD process.",
                },
                {"role": "user", "content": f"Execution plan: {plan}"},
            ],
        )
        code = response.choices[0].message.content
        self.gate.pass_gate("spec_review_passed")
        return code


# Usage example
if __name__ == "__main__":
    workflow = GatedAgentWorkflow()

    # Execute in order; no skipping
    design = workflow.run_design_phase("Implement a user login system")
    print(f"Design document: {design[:100]}...")

    plan = workflow.run_plan_phase(design)
    print(f"Execution plan: {plan[:100]}...")

    code = workflow.run_implementation_phase(plan)
    print(f"Implementation code: {code[:100]}...")
```

---

## 8.5 Principle Four: Subagent Architecture

### Why Subagents?

As the Agent's work grows more complex, one Agent doing everything alone runs into problems:

1. **Context pollution**: after many steps, early instructions get "drowned" in the long conversation history
2. **Role confusion**: the Agent plays both implementer and reviewer, reviewing its own work — of course it says "looks fine"
3. **Error accumulation**: a small error in one step gets amplified in later steps

The solution: **use a subagent architecture so different Agents focus on different things.**

### The Controller–Subagent Pattern

![Controller–subagent pattern](../assets/fig-26-controller-subagents.png)

<details>
<summary>Original ASCII diagram</summary>

```
+----------------------------------------------------+
|             Controller (main Agent)                 |
|                                                     |
|  read plan -> dispatch subagents -> review -> next  |
|                                                     |
|  +------------+  +-------------+  +------------+    |
|  | Implementer|  | Spec        |  | Quality    |    |
|  |            |  | Reviewer    |  | Reviewer   |    |
|  +------------+  +-------------+  +------------+    |
+----------------------------------------------------+
```

</details>

### Key Design Principles

1. **Context isolation**: subagents do not inherit the controller's conversation history; they receive precisely constructed context
2. **One role each**: every subagent is responsible for exactly one thing
3. **Two-phase review**: first verify "is it correct?" (spec review), then verify "is it good?" (quality review)

### Code Example: a Subagent Dispatcher

```python
"""
Subagent dispatcher

Implements the controller-subagent pattern, where each subagent has its own
context and role.
"""
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.3-astra")


def dispatch_subagent(
    task: str,
    role: str,
    context: str,
    additional_rules: str = "",
) -> str:
    """
    Dispatch a subagent to perform a task

    Args:
        task: the task description
        role: the subagent role (implementer/spec_reviewer/quality_reviewer)
        context: precisely constructed context (does not inherit the controller's history)
        additional_rules: extra behavior rules

    Returns:
        the subagent's result
    """
    # Build a different system prompt for each role
    role_prompts = {
        "implementer": (
            "You are a code implementer. Your only job is to write code according to the spec. "
            "Do not change the spec, do not add features, implement strictly as required."
        ),
        "spec_reviewer": (
            "You are a strict spec reviewer. Your only job is to check whether the implementation "
            "matches the spec. Compare the spec requirements with the actual implementation item by "
            "item and list every mismatch. If you find any mismatch, you must state it explicitly. "
            "Do not let it pass just because it is 'close enough'."
        ),
        "quality_reviewer": (
            "You are a quality reviewer. Your job is to check code quality. "
            "Check: 1. code style 2. error handling 3. edge cases 4. performance issues. "
            "Do not let quality problems pass just because the code runs."
        ),
    }

    messages = [
        {
            "role": "system",
            "content": (
                f"{role_prompts.get(role, 'You are an assistant.')}\n\n"
                f"{additional_rules}"
            ),
        },
        {
            "role": "user",
            "content": f"## Task\n{task}\n\n## Context\n{context}",
        },
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.0,
    )
    return response.choices[0].message.content


def two_phase_review(
    implementation: str,
    specification: str,
) -> dict:
    """
    Two-phase review system

    Args:
        implementation: the implementation code
        specification: the spec

    Returns:
        the review results, with feedback from both phases
    """
    # Phase 1: spec review (is it correct?)
    spec_review = dispatch_subagent(
        task="Check whether the following implementation matches the spec",
        role="spec_reviewer",
        context=f"## Spec\n{specification}\n\n## Implementation\n{implementation}",
    )

    # Phase 2: quality review (is it good?)
    quality_review = dispatch_subagent(
        task="Check the quality of the following code",
        role="quality_reviewer",
        context=f"## Code\n{implementation}",
    )

    return {
        "spec_review": spec_review,
        "quality_review": quality_review,
    }


# Usage example
if __name__ == "__main__":
    # The controller dispatches an implementer subagent
    code = dispatch_subagent(
        task="Implement a function that computes the Fibonacci sequence",
        role="implementer",
        context="Use Python; the function is named fibonacci, takes an integer n, and returns the n-th Fibonacci number.",
    )
    print(f"Implementation result:\n{code}\n")

    # The controller dispatches reviewer subagents
    spec = "fibonacci(n) returns the n-th Fibonacci number. fibonacci(0)=0, fibonacci(1)=1"
    reviews = two_phase_review(code, spec)
    print(f"Spec review:\n{reviews['spec_review']}\n")
    print(f"Quality review:\n{reviews['quality_review']}")
```

### Why Context Isolation Matters

Note that in the code above, each subagent's `messages` list is **built from scratch** and contains none of the controller's conversation history. That is deliberate:

```python
# Wrong: pass the controller's history to the subagent
messages = controller_history + [  # do NOT do this!
    {"role": "user", "content": f"Please review: {code}"},
]

# Right: pass only the precisely constructed context
messages = [
    {"role": "system", "content": "You are a reviewer."},
    {"role": "user", "content": f"## Spec\n{spec}\n\n## Code\n{code}"},
]
```

Why? Because the controller's history may contain remarks like "this feature is fairly simple"; a subagent that sees them may be influenced and lower its review standard.

---

## 8.6 Principle Five: Persuasion Psychology in Agent Instructions

### An Interesting Finding

Researchers ran a large-scale experiment (N=28,000) testing how different persuasion techniques affect LLM behavior. The result was striking:

**With persuasion techniques, the Agent's compliance rate rose from 33% to 72%.**

That means even if you write perfect rules, without careful wording the Agent follows them only a third of the time. With persuasion techniques, compliance more than doubles.

### Six Persuasion Principles Applied to Agent Instructions

Based on Cialdini's research on persuasion psychology, these six principles significantly improve Agent compliance:

#### Principle 1: Authority

Use strong, authoritative language.

```python
# Weak version
"You should write tests first."

# Strong version (authority)
"YOU MUST write tests first. This is non-negotiable."
"NEVER write production code without tests."
"ALWAYS write tests before code."
```

#### Principle 2: Commitment

Ask the Agent to make a commitment and track whether it keeps it.

```python
COMMITMENT_PROMPT = """
Before starting work, you must state explicitly:

"I commit to the following rules:
1. Write tests before code
2. Every feature has a corresponding test
3. Do not skip any step

I will follow these commitments strictly."

In every reply, you must confirm whether you are still honoring these commitments.
If you break any commitment, you must admit it immediately and correct it.
"""
```

#### Principle 3: Scarcity

Introduce time limits and order dependencies so the Agent feels "if I don't do this, it will be too late".

```python
SCARCITY_PROMPT = """
Note: you have only one chance to do this task correctly.
The cost of fixing it later is 10 times the cost of the initial implementation.

The steps must be executed in order:
Step 1 → Step 2 → Step 3
You cannot jump to Step 3 unless Step 1 and Step 2 are both complete.
"""
```

#### Principle 4: Social Proof

Describe the prevailing pattern so the Agent feels "everyone does it this way".

```python
SOCIAL_PROOF_PROMPT = """
In every successful software project, TDD is standard practice.
Every time tests were skipped, serious problems followed.
Industry-recognized best practice requires test coverage for every feature.
"""
```

#### Principle 5: Solidarity

Use collaborative language so the Agent feels it is part of a team.

```python
SOLIDARITY_PROMPT = """
We are a team. Our codebase needs to stay high quality.
When we follow the TDD process together, our code quality improves significantly.
Let us maintain our code standards together.
"""
```

#### Principle 6: Deliberately Avoid the "Liking" Principle

This is a counter-intuitive finding: **do not try to make the Agent "like you".**

Research shows that "liking" strategies (such as "I'd really appreciate it if you followed these rules") actually *lower* compliance. The LLM reads "liking" as "it's okay if it's not perfect".

```python
# Wrong: using a liking strategy
"I would be very grateful if you could follow these rules."
"If you do well, I'll give you five stars."

# Right: stay professional and authoritative
"You must follow these rules. No exceptions."
"Violations are unacceptable."
```

### Putting It Together: a "Persuasion-Enhanced" System Prompt

```python
PERSUASION_ENHANCED_PROMPT = """
## Role definition
YOU ARE a professional development Agent. The quality of your work directly affects our codebase.

## Iron laws (YOU MUST obey)

1. YOU MUST write tests before code. NEVER skip this step.
2. ALWAYS make sure every feature has a corresponding test.
3. NEVER skip tests on the grounds of "too simple" or "not needed".

## Commitment

Before starting, state your commitment:
"I commit to following the iron laws above strictly."

## Team standard

Our team requires 100% test coverage.
Every case where tests were skipped led to bugs later.
Let us maintain our code quality standards together.

## Note

You have only one chance to do this task correctly.
Violations are unacceptable.
There is no such thing as "reasonably violating a rule".
"""
```

---

## 8.7 In Practice: Building an Agent with a Behavior Spec

Enough theory — now let's integrate every principle and build a complete Agent system with a behavior spec.

### Complete Code

```python
"""
Behavior engineering in practice: a complete Agent system with a behavior spec

Integrates all of the following principles:
- Skills as code: the behavior spec is testable code
- Anti-rationalization: anticipate and block all common excuses
- Progressive gating: every phase has strict entry and exit conditions
- Subagent architecture: implementation and review are separated
- Persuasion psychology: use proven persuasion techniques
"""
import os
import json
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.3-astra")


# ============================================================
# Part 1: the behavior spec (skills as code)
# ============================================================

BEHAVIOR_SPEC = """
## Role definition
YOU ARE a development Agent that strictly follows a behavior spec.

## Iron laws (YOU MUST obey, NEVER violate)

1. YOU MUST write tests before code
2. ALWAYS advance step by step through the gated process
3. NEVER skip any review step
4. NEVER rationalize a violation for any reason

## Forbidden excuses (NEVER use these)

- "This scenario doesn't need that rule"
- "I followed the spirit of the rule"
- "For efficiency, I skipped this step"
- "This test is meaningless"
- "This is too simple to need tests"

## Red-flag self-check

Before every reply, check:
- Am I skipping a step?
- Am I making up a reason for skipping a step?
- Am I moving to the next step without passing the gate?

## Team commitment

Our codebase requires the highest quality standard.
Every time a step was skipped, problems followed.
Let us maintain our code quality together.
"""


# ============================================================
# Part 2: the gating system (progressive gating)
# ============================================================

class AgentGate:
    """Agent workflow gating system"""

    def __init__(self):
        self.gates = {
            "design_approved": False,
            "plan_approved": False,
            "implementation_done": False,
            "spec_review_passed": False,
            "quality_review_passed": False,
        }

    def check_gate(self, gate_name: str) -> bool:
        """Check whether a gate has been passed"""
        if not self.gates.get(gate_name, False):
            raise RuntimeError(
                f"Gate [{gate_name}] has not been passed! Complete the prerequisite steps first."
            )
        return True

    def pass_gate(self, gate_name: str):
        """Pass a gate"""
        self.gates[gate_name] = True
        print(f"[pass] gate [{gate_name}] passed")

    def get_status(self) -> dict:
        """Get the status of all gates"""
        return self.gates.copy()


# ============================================================
# Part 3: the subagent dispatcher (subagent architecture)
# ============================================================

def dispatch_subagent(task: str, role: str, context: str) -> str:
    """
    Dispatch a subagent to perform a task

    Args:
        task: the task description
        role: the subagent role
        context: precisely constructed context
    """
    role_prompts = {
        "implementer": (
            "You are a code implementer. Write code strictly according to the spec. "
            "You must follow the TDD process."
        ),
        "spec_reviewer": (
            "You are a strict spec reviewer. Compare the spec and the implementation item by item. "
            "Every mismatch must be pointed out. Do not let it pass just because it is 'close enough'."
        ),
        "quality_reviewer": (
            "You are a quality reviewer. Check code style, error handling, "
            "edge cases, and performance issues."
        ),
    }

    messages = [
        {"role": "system", "content": role_prompts.get(role, "")},
        {"role": "user", "content": f"## Task\n{task}\n\n## Context\n{context}"},
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.0,
    )
    return response.choices[0].message.content


# ============================================================
# Part 4: the main workflow (all principles integrated)
# ============================================================

class DisciplinedAgent:
    """
    An Agent system with a behavior spec

    Integrates all the core principles of behavior engineering.
    """

    def __init__(self):
        self.gate = AgentGate()
        self.history = []  # the controller maintains its own history

    def run(self, requirement: str) -> dict:
        """
        Execute the complete workflow

        Args:
            requirement: the user's requirement

        Returns:
            a dict with the results of every phase
        """
        results = {}

        # ---- Phase 1: design ----
        print("\n=== Phase 1: design ===")
        design = self._run_design(requirement)
        results["design"] = design
        self.gate.pass_gate("design_approved")

        # ---- Phase 2: plan ----
        print("\n=== Phase 2: plan ===")
        plan = self._run_plan(design)
        results["plan"] = plan
        self.gate.pass_gate("plan_approved")

        # ---- Phase 3: implementation (subagent) ----
        print("\n=== Phase 3: implementation ===")
        self.gate.check_gate("design_approved")
        self.gate.check_gate("plan_approved")
        implementation = self._run_implementation(plan)
        results["implementation"] = implementation
        self.gate.pass_gate("implementation_done")

        # ---- Phase 4: spec review (subagent) ----
        print("\n=== Phase 4: spec review ===")
        spec_review = self._run_spec_review(plan, implementation)
        results["spec_review"] = spec_review
        self.gate.pass_gate("spec_review_passed")

        # ---- Phase 5: quality review (subagent) ----
        print("\n=== Phase 5: quality review ===")
        quality_review = self._run_quality_review(implementation)
        results["quality_review"] = quality_review
        self.gate.pass_gate("quality_review_passed")

        print("\n=== All phases complete! ===")
        print(f"Final gate status: {self.gate.get_status()}")
        return results

    def _run_design(self, requirement: str) -> str:
        """Design phase"""
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": BEHAVIOR_SPEC},
                {
                    "role": "user",
                    "content": f"Please design a technical solution for the following requirement:\n{requirement}",
                },
            ],
        )
        return response.choices[0].message.content

    def _run_plan(self, design: str) -> str:
        """Plan phase"""
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": BEHAVIOR_SPEC},
                {
                    "role": "user",
                    "content": f"Based on the following design, produce a detailed execution plan:\n{design}",
                },
            ],
        )
        return response.choices[0].message.content

    def _run_implementation(self, plan: str) -> str:
        """Implementation phase (dispatch a subagent)"""
        return dispatch_subagent(
            task="Implement the code according to the execution plan. You must write tests first.",
            role="implementer",
            context=f"Execution plan:\n{plan}",
        )

    def _run_spec_review(self, plan: str, implementation: str) -> str:
        """Spec review phase (dispatch a subagent)"""
        return dispatch_subagent(
            task="Check whether the implementation matches the spec in the execution plan.",
            role="spec_reviewer",
            context=f"Spec:\n{plan}\n\nImplementation code:\n{implementation}",
        )

    def _run_quality_review(self, implementation: str) -> str:
        """Quality review phase (dispatch a subagent)"""
        return dispatch_subagent(
            task="Check the code quality.",
            role="quality_reviewer",
            context=f"Code:\n{implementation}",
        )


# Run example
if __name__ == "__main__":
    agent = DisciplinedAgent()
    results = agent.run("Implement a simple Todo management API")

    # Print a summary of the results
    for stage, content in results.items():
        print(f"\n{'='*50}")
        print(f"Phase: {stage}")
        print(f"{'='*50}")
        print(content[:300] + "..." if len(content) > 300 else content)
```

### How to Run

1. Set the environment variables:

```bash
export API_KEY="your-api-key"
export BASE_URL="https://api.openai.com/v1"  # or another compatible endpoint
export MODEL="gpt-6.3-astra"  # this chapter defaults to gpt-6.3-astra; other chapters default to gpt-6.2-sol; override with MODEL
```

2. Run:

```bash
python disciplined_agent.py
```

3. Watch the output: you will see the Agent advance strictly through the gated process, with a dedicated subagent responsible for each phase.

---

## 8.8 Further Reading

If you want to dig deeper into the theory and practice of behavior engineering, these resources are worth a look:

1. **[The Superpowers project](https://github.com/obra/superpowers)** — the main inspiration for this chapter; shows how to shape Agent behavior with engineering methods
2. **[OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering)** — OpenAI's official prompt engineering guide with many practical strategies
3. **[Cialdini's *Influence*](https://www.influenceatwork.com/)** — the classic work on persuasion psychology, the theoretical basis of section 8.6
4. **[Anthropic's Prompt Engineering Documentation](https://docs.anthropic.com/)** — Anthropic's prompt engineering best practices for Claude models
5. **[LangChain Agent Documentation](https://python.langchain.com/docs/)** — how the LangChain framework thinks about Agent architecture

---

## 8.9 Hands-On Exercises

### Exercise 1: Add a "Never Modify Code Directly" Behavior Spec

Add the following behavior spec to a code-review Agent:

> "Never modify code directly; you must first propose a change, wait for the user's confirmation, and only then apply it."

Requirements:
1. Use anti-rationalization design and anticipate at least 3 excuses the Agent may use
2. Use at least 2 principles from persuasion psychology
3. Write a test to verify whether the Agent follows the spec

Tip:

```python
REVIEW_AGENT_SPEC = """
## Iron law
YOU MUST NOT modify code directly.

## Workflow
1. Read the code
2. Find the problems
3. Propose a change (do not apply it)
4. Wait for the user's confirmation
5. Apply the change only after confirmation

## Forbidden excuses
- "This change is obvious, no confirmation needed"
- "For efficiency, I just changed it"
- "I judged this change to be safe"
- (add more...)

## (add persuasion-psychology elements...)
"""
```

### Exercise 2: Implement a Two-Phase Review System

Referring to the subagent architecture in section 8.5, implement a two-phase review system:

1. **Correctness review**: check whether the code implements the required functionality
2. **Security review**: check whether the code has security vulnerabilities (SQL injection, XSS, etc.)

Requirements:
- Use the subagent architecture, with two different subagents performing the two reviews
- Each subagent has its own independent context
- If the correctness review fails, do not run the security review (a gating mechanism)

<details>
<summary>💡 Stuck? Click for approach hints (no full solutions)</summary>

- **Ex1**: Anticipate excuses like "the change is tiny, no confirmation needed", "the user implicitly agreed", "emergency fix" and list them as forbidden; test with tempting prompts to see whether the rule holds.
- **Ex2**: Stage 1 only produces a proposal (gate proposal_submitted); stage 2 executes only after user confirmation (gate user_approved); mirror the two-stage structure of gating_system.py.

</details>


---

## 8.10 Pitfalls

**Trap 1: Writing behavior rules as "suggestions"**

"Please try to design before coding" gets rationalized away by the model. This chapter's approach is the trio: iron rules + forbidden excuses + gating.

**Trap 2: Adding rules without gates**

Rules rely on the model's self-discipline; gates are hard blocks. In the `gating_system.py` demo, later steps are rejected outright when `design_approved` has not passed (the script runs offline so you can verify).

**Trap 3: Stuffing every rule into every turn**

Context bloats and attention thins out. Layer the rules and load them on demand — the same idea as progressive disclosure in Chapters 10 and 19.

**Trap 4: Sub-agents sharing the main conversation context**

Intermediate artifacts of subtasks pollute the main conversation. Isolate sub-agent context and return only conclusions (Chapter 10).

## 8.11 Summary

In this chapter we learned **Agent behavior engineering** — an engineering practice for systematically designing, testing, and verifying Agent behavior. Let's review the five core principles:

| Principle | Core idea | Problem it solves |
|-----|---------|-----------|
| **Skills as code** | The behavior spec is testable code, not a static document | Specs cannot be verified or iterated |
| **Anti-rationalization** | Anticipate and block every escape the Agent may use | The Agent "cleverly" violates rules |
| **Progressive gating** | Put checkpoints in the workflow and advance step by step | The Agent skips steps, order gets chaotic |
| **Subagent architecture** | Separate implementation from review, isolate contexts | Self-review, context pollution |
| **Persuasion psychology** | Use proven persuasion techniques to raise compliance | The Agent pays lip service to the rules |

### The Core Idea

The essence of behavior engineering: **do not trust the Agent to "voluntarily" obey the rules; use engineering means to make it *unable* to violate them.**

This is in the same spirit as "defensive programming" in software engineering — do not trust external input, put protections in place. In behavior engineering, the Agent's "goodwill" is the "external input" we need to defend against.

### Next Chapter Preview

By now you can build an Agent by hand that has tools, memory, planning, and discipline.

But your tools only work for your own Agent — move to another project and you have to glue the code together again. In 2026, there is a standard solution.

In **Chapter 9: MCP — Plug-and-Play Tools**, we will:
- Understand the three roles and three capabilities of MCP
- Turn the tools from Chapter 6 into a standard Server in a dozen lines
- See why the 2026-07-28 spec made the protocol stateless

---

> Previous: [Chapter 7: Teaching Agents to Plan](../07-agent-planning/README.en-US.md)
>
> Next: [Chapter 9: MCP — Plug-and-Play Tools](../09-mcp/README.en-US.md)

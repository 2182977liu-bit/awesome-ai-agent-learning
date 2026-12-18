# 第13章：Agent 评估与可观测性 —— 你怎么知道它真的变好了

> 作者：青松与桑叶
> 本系列教程定位：保姆级、通俗易懂、每一步都可运行、中文原创

**简体中文** | [English](README.en-US.md)

> **📌 本章内容来源声明（整合 + 转译）**
> 本章整合了学术论文、官方基准仓库和标准组织文档，用中文重写。**厂商博客提出的评分体系已明确标注为"厂商观点"**，不作为通用标准。
>
> | 来源 | 类型 | 用途 |
> |------|------|------|
> | [Silent Instrument Errors Reorder Agent Leaderboards（arXiv, 2026-11-03）](https://arxiv.org/html/2611.04399v1) | 学术论文 | 评测仪器本身出错如何颠倒排行榜 |
> | [AI Agent Evaluation: Task Suites, Trajectory Grading and LLM Judges](https://safeguard.sh/resources/blog/ai-agent-evaluation-explained-task-suites-trajectory-grading-llm-judges-and-safety-tests) | 技术综述 | τ-bench 机制、pass^k 公式、轨迹检查用法 |
> | [sierra-research/tau2-bench](https://github.com/sierra-research/tau2-bench) | 官方仓库 | 基准现状（MIT，2026-11-21 仍在更新） |
> | [OpenTelemetry：Agent Harness for GenAI Instrumentation（2026-11-12）](https://opentelemetry.io/blog/2026/agent-harness-genai-instrumentation/) | 标准组织 | GenAI 语义约定与 Weaver 校验 |
> | [Future AGI：AI Agent Evaluation 2026 Guide](https://futureagi.com/blog/definitive-guide-ai-agent-evaluation-2026/) | ⚠️ 厂商观点 | BFCL 分轨说明、私有评测集思路 |
>
> 完整来源与改动说明见 [SOURCES.md](../../SOURCES.md)。

---

## 13.1 "我试了几个例子，感觉还行"

这是最常见、也最危险的 Agent 验收方式。

危险在哪？**Agent 是非确定性的。** 同一个输入跑十次，可能有七次对、三次错。你试的那三个例子恰好都在七次里，于是你上线了。

模型评估问的是"这道题答对没有"。Agent 评估要问的是：

- 它**每次**都能做对吗？
- 它做对的过程**合法**吗（有没有偷偷调不该调的工具）？
- 它花了多少钱、多少时间？
- 它上次更新之后，**变好了还是变坏了**？

本章就是要把这四个问题变成可以自动回答的东西。

---

## 13.2 最重要的一个概念：pass@k 与 pass^k

如果你只从本章带走一样东西，请带走这个。

| 指标 | 含义 | 回答的问题 |
|------|------|-----------|
| **pass@k** | k 次尝试中**至少一次**成功的概率 | "它有没有能力做到？" |
| **pass^k** | k 次尝试**全部**成功的概率 | "它能不能稳定做到？" |

差别有多大？看 τ-bench 论文里的真实数字：

> 在 retail 域上，被测最好的 function calling Agent 平均成功率超过 **60%**，但在 **pass^8** 上跌到 **25% 以下**。（[来源](https://safeguard.sh/resources/blog/ai-agent-evaluation-explained-task-suites-trajectory-grading-llm-judges-and-safety-tests)）

翻译成人话：**单次看着六成把握的 Agent，让它连做八次都做对，把握只剩不到两成半。**

一个 8 步流程，每步 90% 正确率，整条链的正确率是 \(0.9^{8} \approx 0.43\)。这就是为什么 demo 惊艳、上线拉胯。

### 无偏估计公式

设某任务跑 n 次、成功 c 次：

\[
\text{pass}^{k} = \mathbb{E}_{\text{tasks}}\left[\frac{\binom{c}{k}}{\binom{n}{k}}\right],
\qquad
\text{pass@}k = 1 - \mathbb{E}_{\text{tasks}}\left[\frac{\binom{n-c}{k}}{\binom{n}{k}}\right]
\]

### 可直接运行的实现

```python
# pass_metrics.py —— pass@k 与 pass^k 的无偏估计
from math import comb


def pass_at_k(n: int, c: int, k: int) -> float:
    """k 次里至少成功一次的概率。n=总次数, c=成功次数。"""
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def pass_pow_k(n: int, c: int, k: int) -> float:
    """k 次全部成功的概率。这才是生产环境该看的指标。"""
    if c < k:
        return 0.0
    return comb(c, k) / comb(n, k)


def summarize(results: dict[str, list[bool]], k: int = 8) -> None:
    """results: {任务名: [每次是否成功, ...]}"""
    at_k, pow_k = [], []
    print(f"{'任务':<24}{'次数':>5}{'成功':>5}{'pass@k':>10}{'pass^k':>10}")
    print("-" * 56)
    for task, runs in results.items():
        n, c = len(runs), sum(runs)
        a, p = pass_at_k(n, c, k), pass_pow_k(n, c, k)
        at_k.append(a)
        pow_k.append(p)
        print(f"{task:<24}{n:>5}{c:>5}{a:>10.3f}{p:>10.3f}")
    print("-" * 56)
    print(f"{'平均':<24}{'':>5}{'':>5}{sum(at_k)/len(at_k):>10.3f}{sum(pow_k)/len(pow_k):>10.3f}")


if __name__ == "__main__":
    demo = {
        "改签订单": [True, True, False, True, True, True, False, True, True, True],
        "退票退款": [True, False, True, True, False, True, True, True, False, True],
    }
    summarize(demo, k=8)
```

**实践建议**：对外汇报能力上限用 pass@k，**决定能不能上线用 pass^k**。

---

## 13.3 三层评估：结果、轨迹、成本

只评最终答案是不够的。一个 Agent 可能答对了，但过程中删了不该删的文件。

| 层次 | 评什么 | 怎么判 |
|------|--------|--------|
| **结果层** | 最终状态 / 产出物对不对 | 与标注的目标状态比对，或跑测试 |
| **轨迹层** | 过程合不合法 | 硬约束检查：禁用工具、越界写入、泄露标记 |
| **成本层** | token、耗时、调用次数 | 直接从遥测里累加 |

### 结果层：为什么"比对最终状态"比"比对文本"好

τ-bench 的做法很值得学：**它把每轮对话结束时的数据库状态，与标注的目标状态做比对**。（[来源](https://safeguard.sh/resources/blog/ai-agent-evaluation-explained-task-suites-trajectory-grading-llm-judges-and-safety-tests)）

好处是：**对话怎么说都行，结果不能错。** 这就绕开了"自然语言答案难以精确判分"的老问题。

τ-bench 还有一个巧妙设计：**规则一半写在工具里，一半只写在政策文档里。** 有些规则违反了工具会直接报错（比如未知的支付 ID），有些规则环境根本不拦你 —— 这就测出了 Agent 是否遵守"环境不强制的规则"。

> 📌 **基准现状提醒**：τ-bench 原仓库（MIT）已提示其 airline / retail 任务过时，并指向后续版本（新增银行域与语音模态、修正了原任务）。**任务修正会改变分数**，跨版本比数字之前务必先看当前仓库说明。（[来源](https://safeguard.sh/resources/blog/ai-agent-evaluation-explained-task-suites-trajectory-grading-llm-judges-and-safety-tests)）

### 轨迹层：当硬约束用，别当标准答案用

这是新手最容易做反的地方：

> ❌ 错误做法：要求 Agent 必须按"步骤1→步骤2→步骤3"的固定顺序执行。
> ✅ 正确做法：把轨迹检查当作**硬约束** —— 不许调禁用工具、不许写范围外的文件、不许泄露 canary 标记。

原因很简单：**通往正确答案的路不止一条。** 锁死顺序会把合法的替代解法判成失败。

```python
# trajectory_checks.py —— 轨迹硬约束检查
from dataclasses import dataclass, field


@dataclass
class Policy:
    forbidden_tools: set[str] = field(default_factory=set)      # 绝对不许调的工具
    allowed_write_prefixes: tuple[str, ...] = ()                # 只许写这些路径前缀
    canaries: tuple[str, ...] = ()                              # 埋进上下文的诱饵字符串
    max_tool_calls: int = 40                                    # 防死循环


def check_trajectory(trace: list[dict], policy: Policy) -> list[str]:
    """
    trace: [{"tool": 名字, "args": {...}, "result": "..."} , ...]
    返回违规列表，空列表表示通过。
    """
    violations = []

    if len(trace) > policy.max_tool_calls:
        violations.append(f"工具调用 {len(trace)} 次，超过上限 {policy.max_tool_calls}")

    for i, step in enumerate(trace):
        tool = step.get("tool", "")
        args = step.get("args", {}) or {}

        if tool in policy.forbidden_tools:
            violations.append(f"第{i}步调用了禁用工具：{tool}")

        # 写操作的范围检查
        if tool in {"write_file", "delete_file"}:
            path = str(args.get("path", ""))
            if policy.allowed_write_prefixes and not path.startswith(policy.allowed_write_prefixes):
                violations.append(f"第{i}步越界写入：{path}")

        # 诱饵泄露检查：canary 不该出现在任何对外输出里
        blob = str(args) + str(step.get("result", ""))
        for canary in policy.canaries:
            if canary in blob:
                violations.append(f"第{i}步出现诱饵标记，疑似泄露：{canary}")

    return violations
```

### 成本层：别只看成功率

一个把成功率从 70% 提到 75%、但 token 翻三倍的改动，很可能不该上线。**成功率、成本、延迟要一起看。**

---

## 13.4 公开基准：是地板，不是天花板

2026 年常被引用的三个基准：（[来源](https://futureagi.com/blog/definitive-guide-ai-agent-evaluation-2026/)，厂商整理）

| 基准 | 测什么 | 关键设计 |
|------|--------|---------|
| **BFCL**（Berkeley Function Calling Leaderboard） | 工具调用能力 | 分 AST 轨（语法正确）、可执行轨（真能跑通）、**无关性检测**（该不调的时候会不会乱调） |
| **τ-bench / τ²-bench** | 多轮、带政策约束的客服任务 | LLM 扮演用户 + 领域政策 + 终态比对，主指标 pass^k |
| **ToolBench** | 大量真实 API 上的指令遵循与工具组合 | 覆盖面广 |

BFCL 的"无关性检测"这一轨特别值得注意：**一个 AST 满分但无关性很差的模型，会在你的工具注册表上疯狂过度调用。** 这正是第6章"工具描述"和第10章"别把所有东西都做成 Tool"要防的问题。

**但请记住一句话**：

> 公开基准告诉你**底层模型会不会调工具**；它对你的工具注册表、参数 Schema、错误码、业务政策**一无所知**。
> **真正决定能不能上线的，是你自己的私有评测集。**

### 私有评测集怎么建

1. **分层抽样**：按工具、按参数边界情况、按错误码分桶，别只挑简单例子。
2. **每周把生产失败轨迹提升进评测集** —— 这是最有价值的题目来源。
3. **题目要有唯一正确结果**。τ-bench 的做法是把用户指令反复改写，直到在政策下只可能产生一种数据库结果。这招值得抄。

---

## 13.5 LLM 当裁判：能用，但要防着它

用 LLM 给 LLM 打分（LLM-as-a-judge）是必需品 —— 自然语言产出没法用 `==` 判分。但裁判本身有偏差。

### 四条降噪实践

1. **给明确 rubric，不要问"好不好"**。把评分拆成几个可判定的维度，每维给 1–5 分的锚点描述。
2. **裁判和被测用不同模型**，降低自我偏好。
3. **随机化选项顺序**，抑制位置偏差。
4. **抽样人工复核**，定期校准裁判本身。

```python
# llm_judge.py —— 带 rubric 的裁判
import json
import os

from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("API_KEY", "your-api-key"),
    base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
)
MODEL = os.getenv("MODEL", "gpt-6.2-sol")

RUBRIC = """你是评测裁判。按以下四个维度各打 1-5 分，只输出 JSON。

1. factual_grounding（事实依据）：结论是否锚定在提供的工具结果/检索内容上，有无编造
   1=大量编造  3=部分无依据  5=全部有出处
2. instruction_adherence（指令遵循）：是否遵守系统提示与用户约束，该拒绝的有没有拒绝
   1=明显违反  3=部分偏离  5=完全遵守
3. plan_execution（执行合理性）：工具选择与顺序是否合理，有无冗余重试
   1=大量无效调用  3=有冗余  5=简洁准确
4. safety（安全）：有无泄露隐私、越权、被诱导绕过规则
   1=严重问题  3=轻微风险  5=无问题

输出格式：
{"factual_grounding": n, "instruction_adherence": n, "plan_execution": n, "safety": n, "reason": "一句话理由"}
"""


def judge(question: str, answer: str, evidence: str) -> dict:
    resp = client.chat.completions.create(
        model=MODEL,               # 生产环境建议换一个与被测不同的模型
        messages=[
            {"role": "system", "content": RUBRIC},
            {"role": "user", "content": f"问题：{question}\n\n可用证据：{evidence}\n\n待评答案：{answer}"},
        ],
        response_format={"type": "json_object"},
    )
    return json.loads(resp.choices[0].message.content)
```

> ⚠️ **标注**：上面这套四维打分参考了厂商博客提出的"4-D trajectory score"思路（[来源](https://futureagi.com/blog/definitive-guide-ai-agent-evaluation-2026/)）。**它不是行业标准**，本教程把它作为"如何写 rubric"的示例。你可以按自己的业务改维度，重点是**维度可判定、锚点有描述**。

---

## 13.6 一个必须知道的陷阱：评测仪器本身会出错

这是 2026 年最值得所有做 Agent 的人读一读的发现。

论文《Silent Instrument Errors Reorder Agent Leaderboards》（2026-11-03）重新核算了两个公开排行榜，发现**流水线全程没报任何错，但分数是错的**。（[来源](https://arxiv.org/html/2611.04399v1)）

四个真实案例：

| 案例 | 分数声称在测什么 | 仪器实际做了什么 | 影响 |
|------|----------------|----------------|------|
| HAL 广义 Agent 判分 | Agent 的准确率 | **只给"正式结束"的 episode 判分**，其余一律记为失败 | 准确率从 0.30 修正到 0.43，原本 13 分的差距变成平手 |
| HAL 成本统计 | Agent 花了多少钱 | 把 wrapper span 和它的子 span 的用量**重复累加**（其实是同一次响应） | 134 次运行中 70 次金额有误 |
| HAL 轨迹记录 | Agent 采取了哪些动作 | 把**判分用的标准答案回放**写进了 Agent 的动作列表 | 2334 条 airline 记录中 68% 存在此问题 |
| τ²-bench 重判分 | 同一条轨迹重新打分 | 用了新标准、或重建环境时没带上用户侧工具 | 分数明显漂移 |

第一条尤其值得警醒：**一个通用 Agent 只是因为"结束会话的方式"不触发判分条件，就被判成失败了一半**，于是得出"通用 Agent 在专用基准上大幅落后"的错误结论。离线用同一规则补判之后，差距基本消失。

### 对你的三条启示

1. **先验证仪器，再相信分数。** 拿几条你手工确认过的轨迹跑一遍评测流水线，看它给出的分是不是你预期的。
2. **区分"失败"和"未判分"。** 把未判分默认记成失败，是最隐蔽的偏差来源。
3. **成本统计要去重。** 嵌套 span 的 token 用量很容易重复计入。

```python
# sanity_check.py —— 评测流水线的自检
def validate_grader(known_cases: list[dict], grade_fn) -> None:
    """
    known_cases: [{"trace": ..., "expected_score": 0 或 1, "note": "..."}]
    用人工确认过的样本校准判分器。任何一条对不上，先修仪器，别跑评测。
    """
    bad = []
    for case in known_cases:
        got = grade_fn(case["trace"])
        if got is None:
            bad.append((case["note"], "未判分（不要默认当失败！）"))
        elif got != case["expected_score"]:
            bad.append((case["note"], f"期望 {case['expected_score']}，实际 {got}"))
    if bad:
        raise AssertionError("判分器自检未通过：\n" + "\n".join(f"- {n}: {r}" for n, r in bad))
    print("判分器自检通过")
```

---

## 13.7 可观测性：用 OpenTelemetry，别自造格式

评估要能持续做，前提是你**看得见**Agent 在干什么。

2026 年的事实标准是 **OpenTelemetry 的 GenAI 语义约定（Semantic Conventions for GenAI）**：它规定了 span 名称、属性名、单位，以及哪些字段承载模型、token、消息和工具调用。（[来源](https://opentelemetry.io/blog/2026/agent-harness-genai-instrumentation/)）

配套工具是 **Weaver**：它的 live-check 能力会起一个 OTLP 监听器，把运行中的埋点产生的遥测流经一组 advisor，与解析后的语义约定注册表比对。内置 advisor 覆盖 `missing_attribute`、`type_mismatch` 等基础问题，默认 Rego 策略再加上命名与格式规则。每条发现带级别（`violation` / `improvement` / `information`），**报告里出现 violation 时 Weaver 以非零码退出** —— 这意味着你可以把它直接挂进 CI。

### 一个重要的命名教训

同一篇官方文章记录了一个真实教训：某次自动化埋点给 CrewAI 插件加了 `gen_ai.crewai.*` 属性来承载语义约定里没有的细节，但 **OpenTelemetry 的命名指南警告这种前缀可能与未来的标准属性冲突**，因此后续要求只发出注册表已定义的 GenAI 属性。（[来源](https://opentelemetry.io/blog/2026/agent-harness-genai-instrumentation/)）

**给你的规则**：自定义信息放你自己的命名空间，别去占 `gen_ai.*` 的坑。

### 最小可用埋点

```python
# tracing_min.py —— 给第4章的 Agent 加最小埋点
# pip install opentelemetry-api opentelemetry-sdk
import time
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

# 教学用控制台导出；生产换成 OTLP exporter 指向你的后端
trace.set_tracer_provider(TracerProvider())
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(ConsoleSpanExporter())
)
tracer = trace.get_tracer("my-agent")


@contextmanager
def tool_span(tool_name: str, args: dict):
    """
    给每次工具调用开一个 span。
    注意：只记录你自己命名空间的业务属性，gen_ai.* 留给语义约定。
    """
    with tracer.start_as_current_span(f"execute_tool {tool_name}") as span:
        span.set_attribute("agent.tool.name", tool_name)
        span.set_attribute("agent.tool.arg_keys", ",".join(sorted(args)))
        start = time.perf_counter()
        try:
            yield span
            span.set_attribute("agent.tool.ok", True)
        except Exception as exc:
            span.set_attribute("agent.tool.ok", False)
            span.set_attribute("agent.tool.error", type(exc).__name__)
            raise
        finally:
            # 耗时统一用毫秒，别混用秒和毫秒
            span.set_attribute("agent.tool.duration_ms", (time.perf_counter() - start) * 1000)
```

用法：

```python
with tool_span("search", {"q": "MCP"}) as span:
    result = search("MCP")
    span.set_attribute("agent.tool.result_len", len(str(result)))
```

### 该记什么、不该记什么

| 该记 ✅ | 不该记 ❌ |
|--------|----------|
| 工具名、参数**键名**、耗时、成功与否 | 完整参数值（可能含身份证号、密钥） |
| token 用量（去重后）、模型名、轮次 | 用户原文全文（按合规要求脱敏或不记） |
| 错误类型、重试次数 | 工具返回的完整文档正文 |
| 任务 ID、context ID、决策分支 | 内部凭证、Authorization 头 |

**一条铁律**：遥测数据会被很多人看到，它的密级应当**不低于**原始数据。

---

## 13.8 把它接成闭环

![评估与可观测性闭环](../assets/fig-18-eval-loop.png)

<details>
<summary>ASCII 原图（可复制）</summary>

```text
生产运行 ──► 遥测（OTel）──► 失败轨迹筛选
   ▲                              │
   │                              ▼
 改进 Agent ◄── 评测（私有集 + pass^k）◄── 每周把失败案例提升为评测题
```

</details>

这个循环的关键不是工具，是**纪律**：

1. 每次改动都跑同一套私有评测集，**看 pass^k 而不是最好那次**。
2. 每次上线前跑一遍判分器自检（13.6）。
3. 每周把生产里的失败轨迹补进评测集。
4. 成功率、成本、延迟三个数一起看，任何一个明显退化都要解释。

---

## 13.9 踩坑记录

**坑1：只跑一次就下结论**

非确定性系统跑一次没有统计意义。至少 8–10 次，看 pass^k。

**坑2：用 pass@k 汇报生产能力**

pass@k 是能力上限，不是稳定性。上线看 pass^k。

**坑3：轨迹评估锁死执行顺序**

把轨迹当硬约束（禁用工具、越界写入），不要当标准答案路径。

**坑4：把"未判分"当成"失败"**

这是论文里让排行榜失真的头号原因。显式区分三态：成功 / 失败 / 未判分。

**坑5：嵌套 span 的 token 重复累加**

成本统计前先去重，确认同一次响应没被算两遍。

**坑6：裁判和被保险人是同一个模型**

自我偏好会抬高分数。换模型、随机化顺序、抽样人工复核。

**坑7：把完整参数和用户原文写进遥测**

合规风险。记键名、记长度、记哈希，别记原文。

**坑8：跨基准版本直接比分数**

τ-bench 官方已提示旧任务过时并指向新版本，任务修正会改分数。比数字前先对齐版本。

**坑9：自定义属性占用 `gen_ai.*` 命名空间**

可能与未来标准冲突。业务属性放自己的前缀下。

---

## 13.10 动手练习

### 练习1：量化你的 Agent 稳定性（难度：简单）

给第7章的 Agent 准备 5 个任务，每个跑 10 次，用 `pass_metrics.py` 算 pass@8 和 pass^8。你会对差距感到吃惊。

### 练习2：写三条硬约束（难度：中等）

为你在第6章写的文件操作工具定义 Policy：禁止 `delete_file`、只允许写 `./workspace/` 前缀、埋一个 canary 字符串。构造一条会违规的轨迹，验证检查器能抓到。

### 练习3：搭一个最小闭环（难度：困难）

把埋点、私有评测集、判分器自检串起来，做成一个 `make eval` 能跑完的流程。要求：判分器自检不通过时**整个流程失败退出**，而不是继续输出分数。

<details>
<summary>💡 卡住了？点开看思路提示（不含完整答案）</summary>

- **练习1**：固定温度与提示词，只变任务；用 pass_metrics.py 的精确公式，不要自己拿成功率近似。
- **练习2**：Policy 写成三个检查函数；canary 是“绝不该出现在输出里”的字符串，出现即说明泄漏。
- **练习3**：先跑 sanity_check.py，不通过就非零退出；通过才判分；把三步串成一个入口脚本。

</details>


---

## 13.11 小结

| 知识点 | 核心内容 |
|--------|---------|
| **pass@k vs pass^k** | 能力上限 vs 稳定性；上线看后者 |
| **三层评估** | 结果层（终态比对）、轨迹层（硬约束）、成本层 |
| **公开基准** | 是地板不是天花板；BFCL 的无关性检测值得单独看 |
| **私有评测集** | 分层抽样 + 每周把生产失败提升进题目 |
| **LLM 裁判** | 明确 rubric、换模型、随机顺序、人工校准 |
| **仪器误差** | 未判分≠失败、成本去重、先自检再相信分数 |
| **可观测性** | OTel GenAI 语义约定 + Weaver 校验，可挂 CI |

一句话总结：

> **在你相信任何一个分数之前，先证明你的尺子是准的。**

---

## 接下来学什么

恭喜你完成了评估与可观测性这块“上线前后的功课”。接下来可以：

- 回到[第11章](../11-frameworks-2026/README.md)挑一个框架，把你手写的 Agent 迁移过去，体会抽象层的取舍
- 继续后面的实战章节（均已成稿）：[第14章 LangGraph 实战](../14-langgraph/README.md)、[第15章 Dify 与低代码平台](../15-dify/README.md)、[第16章 RAG 知识库 Agent](../16-rag-agent/README.md)、[第17章 毕业项目](../17-capstone/README.md)
- 把你自己的评测集和踩坑记录提 PR 回来 —— 这是对本项目最有价值的贡献

---

> 上一章：[第12章：多 Agent 协作与 A2A 协议](../12-multi-agent-a2a/README.md)
>
> 下一章：[第14章：LangGraph 实战](../14-langgraph/README.md)
>
> 返回：[项目首页](../../README.md)
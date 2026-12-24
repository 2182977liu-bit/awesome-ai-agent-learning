# Translation and Integration Statement (SOURCES)

The main body of this project is an **originally written Chinese** tutorial. In the November 2026 update, some newly added chapters were written as **translation + multi-source integration**: English primary sources were used as the factual basis, then reorganized and rewritten in Chinese, with the authors' own explanations, analogies, code, and exercises added.

This file explains, chapter by chapter: **which chapter is translated/integrated, what its sources are, what was changed, and which parts are original**.

> [简体中文](SOURCES.md) | **English** (this page)

---

## 1. Writing Principles

1. **Facts follow primary sources.** Protocol field names, enum values, version numbers, and dates are all checked against the official specification or official announcement; second-hand reviews are not trusted.
2. **Not a word-for-word translation.** The teaching structure, chapter organization, analogies, code comments, pitfall records, and hands-on exercises are all original; the technical facts of the originals were reorganized into this tutorial's existing body of knowledge (Chapters 1–8).
3. **Code was rewritten to fit this tutorial.** The sample code in the new chapters connects to the hand-written Agent interfaces from Chapters 4–7; it is not copied from the original examples.
4. **Vendor opinions are explicitly labeled.** Scoring systems and evaluation methodologies from vendor blogs are marked as "vendor opinion" and are not treated as industry standards.
5. **Verifiable data is measured by us.** Repository star counts, archive status, and last-push dates were measured by the authors through the GitHub API, with the measurement date noted.
6. **Conflicts are recorded honestly.** When a second-hand source conflicts with a primary source, the primary source is used and the conflict is noted in the text.

---

## 2. Chapter-by-Chapter Notes

### Chapter 9: MCP — Plug-and-Play Tools

- **Path**: `docs/09-mcp/README.md`
- **Nature**: translation + integration (multiple sources)
- **Sources**:

| Source | License / nature | What this chapter uses |
|------|----------|---------------|
| [The 2026-07-28 Specification](https://blog.modelcontextprotocol.io/posts/2026-07-28/) | Official MCP announcement | Stateless core, `server/discover`, `Mcp-Method` / `Mcp-Name` headers, `ttlMs` / `cacheScope`, MRTR with `input_required` / `inputResponses`, RFC 9207 `iss` validation, DCR → CIMD, the Tasks extension, the 12-month deprecation policy, the Tier 1 SDK list, download figures |
| [MCP official blog home](https://blog.modelcontextprotocol.io/) | Official MCP announcement | MCP was donated to AAIF under the Linux Foundation in 2025-12 |
| [Swift SDK reaches Tier 1](https://blog.modelcontextprotocol.io/posts/swift-sdk-tier-1/) · [Swift.org announcement](https://www.swift.org/blog/swift-sdk-for-mcp-reaches-1.0/) | Official MCP announcement / Swift.org | 2026-12-17: Swift SDK 1.0.0 promoted to Tier 1 (the seventh), 100% conformance on both 2025-11-25 and 2026-07-28; coverage of SEP-2575/2322/2549/2243; Tasks/Skills/Server Cards/MCP Apps extensions (first three Beta); SEP-2577 deprecates Roots/Sampling/Logging; the SDK does not validate inputSchema; requires Swift 6.2.3+; next spec planned 2027-03-30 |
| [Claude Code MCP events beta](https://claude.com/changelog/mcp-event-subscriptions-in-claude-code) · [companion docs](https://code.claude.com/docs/en/mcp) | Primary vendor announcement (Anthropic) | 2026-12-15: Claude Code v2.1.345+ subscribes to MCP server events as an opt-in beta (`CLAUDE_CODE_EXPERIMENTAL_MCP_EVENTS=1`, Pro/Max/Ultra); cited as a client-side adoption example of 2026-07-28 `subscriptions/listen`, **labeled vendor news / beta, not a protocol standard** |
| [TypeScript SDK v2.6.0 release](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/v2.6.0) · [1.32.3 release](https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/1.32.3) · [server CHANGELOG v2.6.0](https://github.com/modelcontextprotocol/typescript-sdk/blob/v2.6.0/packages/server/CHANGELOG.md) | Official MCP release / changelog | 2026-12-17: v2.6.0 lands Events (SEP-3415, the five `events/*` methods list / poll / stream / subscribe / unsubscribe, delivery preference webhook→push→poll), Tasks (`io.modelcontextprotocol/tasks`, `tasks.create(ctx)` / `waitFor`) and Skills (`extensions: [skills]`, `attach()` deprecated) as experimental APIs; 1.32.3 upgrade notes (compressed bodies 415, EventStore stream IDs become per-session UUIDs); **labeled experimental, not actually run** |
| [Python SDK v2.4.0 release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.0) · [v2.4.1 release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.1) · [1.30.1 release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v1.30.1) | Official MCP release | 2026-12-18 / 2026-12-21: v2.4.0 ships a batteries-included OAuth client (mcp.client.oauth, OAuthClientProvider deprecated), the Skills extension (SEP-2640, provisional, mcp[skills]), public extension points (SEP-3371, provisional) and middleware; v2.4.1 tightens JSON decoding, caps elicitation lists at 1,000 items, truncates logs at 4,096 chars; 1.30.1 is 1.x maintenance (-32603 generic error, issuer-bound tokens); **labeled provisional, not actually run** |
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | MIT | The Python 3.11+ requirement, `pip install "mcp[cli]"`, `from mcp.server import MCPServer`, `from mcp import Client`, `mcp dev` / `mcp run --transport streamable-http`, `result.structured_content` |
| [modelcontextprotocol/modelcontextprotocol](https://github.com/modelcontextprotocol/modelcontextprotocol) | See the repository | The specification repository reference |

- **Original parts**: the USB analogy and diagram for Host/Client/Server; the rule of thumb "a Tool changes the world, a Resource only describes it"; the complete code in 9.4 bridging MCP tools back into Chapter 4's ReAct loop; the explicit state-handle example; all pitfall records and the three exercises; the comparison table with Chapter 6.
- **Changes**: the official announcement is written for protocol implementers; this chapter reorganizes it into the teaching order "feel the pain by hand → what the standard solves → hands-on → how the spec evolved". The fields and semantics in the spec-evolution section were checked line by line against the original, with no inference added.

---

### Chapter 10: Context Engineering

- **Path**: `docs/10-context-engineering/README.md`
- **Nature**: translation + integration (multiple sources)
- **Sources**:

| Source | License / nature | What this chapter uses |
|------|----------|---------------|
| [Anthropic: Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Official Anthropic engineering blog | The attention budget and n² relations; the three big tools (compaction, structured note-taking, subagents); Claude Code keeping the five most recent files; the "maximize recall first, then optimize precision" tuning order; tool result clearing as the lightest compaction; subagents returning a 1000–2000 token summary; the intuition for choosing among the three |
| [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Official Anthropic engineering blog | The two failure modes (trying to finish everything at once, mistaking progress for completion); the two-role design of Initializer Agent + Coding Agent; `init.sh` / progress file / initial git commit; the definition of a "clean state" |
| [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | Official Anthropic documentation | Not telling the model about compaction makes it stop early; the tendency to overuse subagents and the suppression prompt |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | Apache-2.0 | Progressive disclosure: about 100 tokens of metadata, SKILL.md recommended under 5000 tokens, resources read on demand |

- **Original parts**: the analogy "context is a workbench, not a hard drive"; the table of what occupies the context; all of `clear_stale_tool_results` / `compact` / `ProgressNotes` / `run_subagent` / `should_compact` (written to match Chapter 5's message-list structure); the summary "write in detail, read in brief"; the suitable/not-suitable table for subagents; `BOOTSTRAP_PROMPT`; all pitfall records and the three exercises.
- **Changes**: the original is an engineering essay; this chapter splits it into four independently implementable tools, each with runnable code, and adds engineering details the original did not expand on (for example, in the OpenAI format every `tool_call_id` must be paired, so clearing replaces content instead of deleting messages).

---

### Chapter 11: The 2026 Agent Framework Landscape and How to Choose

- **Path**: `docs/11-frameworks-2026/README.md`
- **Nature**: multi-source integration + measured data
- **Sources**:

| Source | License / nature | What this chapter uses |
|------|----------|---------------|
| [LangChain: The best AI agent frameworks in 2026](https://www.langchain.com/resources/ai-agent-frameworks) | ⚠️ Official vendor (has a standpoint) | Framework categories; Deep Agents positioned as an agent harness; Microsoft Agent Framework as the unified successor to AutoGen + Semantic Kernel |
| [Splunk: Top Agent Frameworks To Use in 2026](https://www.splunk.com/en_us/blog/learn/agent-frameworks.html) | Technical media | LangGraph's positioning and the "chains cannot loop" motivation; MS Agent Framework's executor / superstep architecture and language support; OpenAI Agents SDK coming from Swarm, its three primitives, and the sandbox added in 2026-04; Google ADK 2.0 switching to a graph execution engine with the deepest A2A support |
| [BetterClaw: Best AI Agent Frameworks 2026 (2026-11-12)](https://www.betterclaw.io/blog/ai-agent-frameworks) | Technical media | Quick selection by scenario; **OpenAI Agent Builder retiring on 2026-11-30** and the official migration advice |
| [CannyForge: The State of Agent Frameworks — A 2026 Survey](https://cannyforge.dev/the-state-of-agent-frameworks-2026/) | Technical media | MCP support, model lock-in, and onboarding cost comparison |
| [Gamut: Best AI Agent Frameworks in 2026](https://www.gamut.so/blog/best-ai-agent-frameworks-2026) | Technical media | Language and license comparison; MCP making tool integrations portable |
| **GitHub API re-measurements (2026-12-18)** | First-hand data | All star counts, `archived` status, `pushed_at`, and license labels in the table |
| [LangGraph Releases (GitHub)](https://github.com/langchain-ai/langgraph/releases) · [PR #10282](https://github.com/langchain-ai/langgraph/pull/10282) · [#10221](https://github.com/langchain-ai/langgraph/pull/10221) | First-hand (official repository releases / PR bodies) | Publication dates and change entries for langgraph 1.3.0–1.3.6, langgraph-prebuilt 1.2.0, langgraph-checkpoint 4.4.0–4.4.2, langgraph-sdk 0.4.17, langgraph-cli 0.5.2; 1.3.5 (2026-12-18) ships with prebuilt 1.2.0, ToolNode names the tool call in the config (PR #10192); 1.3.6 (2026-12-22) ships with checkpoint 4.4.2, per-entry TranscriptChannel search text (#10282) and messages kept on channel switches (#10221), PyPI-measured checkpoint floor >=4.4.2 |
| [PyPI: langgraph](https://pypi.org/project/langgraph/) | First-hand (package metadata) | `requires_python` is `>=3.11` (same for langgraph / langgraph-checkpoint / langgraph-sdk); upload times of each version |
| [LangGraph PR #10137](https://github.com/langchain-ai/langgraph/pull/10137) · [#10138](https://github.com/langchain-ai/langgraph/pull/10138) · [#10089](https://github.com/langchain-ai/langgraph/pull/10089) · [#10110](https://github.com/langchain-ai/langgraph/pull/10110) | First-hand (official PR text) | Deprecation and planned removal versions for v3 event streaming and `client.threads.stream()`; TranscriptChannel's storage structure and errors; the `langgraph up` deprecation and billing notice |
| [LangChain docs: event-streaming migration guide](https://docs.langchain.com/oss/python/migrate/event-streaming) | First-hand (official docs) | The official replacement for v3 event streaming |

- **Original parts**: the "ask whether before which" selection framework; the scenario-based selection table; the three selection principles; the `check_repos.py` health-check script; the "hand-written Agent → framework" concept mapping table; all pitfall records and the three exercises.
- **Important editorial decisions**:
  - **We do not adopt** the precise scores from various outlets (such as 9.4 / 8.5). Those numbers have opaque methodology and are not comparable across articles; this chapter keeps only verifiable objective fields and qualitative judgments with a clear source, and explains this trade-off in the text.
  - The conclusion **AutoGen is archived** comes from the GitHub API's `archived=true`, not from a second-hand claim. The original README listed AutoGen as a recommended resource; this update reflects that.
  - The main repository name of Microsoft Agent Framework could not be hit directly via `microsoft/agent-framework` during this check, so the text and the resource table cite the **official documentation entry** and the verified `microsoft/agent-framework-go`, avoiding an unverified repository address.
  - **2026-12-16 added the `###` subsection "LangGraph 1.3 (December 2026): Three Things That Directly Affect Your Code" inside section 11.3**: only verifiable version facts are written (release records, PyPI `requires_python`, official PR text, the official migration guide). **The authors did not install and run it locally**, which the text states plainly; the `langgraph up` billing notice is labeled as a "vendor announcement", not an industry standard.
  - **2026-12-16 correction-review fix** (based on the `langgraph` 1.3.3 PyPI source `langgraph/pregel/main.py` and `langgraph/warnings.py`, and an actual run on Python 3.12 + langgraph 1.3.3): the original claim that every call "raises `LangGraphDeprecatedSinceV13`" was inaccurate — the source uses `warnings.warn(..., category=LangGraphDeprecatedSinceV13, stacklevel=2)`, so it emits a **warning** (a `DeprecationWarning` subclass), not an exception, and the call returns normally. Both the Chinese and English text now say "emits a warning" and note how to catch it in tests (`warnings.catch_warnings` / `pytest.warns`).

---

### Chapter 12: Multi-Agent Collaboration and the A2A Protocol

- **Path**: `docs/12-multi-agent-a2a/README.md`
- **Nature**: translation + integration (mainly the official specification)
- **Sources**:

| Source | License / nature | What this chapter uses |
|------|----------|---------------|
| [A2A Protocol Specification (official)](https://a2a-protocol.org/latest/specification/) | Official specification | The four design principles (including Opaque Execution); the three-layer structure with `spec/a2a.proto` as the authoritative definition; core objects and fields; **the nine TaskState enum values**; terminal tasks can no longer receive messages, interrupted states require the same taskId/contextId; `AUTH_REQUIRED` is not authorization; the `/.well-known/agent-card.json` discovery path and the three discovery methods; JWS signatures and the extended Card; the three protocol bindings; the list of core operations; the two legal streaming patterns; **the `A2A-Version` negotiation rules in §3.2.6 (Service Parameters) / §3.6 (Major.Minor only) and `VersionNotSupportedError`; the `Content-Type` requirements of §9.1 and §11.1; the v1.0 breaking changes in Appendix A (the `kind` discriminator removed, `extendedAgentCard` moved into `capabilities`)** |
| [A2A GitHub Releases](https://github.com/a2aproject/A2A/releases) | Official release record | Release dates of v1.0.0 (2026-03-12) and v1.0.1 (2026-05-28); measured through the GitHub API on 2026-12-15 |
| [Linux Foundation press release (2026-04-09)](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year) | Official press release | The 150+ supporting organizations and their names; SDKs expanded to five languages; the vertical/horizontal division of labor between MCP and A2A |
| [A2A joins AAIF (2026-08-27)](https://agent2agent.info/blog/a2a-joins-aaif/) | Community official | Growth Stage project status; framework support |
| [Google Open Source Blog: Meet the A2Family](https://opensource.googleblog.com/2026/04/meet-the-a2family.html) | Google official | The relationship among A2A / A2UI / AG-UI / MCP Apps and A2UI's pre-approved-component security design |
| [Agentic Commerce for Developers (PDF)](https://www.agentic-commerce.dev/Agentic_Commerce_For_Developers.pdf) | Community documentation | SDK install commands for each language |

- **Original parts**: the 12.1 decision table "when you actually need multiple Agents"; the summary of four collaboration patterns and their failure modes; the MCP/A2A comparison table; the state transition diagram; the minimal Agent Card example; the three curl steps; the complete `A2AClient` implementation; all pitfall records and the three exercises.
- **Verification record (noted in the text, re-checked 2026-12-15)**: the official specification page marks the **Latest Released Version as `1.0.0`**, while the official GitHub Releases also contain a **maintenance release `v1.0.1` published on 2026-05-28**. This chapter explains the substance of the discrepancy per specification §3.6: the protocol version uses only `Major.Minor` (`1.0`); patch numbers do not affect compatibility and should not appear in requests, responses, or Agent Cards, so implementations send `A2A-Version: 1.0`. The new "Version negotiation" subsection in 12.7 and the "v1.0 migration notes" in 12.6 are based on §3.2.6/§3.6 and Appendix A respectively.
- **Corrections from the 2026-12-15 audit** (based on `docs/specification.md` in `a2aproject/A2A` at tag `v1.0.1`):
  - Section number erratum: the service parameters section is **§3.2.6 Service Parameters**, not §3.2.5 (§3.2.5 is Metadata). The two HTTP header registration entries in the specification's own §14.2 still say "Section 3.2.5" — an internal numbering inconsistency in the specification; the text follows §3.2.6.
  - Example fix: the earlier `POST /a2a` + `Content-Type: application/a2a+json` did not match the specification — the JSON-RPC binding requires `application/json` (§9.1), while `application/a2a+json` is the SHOULD form for the HTTP+JSON/REST binding (§11.1); the endpoint path comes from the Agent Card's `supportedInterfaces`. The examples in 12.7 and 12.8 now follow §9.2.
  - Wording fix: "no breaking changes" for v1.0.1 became "its official release notes list only Bug Fixes" (stating only what the release notes contain); Pitfall 9's "violates the specification" now distinguishes the specification's SHOULD NOT (patch numbers in requests) from its MUST NOT (considering patch numbers during negotiation).
  - Added: the v1.0.1 release notes are dated 2026-05-26, while the GitHub `published_at` is 2026-05-28; the text uses the latter.
- **Changes**: the specification is written in standards language; this chapter rewrites it in teaching language, but **all enum values, field names, and paths keep their original spelling** — nothing was paraphrased.

---

### Chapter 13: Agent Evaluation and Observability

- **Path**: `docs/13-agent-evals/README.md`
- **Nature**: integration + translation (academic + official + vendor, labeled by tier)
- **Sources**:

| Source | License / nature | What this chapter uses |
|------|----------|---------------|
| [Silent Instrument Errors Reorder Agent Leaderboards (arXiv 2611.04399, 2026-11-03)](https://arxiv.org/html/2611.04399v1) | Academic paper | The four instrument-error cases and their quantified impact: ungraded cases counted as failures leading to 0.30 → 0.43 and a 13-point gap becoming a tie; 70 of 134 runs double-counting cost; 68% of 2334 records containing replayed ground truth; rescoring causing score drift |
| [AI Agent Evaluation: Task Suites, Trajectory Grading and LLM Judges](https://safeguard.sh/resources/blog/ai-agent-evaluation-explained-task-suites-trajectory-grading-llm-judges-and-safety-tests) | Technical survey | τ-bench mechanics (Sierra, 2024-06, Yao et al.; retail 115 / airline 50 tasks); final-state database comparison; half the rules in tools and half in policy; the pass^k / pass@k unbiased estimators; retail averaging >60% but pass^8 <25%; trajectory checks should be hard constraints; the original repository now notes its tasks are outdated and points to later versions |
| [sierra-research/tau2-bench](https://github.com/sierra-research/tau2-bench) | MIT (API measured) | Current status of the benchmark repository |
| [OpenTelemetry: Building an Agent Harness for GenAI Instrumentation (2026-11-12)](https://opentelemetry.io/blog/2026/agent-harness-genai-instrumentation/) | Standards body official | The contract defined by the GenAI semantic conventions; Weaver's live-check mechanism, advisors, the three finding severities, and non-zero exit on violations; the real lesson of the `gen_ai.crewai.*` naming conflict |
| [Future AGI: AI Agent Evaluation 2026 Guide](https://futureagi.com/blog/definitive-guide-ai-agent-evaluation-2026/) | ⚠️ **Vendor opinion** | BFCL's three tracks (AST / executable / irrelevance detection); public benchmarks are a floor, not a ceiling; stratification of private eval sets and weekly promotion of failed trajectories; the four-dimension trajectory scoring idea |

- **Original parts**: the division into three evaluation layers (outcome / trajectory / cost); all of `pass_metrics.py`, `trajectory_checks.py`, `llm_judge.py`, `sanity_check.py`, `tracing_min.py`; the "what to record / what not to record" table; the four closed-loop disciplines; all pitfall records and the three exercises.
- **Important editorial decisions**: the vendor-proposed "4-D trajectory score" **is explicitly labeled in the text as vendor opinion, not an industry standard**, used only as an example of "how to write a rubric". The instrumentation example deliberately uses only the custom `agent.*` namespace and leaves `gen_ai.*` to the semantic conventions — precisely to echo the lesson recorded in the official article.

---

### Chapter 14: LangGraph in Practice (added 2026-12-17)

- **Path**: `docs/14-langgraph/README.md` (English edition: `docs/14-langgraph/README.en-US.md`)
- **Nature**: original writing + first-hand source verification + actual runtime verification (not a translation)
- **Sources**:

| Source | License / Nature | Used for |
|------|----------|---------------|
| [LangGraph docs: Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) | Official docs | Definitions of State / Node / Edge / Reducer; super-steps and Pregel-style message passing; parallel nodes share one super-step |
| [LangGraph docs: Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | Official docs | Checkpointer, `thread_id`; `MemorySaver` / `InMemorySaver` are RAM-only and lost on restart; `PostgresSaver` / `SqliteSaver` in production |
| [LangGraph docs: Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) | Official docs | `interrupt()` / `Command(resume=...)`; node re-runs from the start on resume; `GraphOutput`, stream parts with `type`/`ns`/`data`, and the `interrupts` field on values parts under `version="v2"` |
| [LangGraph Releases](https://github.com/langchain-ai/langgraph/releases) · [PyPI: langgraph](https://pypi.org/project/langgraph/) | Official release records + package metadata (measured 2026-12-17) | 1.3.4 (2026-12-16) is the latest; `requires_python >=3.11`; depends on `langchain-core>=1.4.7`, `langgraph-checkpoint>=4.4.1`, `langgraph-prebuilt>=1.1.3`, `langgraph-sdk>=0.4.16` |
| [LangGraph PR #10205](https://github.com/langchain-ai/langgraph/pull/10205) | Official PR text | 1.3.4 deprecates `step_timeout` on synchronous `invoke()` / `stream()` (emits a `LangGraphDeprecatedSinceV13` warning pointing to `ainvoke()` / `astream()`; the sync path will raise from 1.4) |
| [LangGraph migration guide: Migrating from LangGraph v0](https://docs.langchain.com/oss/python/migrate/langgraph-v1) | Official docs | `prebuilt.create_react_agent` is deprecated; officially points to `langchain.agents.create_agent` |
| [PyPI: langgraph-checkpoint-sqlite](https://pypi.org/project/langgraph-checkpoint-sqlite/) · [langgraph-checkpoint-postgres](https://pypi.org/project/langgraph-checkpoint-postgres/) | Package metadata (measured 2026-12-17) | Names and versions of the standalone persistent checkpointer packages (3.2.0 / 3.3.0, both `requires_python >=3.11`) |

- **Original parts**: all explanations and tables (the "when to use LangGraph" comparison table, super-steps and parallel conflicts, the four-concept breakdown); the three example scripts (`01_min_graph.py`, `02_checkpoint_interrupt.py`, `03_react_graph.py`); the "expected output" in each section; the 7 pitfall notes; the three exercises; the summary table.
- **Runtime verification log (2026-12-17, Python 3.12.11 + langgraph 1.3.4 + langchain-openai 1.8.10)**:
  - Examples 1 and 2 were actually run in a temporary virtual environment with langgraph 1.3.4 installed; the "expected output" in the text matches the real output line by line (in Example 2, the `[review] entering node` line prints twice — the evidence that the node re-runs from the start on resume);
  - Example 3 ran the same graph's `agent → tools → agent` flow with `ChatOpenAI` replaced by a scripted fake model (ending with "Number of messages in history: 4"); **no real network call to a model was made**, as stated in the text;
  - Other API behaviors measured and written into the text: `invoke()` / `stream()` default `version` to `"v1"`; under `version="v2"`, `invoke` returns a `GraphOutput` (with `.value` / `.interrupts`) and `stream(stream_mode="updates")` chunks are `{"type", "ns", "data"}`; two parallel nodes in the same super-step writing the same key without a reducer raise `InvalidUpdateError`; without a checkpointer, `Command(resume=...)` raises `RuntimeError: Cannot use Command(resume=...) without checkpointer`; `MemorySaver is InMemorySaver` is `True`; calling `create_react_agent` emits a `LangGraphDeprecatedSinceV10` warning; after `add_messages`, messages are objects rather than dicts (`TypeError: 'AIMessage' object is not subscriptable`).
- **Changes**: this is the first full draft of Chapter 14, previously marked ⏳ on the roadmap; `14-langgraph` was removed from `PLANNED_DIRS` in `tools/check_repo.py`; the Chapter 14 status in the Chinese and English root READMEs was changed to ✅; 3 code blocks were registered in `tools/code_manifest.json` and `code/ch14_langgraph/` was regenerated; `requirements.txt` and `code/README*.md` gained Chapter 14 dependencies and run notes; the root README counts were updated to 14 chapters / 44 scripts / 160 code blocks.
- **2026-12-17 correction-review fix** (based on the official Interrupts page, the langgraph 1.3.4 source `langgraph/pregel/main.py`, and a re-run on Python 3.12.11 + langgraph 1.3.4):
  1. The text presented "The graph resumes from the start of the node, re-executing all logic" as an official quote, but that sentence does not appear on the official Interrupts page; it was replaced with the actual official wording "the runtime restarts the entire node from the beginning—it does not resume from the exact line where interrupt was called", and the Example 2 comment was completed to the actual phrase "the node re-runs from the beginning on every resume".
  2. The `create_react_agent` deprecation-warning code block was truncated; it was completed per the measured output to "…Deprecated in LangGraph V1.0 to be removed in V2.0.".
  3. Pitfall 7 originally said "passing `step_timeout` to synchronous `invoke()` / `stream()`"; measured on 1.3.4, `invoke(..., step_timeout=5)` is ignored with no warning, and `step_timeout` is a `Pregel` constructor argument (on the `StateGraph` path, an attribute of the compiled graph object) — only after it is set does synchronous `invoke()` / `stream()` emit the `LangGraphDeprecatedSinceV13` warning. Both the Chinese and English text were corrected.
  - Everything else checked out: all external links in Chapter 14 return HTTP 200; PyPI 1.3.4 / `requires_python >=3.11` / dependency versions, release timestamps, PR #10205 text, and the Persistence and Graph API quotes match the primary sources; re-running Examples 1 and 2 in a fresh venv reproduced the documented output line by line, and the Example 3 fake-model flow plus the remaining API-behavior claims in the text were all reproduced.

---

### Chapter 15: Dify and Low-Code Platforms (added 2026-12-18)

- **Path**: `docs/15-dify/README.md` (English edition: `docs/15-dify/README.en-US.md`)
- **Nature**: original writing + first-hand source verification (not a translation); the example code is original
- **Sources**:

| Source | License / Nature | Used for |
|------|----------|---------------|
| [Dify GitHub repository](https://github.com/langgenius/dify) · [Releases](https://github.com/langgenius/dify/releases) · [1.21.0 release notes](https://github.com/langgenius/dify/releases/tag/1.21.0) | Official repository + release records (GitHub API measured 2026-12-18) | Measured 163,262 stars / 25,878 forks, not archived, `pushed_at=2026-12-18T06:31:03Z`, GitHub detects license as `Other`/`NOASSERTION`; latest release **1.21.0** (2026-12-11), preceded by 1.20.0 (11-18), 1.19.0 (11-04), 1.18.0 (10-23); 1.21.0's Dify MCP server, External Agents (BYOA, release notes literally say "A2A 1.0 agents", requires the `worker_external_agents` service), Chatflow Agent nodes and per-tool call caps, CSV log export, Dify App Builder (Alpha, off by default via `DIFY_BUILDER_ENABLED=false`); breaking changes: protected `dify-agent` routes return HTTP 503 when `DIFY_AGENT_API_TOKEN` is unset/blank, `flask export-app-messages` removed in favor of `flask export-app-logs`, MySQL pinned to `READ COMMITTED` with `binlog_format` required to be `ROW`/`MIXED`, `NEXT_PUBLIC_ENABLE_AGENT_V2_IN_CHATFLOW` removed, `dev/start-worker --env-file` now parsed as dotenv |
| [Dify LICENSE](https://github.com/langgenius/dify/blob/main/LICENSE) | Official license text | Modified Apache 2.0: commercial use allowed; without written authorization you may not use Dify source to operate a multi-tenant environment (one workspace = one tenant); using the frontend (source `web/` directory or Docker `web` image) you may not remove/modify the logo or copyright; contributor terms; otherwise Apache 2.0 |
| [Dify docs: Key Concepts](https://docs.dify.ai/en/learn/key-concepts) · [Workflow & Chatflow](https://docs.dify.ai/en/cloud/use-dify/build/workflow-chatflow) | Official docs | App types (Workflow and Chatflow are the main ones; plus Chatbot, Agent, Text Generator on the same workflow engine); Workflow runs once, Chatflow triggers every turn; start/end node differences; Dify DSL is YAML (excluding logs and knowledge bases), exports are `.ifpkg` app packages since 1.18.0 |
| [Dify docs: Deploy with Docker Compose](https://docs.dify.ai/en/self-host/quick-start/docker-compose) | Official docs | Minimum 2 CPU cores / 4 GiB RAM, Docker Compose ≥ 2.35.0; clone release tag, `cp .env.example .env`, `openssl rand -hex 32` to set `DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN`, `docker compose up -d`, visit `http://localhost/install`, `EXPOSE_NGINX_PORT` |
| [Dify docs: API Quick Start](https://docs.dify.ai/en/api-reference/guides/get-started) · [Run Workflow](https://docs.dify.ai/en/api-reference/workflow-runs/run-workflow) · [Handling streaming responses](https://docs.dify.ai/en/api-reference/guides/streaming) | Official docs + OpenAPI | Every published app is a REST API; App API Key and Bearer auth; Cloud base URL `https://api.dify.ai/v1`, replace for self-hosting; `POST /workflows/run` with `inputs` / `response_mode` (`blocking`/`streaming`) / `user`; blocking response fields `workflow_run_id`, `data.status`/`outputs`/`elapsed_time`/`total_tokens`; SSE first frame `ping`, only parse `data: ` lines, Workflow output in `workflow_finished.data.outputs`, in-stream `error` events keep HTTP 200, `task_id` vs `workflow_run_id` and the resume-events endpoint |
| [Dify docs: MCP Server](https://docs.dify.ai/en/cloud/use-dify/publish/publish-mcp) · [Connect an External Agent](https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents) | Official docs | The MCP Service card on the app's Access tab is disabled by default and generates a unique MCP server URL when enabled; external agents connect over A2A, managed by owners/admins, require an Agent Card URL and optional Bearer token (other auth methods unsupported), tests wait up to 10 minutes |
| [Dify docs: Knowledge overview](https://docs.dify.ai/en/cloud/use-dify/knowledge/overview) · [Integrate with OpenTelemetry](https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry) | Official docs | Agent knowledge bases vs classic knowledge bases and which apps can use them; traces sent via OpenTelemetry (OTLP over HTTP, not gRPC), configured per app, one vendor at a time |

- **Original parts**: all explanations and organization (the "three questions", the code-first vs low-code comparison table and hybrid architecture advice); the two example scripts (`01_run_workflow.py`, `02_stream_workflow.py`); the illustrative outputs in section 15.5; the 14 pitfall notes; the three exercises; the summary table.
- **Verification log (2026-12-18)**:
  - Repository data measured via GitHub API (163,262 stars / 25,878 forks / `archived=false` / `pushed_at=2026-12-18T06:31:03Z` / latest release 1.21.0); the 1.21.0 release notes and LICENSE were read from GitHub source text;
  - Every new external link in this chapter was checked with an HTTP request (all returned 200; final URLs are recorded in the links);
  - Both scripts pass the ast syntax check and use only the Python standard library; the author ran a local mock HTTP server simulating the blocking response and SSE event stream of `POST /workflows/run` to confirm that the request path, headers, body, and response parsing match the official OpenAPI docs;
  - **What was not actually run (stated honestly)**: the author did not self-host Dify in this environment, and did not run the two examples against a real Dify instance or a real model; the commands in section 15.4 are taken line by line from the official self-hosting docs but were not executed; the 1.21.0 features and breaking changes are summarized from the vendor's release notes and were not individually reproduced on a live instance; the illustrative outputs are examples built from the official response structure, not real run results.
- **Changes**: this is the first full draft of Chapter 15, previously marked ⏳ on the roadmap; `15-dify` was removed from `PLANNED_DIRS` in `tools/check_repo.py`; the Chapter 15 status in the Chinese and English root READMEs was changed to ✅ and the counts updated to 15 chapters / 46 scripts / 164 code blocks (Chinese + English combined) along with the changelog; 2 code blocks were registered in `tools/code_manifest.json` and `code/ch15_dify/` was regenerated; `code/README*.md` gained Chapter 15 dependencies and directory notes (no new third-party dependency, so `requirements.txt` is unchanged); the Dify row in both root README resource tables was updated from the 2026-12-18 measurement to 163.3k / 2026-12-18 with a note about the re-measurement date; the Dify term in Chapter 1, section 1.6 changed from "Chapter 15 (planned)" to a link to Chapter 15; the "next chapter (planned)" note at the end of Chapter 14 now links to Chapter 15; the stale "Chapter 14 (still planned)" wording in Chapter 11, section 11.3 was changed to a link to the finished Chapter 14.
- **2026-12-18 correction-review fix** (reviewing the last 24 hours of commits `b297b61` / `907a876` / `a831bd8`; based on the official Dify docs, the `langgenius/dify` `1.21.0` tag source, and GitHub API re-measurements):
  - Removed "when an existing `conversation_id` is passed, new `inputs` are ignored" from section 15.9 pitfall 9: the official docs only state that Service API and WebApp conversations are isolated; in the `1.21.0` source `api/core/app/apps/advanced_chat/app_runner.py`, each turn passes the current request's `inputs` into the workflow variable pool via `add_node_inputs_to_pool`, so the removed claim had no first-hand support.
  - Scoped section 15.9 pitfall 6 from "the run-control capabilities added in 1.21 to poll or cancel" to "publish the app as an MCP server and let an MCP client poll or cancel": the 1.21.0 release notes describe that capability only in the Dify MCP server section.
  - Changed the example 1 comment from "404 unpublished app" to "400 bad request (such as an unpublished workflow)": the official Run Workflow OpenAPI classifies unpublished workflows under 400 `invalid_param`, while 401 means a bad key; `code/ch15_dify/01_run_workflow.py` was regenerated with `tools/extract_code.py`.
  - Changed "one key per app" to the official wording "applies only to that app and can serve all end users of that app".
  - Re-measured Dify via the GitHub API on 2026-12-18 (163,262 stars / 25,878 forks, `pushed_at=2026-12-18T06:31:03Z`) and synced the 2026-12-18 measurements in the root README resource tables and the Chapter 11 framework table; replaced the 404 `/stargazers` badge link in the root README with the repository home page.
  - Re-checked the model table from `907a876` against all model sources: the official OpenAI / Anthropic / DeepSeek / Alibaba Cloud Model Studio / Zhipu / Google / Meta pages all match the text, so no change was needed; all newly added Chapter 15 external links returned HTTP 200, `tools/check_repo.py` passed all checks, and both examples were re-run successfully against a local mock HTTP server (still not a real Dify instance).

---

### Chapter 1, Section 1.5: The History of Agents (partial update)

- **Path**: `docs/01-what-is-agent/README.md`
- **Nature**: originally written supplement; facts based on the primary sources of the chapters above
- **Changes**: appended 2025–2026 paragraphs after the original timeline (MCP's birth and donation, Agent Skills opening and donation, A2A's first anniversary and joining AAIF, AutoGen archived and frameworks merging, MCP's 2026-07-28 stateless revision). The original 1950s–2010s reinforcement-learning history and the 2022–2025 timeline **are unchanged**.

---

### Chapter 1, Section 1.6: A Quick Reference to the Hot Agent Terms of 2026 (new)

- **Path**: `docs/01-what-is-agent/README.en-US.md` (mirrored in `docs/01-what-is-agent/README.md`)
- **Nature**: original compilation (a term list with one-sentence explanations); introduces no new translated content or data
- **Content**: seven groups — protocols and standards / architecture and paradigms / context and memory / tools and execution / evaluation and observability / frameworks / easily confused terms — giving one-sentence explanations and chapter pointers for MCP, A2A, Agent Skills, AGENTS.md, A2UI / AG-UI, Workflow vs Agent, ReAct, Plan-and-Execute / Reflection, Multi-Agent, Agent Harness, Deep Research Agent, Context Rot, Vibe Coding / Spec-driven Development, context engineering, Prompt Caching, Agentic RAG / GraphRAG, memory frameworks, Function Calling, Computer Use / Browser Use, Code Interpreter / Sandbox, HITL, pass@k and pass^k, trajectory evaluation, LLM-as-Judge, Trace / Span and OpenTelemetry GenAI semantic conventions, Guardrails, benchmarks, LangGraph, Dify and common frameworks, and AI Agent / Agentic AI / Autonomous Agent / Agentic Commerce.
- **Basis**: every explanation follows the finalized wording of the corresponding chapter in this repository (Chapters 4–14); details and primary sources are in the chapter entries above. At that time Chapters 15 and 16 were not yet written, so they were marked "planned" without links; Chapter 16 was completed later on 2026-12-18 and the links in Chapter 1 were updated accordingly.
- **Changes**: the former sections 1.6 (use cases), 1.7 (hands-on exercises), and 1.8 (summary) are renumbered 1.7, 1.8, and 1.9; the Chinese and English Chapter 1 both gain this section and one new summary bullet; the "Core content" column for Chapter 1 in both root READMEs mentions the quick reference; no code blocks were added, so `code/` and the script count are unchanged.

---

### Repository-wide model reference refresh (December 2026 timeliness update)

- **Paths**: `docs/02-llm-basics/README.md`, `docs/04-first-agent/README.md`, `docs/05-agent-memory/README.md`, `docs/08-agent-behavior-engineering/README.md`, code defaults in Chapters 3/9/10/13/14, root `README.md`, `code/README.md`, `CONTRIBUTING.md` and their English counterparts; `code/` regenerated by `tools/extract_code.py`
- **Nature**: timeliness update (model names and default models); no structural or conceptual changes
- **Checked on**: 2026-12-17 (based only on each vendor's official documentation; no API calls were made with a real key, and no pricing/capability claims come from outside the official docs)
- **Primary sources**:

| Source | Nature | What it was used to verify |
|------|------|---------------|
| [OpenAI API Models](https://developers.openai.com/api/docs/models) and the `gpt-6.3-astra` / `gpt-6.2-sol` / `gpt-6.1-terra` / `gpt-6-luna` pages | Official docs | Current model IDs, pricing, context windows, Chat Completions/Responses and tool-calling support; `gpt-6.1-terra` requires the Responses API for tool calling, and `gpt-6-luna` needs `reasoning_effort=none` for tool calling on Chat Completions |
| [OpenAI Model Release Notes](https://help.openai.com/en/articles/9624314-model-release-notes) | Official announcements | GPT-6.3 Astra enters the API on 2026-12-11; GPT-6.2 Astra/Sol (11-17) and GPT-6.1 Terra (10-26) |
| [Claude Models overview](https://platform.claude.com/docs/en/models/overview) | Official docs | API IDs, pricing, 1M context, and 128K output for Claude Fable 5.2 / Opus 5.5 / Sonnet 5.5 / Haiku 5.5 |
| [DeepSeek changelog](https://api-docs.deepseek.com/zh-cn/updates/), [Models & pricing](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/), [First API call](https://api-docs.deepseek.com/zh-cn/) | Official docs | `deepseek-flash` (serves DeepSeek-V4.1-Flash-1214, updated 2026-12-14) and `deepseek-v4-pro` (V4-Pro-0813); 1M context; `deepseek-chat` / `deepseek-reasoner` retired on 2026-07-24; OpenAI-compatible BASE_URL is `https://api.deepseek.com` |
| [Alibaba Cloud Model Studio: models](https://help.aliyun.com/zh/model-studio/models), [OpenAI-compatible API](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope) | Official docs | Latest text models `qwen4-max`, `qwen3.7-plus`, `qwen3.8-flash`; the legacy `dashscope.aliyuncs.com` domain still works, and workspace-specific domains are now recommended |
| [Zhipu: model overview](https://docs.bigmodel.cn/cn/guide/start/model-overview), [GLM-4.7-Flash](https://docs.bigmodel.cn/cn/guide/models/free/glm-4.7-flash) | Official docs | Flagship `GLM-5.4`, natively multimodal `GLM-5.3-Flash`, free text model `glm-4.7-flash` (200K context) |
| [Gemini API Models](https://ai.google.dev/gemini-api/docs/models) | Official docs | Gemini 4 Argon (flagship stable), Gemini 3.8 Flash, Gemini 3.5 Flash-Lite |
| [Meta: The Llama 4 herd](https://ai.meta.com/blog/llama-4-multimodal-intelligence/) | Official blog | Llama 4 Scout / Maverick are the latest publicly released open-weight Llama generation |

- **Changes**:
  1. The default `MODEL` in all code examples moved from `gpt-4o-mini` to `gpt-6.2-sol` (it supports tool calling on Chat Completions, fitting the Function Calling examples in Chapters 4 and 6, and avoiding the Chat Completions tool-calling limits of `gpt-6.1-terra` / `gpt-6-luna`); Chapter 8's "stronger model" default moved from `gpt-4o` to `gpt-6.3-astra`. Default-value notes in the root README, `code/README.md`, and `CONTRIBUTING.md` updated in both languages.
  2. Chapter 2's "Common LLMs" table and section 2.4.5 platform table updated to the December 2026 versions per the official docs: OpenAI `gpt-6.2-sol` (flagship `gpt-6.3-astra`), DeepSeek `deepseek-flash` (`https://api.deepseek.com`; old name `deepseek-chat` retired), Qwen `qwen3.8-flash` (flagship `qwen4-max`), Zhipu `glm-4.7-flash` (flagship `glm-5.4`), plus new Anthropic, Google, and Meta rows with their latest models; sources and check date noted.
  3. Chapter 5's context-window table updated from GPT-4o-mini / GPT-4o / DeepSeek-V3 / Claude 3.5 to GPT-6.2 Sol (1.05M) / Claude Sonnet 5.5 (1M) / DeepSeek-V4.1-Flash (1M) / GLM-5.4 (1M), with the estimation basis noted.
  4. Chapter 4's "model does not support Function Calling" pitfall updated to current models and now notes that `gpt-6.1-terra` does not support tool calling on Chat Completions; two old model names in Chapter 2's "wrong model name" and "costs higher than expected" pitfalls updated too.
  5. Chinese and English kept in sync; `tools/extract_code.py` rerun to regenerate `code/` after editing the Chinese docs.

---

### README (overall update)

- **Nature**: original rewrite + measured data
- **Changes**: the time range updated to 2026; the roadmap reordered and all broken links fixed; the recommended-resources table updated with GitHub API measurements (AutoGen marked archived, dead repositories removed, protocol and evaluation resources added); an entry to this statement file added.
- **Removed dead link**: `happydog-intj/awesome-chinese-ai-agents` (API returned 404).
- **Status labels**: `microsoft/autogen` marked archived; `chatchat-space/Langchain-Chatchat` and `FoundationAgents/MetaGPT` labeled with their last-push dates so readers can judge activity themselves.

---

### Chapter 16: RAG Knowledge-Base Agents (added 2026-12-18)

- **Paths**: `docs/16-rag-agent/README.md`, `docs/16-rag-agent/README.en-US.md`
- **Nature**: original chapter
- **Primary sources**:

| Source | Nature | Used for |
|--------|--------|----------|
| [Lewis et al., 2020, RAG (arXiv:2005.11401)](https://arxiv.org/abs/2005.11401) | Paper (arXiv abstract) | Original RAG definition: parametric memory + non-parametric retrievable vector index |
| [Liu et al., 2023, Lost in the Middle (arXiv:2307.03172)](https://arxiv.org/abs/2307.03172) | Paper (arXiv abstract) | U-shaped performance: relevant information at the start/end works best, the middle degrades |
| [Anthropic, Introducing Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval) | Vendor research blog (explicitly labeled vendor data/view) | Failure-rate figures for Contextual Embeddings, Contextual BM25, and rerank (5.7%→3.7%/2.9%/1.9%, i.e. 35%/49%/67%); vendor suggestion that corpora under ~200,000 tokens can go directly in the prompt |
| [Es et al., 2023, RAGAS (arXiv:2309.15217)](https://arxiv.org/abs/2309.15217) | Paper (arXiv abstract) | Framework separating retrieval and generation evaluation |

- **Original parts**: sentence-aligned chunker with source offsets; standard-library BM25 with a simplified single-character + bigram Chinese tokenizer; citation-audited Q&A script; evaluation table for Hit@k/MRR, context precision, faithfulness, answer relevance, citation accuracy; pitfalls and three exercises.
- **Changes and verification**: added `code/ch16_rag/01_chunker.py`, `02_bm25_retriever.py`, and `03_rag_answer.py` and registered them in `tools/code_manifest.json`. Examples 1 and 2 were actually run on Python 3.12.11 and their real output is shown; Example 3 was checked against a local mock `/chat/completions` for request construction, context injection, answer parsing, and citation auditing, and **was not run against a real model** (noted in the text). Vendor numbers and paper claims were checked against primary pages; vendor data is not presented as a universal result.

---

### Chapter 17: Capstone — Intelligent Research Assistant (added 2026-12-18)

- **Paths**: `docs/17-capstone/README.md`, `docs/17-capstone/README.en-US.md`
- **Nature**: original project chapter
- **Primary sources**:

| Source | Nature | Used for |
|--------|--------|----------|
| [MCP 2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28) | Official specification | Protocol basis for wrapping retrieval as an MCP tool in section 17.7 |
| [Agent Skills specification](https://agentskills.io/specification) | Official specification | Format basis for carrying the research workflow as a Skill in section 17.7 |
| [alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill) | Open-source repo (MIT), GitHub API measured 2026-12-18: **40,710 stars / 5,118 forks**, not archived, `pushed_at=2026-12-10T21:48:40Z` | Real-world case in section 17.7; full dissection in Chapter 19 |

- **Original parts**: five-chunk local evidence corpus, acceptance-criteria table, offline extractive baseline, citation-audit feedback retry loop (at most two attempts), five-question Hit@3/MRR evaluation, MCP + Skill architecture sketch, and launch checklist.
- **Changes and verification**: added `code/ch17_capstone/01_research_core.py`, `02_research_agent.py`, and `03_eval_capstone.py` and registered them in the manifest. Examples 1 and 3 were actually run locally without keys and their real output is shown; Example 2 was verified with a local mock endpoint for "attempt 1 cites `manual-99` → retry with feedback → attempt 2 cites `mcp-2026#01` and passes", and **was not run against a real model API**. The JSON config in 17.7 is illustrative only and was not tested against a real host (noted in the text).

---

### Chapter 18: MCP in Practice (added 2026-12-18)

- **Paths**: `docs/18-mcp-practice/README.md`, `docs/18-mcp-practice/README.en-US.md`
- **Nature**: original chapter
- **Primary sources**:

| Source | Nature | Used for |
|--------|--------|----------|
| [MCP 2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28) | Official specification | Stateless self-contained requests, `MCP-Protocol-Version` / `Mcp-Method` / `Mcp-Name` headers, security and trust principles, Skills over MCP extension |
| [MCP Python SDK repository](https://github.com/modelcontextprotocol/python-sdk) · [What's New in v2](https://py.sdk.modelcontextprotocol.io/whats-new/) | Official repo/docs | `MCPServer` (formerly `FastMCP`), three `Client` connection modes, `ToolError` semantics, `host`/`port` arguments on `mcp.run` |
| [MCP Python SDK 2.3.0 (PyPI)](https://pypi.org/project/mcp/2.3.0/) | Official package | Measured 2026-12-18: version 2.3.0, uploaded `2026-10-02T22:06:52Z`, metadata `Requires-Python >=3.10` (README says 3.11+) |

- **Original parts**: project-notes MCP server (`search_notes` / `get_note` tools, `note://{note_id}` resource template, `research_brief` prompt, stdio and Streamable HTTP startup); stdio and HTTP clients; host loop converting MCP tools to OpenAI-compatible function schemas; security checklist and pitfalls.
- **Changes and verification**: added `code/ch18_mcp/01_notes_server.py`, `02_notes_client.py`, `03_http_client.py`, and `04_agent_host.py` and registered them in the manifest; `requirements.txt` and `code/README*.md` raised `mcp[cli]` to `>=2.3.0`. Environment: Python 3.12.11 + `mcp` 2.3.0. Examples 1–3 were actually run with the real SDK (including a Streamable HTTP connection on port 8000; real output is shown; negotiated protocol version observed as `2026-07-28`); Example 4 used the real SDK plus a local mock `/chat/completions` to verify the tool round trip and **was not run against a real model API**. `mcp dev` and MCP Inspector were not launched (noted in the text).

---

### Chapter 19: Agent Skills in Practice — Dissecting Nuwa Skill (added 2026-12-18)

- **Paths**: `docs/19-skills-practice/README.md`, `docs/19-skills-practice/README.en-US.md`
- **Nature**: original dissection and hands-on chapter
- **Primary sources and measured facts**:

| Source | Nature | Used for |
|--------|--------|----------|
| [Agent Skills specification](https://agentskills.io/specification) | Official specification | `name` (≤64, lowercase alphanumeric/hyphen, match parent directory), `description` (1–1024 chars), `compatibility` (≤500), `metadata`, experimental `allowed-tools`; 500-line / 5000-token guidance; three-level progressive disclosure and one-level relative references |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) · [skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref) | Official repo/validator | `skills-ref validate` usage and actual output |
| [alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill) | Open-source repo (MIT), GitHub API measured 2026-12-18: **40,710 stars / 5,118 forks**, not archived, `pushed_at=2026-12-10T21:48:40Z`; cloned `main` HEAD `f6bd92f` (2026-12-11) | `SKILL.md` 235 lines, `description` 344 chars, `name: huashu-nuwa`, `metadata.version: 2.0.2`; 8 files in `references/`, 4 in `scripts/`, 4 in `assets/`; `examples/` actually has 15 subdirectories (README says 13+1); `package.json` version 2.0.1; six-step workflow and `quality_check.py` |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | Installer repo | Source of `npx skills add alchaincyf/nuwa-skill` in Nuwa's README; the author did not run the installer |
| [MCP 2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28) | Official specification | Optional Skills over MCP extension; division of labor between Skills and MCP |

- **Original parts**: six Nuwa design ideas, standard-library minimal checker `01_skill_check.py`, sample `meeting-notes-cleaner` Skill and three tests, pitfalls and exercises.
- **Changes and verification**: added `code/ch19_skills/01_skill_check.py` and registered it in the manifest. Actual runs: official `skills-ref validate` failed on a directory cloned as `nuwa-skill` (`Directory name 'nuwa-skill' must match skill name 'huashu-nuwa'`), passed with `Valid skill` after renaming to `huashu-nuwa`, and passed for the official `steve-jobs-perspective` example; Nuwa's `scripts/quality_check.py` on `examples/steve-jobs-perspective` printed 15 passing machine checks and reminded the reader to continue with three validation tests; this chapter's checker output for both directory names is included in the text. **The author did not run the `npx skills add` installer nor trigger Nuwa inside a specific host such as Claude Code** (noted in the text).

---

### Repository-wide review and structural cleanup (2026-12-18)

- **Nature**: structural adjustment and error correction; introduces no new knowledge or translated content
- **Changes**:
  1. Moved the early draft `GitHub_AI_Agent_教学开源项目完全指南.docx` (dated 2026-04-25, resource-guide style) from the repository root into `archive/`, with a bilingual archive note (preserve only, not current teaching material). No document referenced the file, so the move breaks no links.
  2. Added `docs/README.md` and `docs/README.en-US.md` chapter indexes (grouped by the six parts, cross-linked between languages, labels consistent with the root README); added a "Repository Layout" section and a roadmap pointer to the index in both root READMEs.
  3. Fixed the non-clickable plain-text "简体中文" switcher on 17 English pages (Chapters 1–14, SOURCES, CONTRIBUTING, code/README) by turning it into a link to the corresponding Chinese page; unified the root English README switcher style.
  4. Fixed the outdated wording in Chapter 13's "What to Learn Next": it pointed to "chapters marked 🚧 (LangGraph, Dify, RAG, capstone)", which are all finished now; replaced with direct links to Chapters 14–17 and added "Next: Chapter 14" footer navigation (both languages).
- **External-link audit log**: on 2026-12-18, ran concurrent HTTP checks on 130 external links across all Markdown (excluding dynamic badges, example endpoints, and template placeholders). Five template placeholders such as `{domain}` and `{repo}` are intentional documentation; no dead links were found among the rest. Some domains return 000/403 locally due to network restrictions or anti-bot measures; ai.google.dev, ai.meta.com, py.sdk.modelcontextprotocol.io, docs.dify.ai (2 links), the agentic-commerce.dev PDF, and developers.openai.com were all confirmed accessible via web fetch. The whole `opensource.googleblog.com` domain is network-restricted locally and could not be verified directly; with no evidence of failure it was kept as is.
- **Verification**: `python3 tools/check_repo.py` passed all checks; no code blocks were changed this round, so the 57 scripts under `code/` are unchanged.

---

### Five deep optimizations (2026-12-18)

- **Nature**: engineering and pedagogical-structure improvements; no new knowledge introduced. All new statements are grounded in this repository's own code tests or official-rendering calibration.
- **Changes and verification**:
  1. **CI actually runs key-free offline examples**: added `tools/offline_examples.json` (17 whitelist entries) and `tools/run_offline_examples.py` (standard library only: isolated temp directories, explicit removal of `API_KEY`/`BASE_URL`/`MODEL`, 90-second timeout); `check.yml` gained a run step. All 17 examples were actually run on local Python 3.12.11; `ch13_evals/tracing_min.py` was excluded because it depends on opentelemetry, and `ch19_skills/01_skill_check.py` runs with a minimal compliant skill fixture passed as an argument.
  2. **Pitfall records completed**: Chapters 1, 3, 6, 7, 8, 17 gained pitfall records (both languages); summary section numbers shifted accordingly (1.9→1.10, 3.8→3.9, 6.10→6.11, 7.5→7.6, 8.10→8.11, 17.10→17.11); no cross-references to those numbers exist anywhere in the repo. The docstring of Chapter 6's `execute_python_code` previously claimed "safely execute" while the implementation is `subprocess.run` + a 30-second timeout with no isolation; corrected to an honest description in the code, body text, and pitfall record; `code/` regenerated from the documents.
  3. **In-page TOCs and anchor checking**: collapsible TOCs added to the tops of Chapters 4–8 in both languages (98 entries total); `doc_utils.py` gained `heading_slug` / `heading_anchors` and `check_repo.py` gained `check_anchors`. Slug rules were calibrated heading-by-heading against the official GitHub `/markdown` rendering API across all 1,191 headings in the repo (the initial 8 mismatches were all circled digits ①–④; after the fix, everything matches).
  4. **Exercise approach hints**: collapsible hints added at the end of the exercise sections in all 19 chapters (56 per language), giving direction without full solutions; written against each chapter's own text and code.
  5. **Repository metadata**: added `.github/dependabot.yml` (weekly pip and github-actions checks); GitHub topics expanded from 12 to 20 (added mcp, model-context-protocol, a2a, agent-skills, context-engineering, langgraph, dify, python); description refreshed to mention "19 bilingual chapters, CI actually runs examples"; discussions were already enabled and unchanged.
- **Verification**: `python3 tools/check_repo.py` passed all checks (517 internal links, 105 in-page anchors, 186 code blocks, 57 scripts); `python3 tools/run_offline_examples.py` passed 17/17; `compileall` passed.

---

## 3. Parts Not Translated

The following chapters are **entirely original**; this update did not change their technical content (only navigation links were fixed):

- Chapter 2: LLM Basics
- Chapter 3: The Core Components of an Agent
- Chapter 4: Writing Your First Agent
- Chapter 5: Giving Agents Memory
- Chapter 6: Letting Agents Use Tools (only a bridging paragraph to Chapter 9 was added at the end)
- Chapter 7: Teaching Agents to Plan
- Chapter 8: Agent Behavior Engineering

Chapter 14 (added 2026-12-17) and Chapters 15–19 (added 2026-12-18) are original chapters, not translations; their sources and verification logs are above.

---

## 4. License and Attribution

- The project as a whole uses the [MIT License](LICENSE).
- Translated and integrated content is labeled with its sources and links at the top of each chapter and registered in this file. Factual content quoted from official specifications, announcements, and papers is handled per the original license and attribution requirements; this project claims no ownership of the originals.
- If you believe some citation is incompletely labeled or misattributed, please open an Issue or PR and we will prioritize it.

---

## 5. Timeliness Statement

- Verification date for this update: **2026-11-23**.
- Verification and runtime date for Chapter 14 (LangGraph in Practice): **2026-12-17**.
- Verification date for Chapter 15 (Dify and Low-Code Platforms): **2026-12-18**; repository data was measured via the GitHub API that day, and API and license statements were checked against official docs and repository source text; the two example scripts were verified only with a local mock server and were **not run against a real Dify instance**.
- Verification and testing date for Chapters 16–19 (RAG, Capstone, MCP in Practice, Agent Skills in Practice): **2026-12-18**. Chapter 16 Examples 1–2, Chapter 17 Examples 1 and 3, and Chapter 18 Examples 1–3 were actually run; Chapter 16 Example 3, Chapter 17 Example 2, and Chapter 18 Example 4 used local mocks only for the model endpoint; Chapter 19 actually ran official `skills-ref validate`, Nuwa's `quality_check.py`, and this repository's checker, but did not run the `npx skills add` installer or trigger Nuwa inside a specific host; the JSON config in section 17.7 is illustrative only.
- Verification date for repository-wide model names and default models (Chapter 2, Chapter 5, and code defaults): **2026-12-17**, based on official vendor documentation only; the new models were not called with a real API key.
- Protocol versions, repository status, and product retirement plans may all change. For version numbers and status in the text, refer to the corresponding official pages.
- The Nuwa repository data cited in Chapter 19 was measured via the GitHub API on 2026-12-18; star counts and documentation may change, so re-measure before citing.
- Verification date for the Chapter 9 Swift SDK Tier 1 / Tier 1 list update: **2026-12-19**, based on the MCP official blog announcement of 2026-12-17 and cross-checked with the same-day Swift.org post.
- Verification date for the Chapter 9 Claude Code MCP events beta: **2026-12-20**, based on a live fetch of the claude.com official changelog (2026-12-15); the English changelog and companion docs links both return 200.
- Verification date for the Chapter 14 langgraph 1.3.5 / prebuilt 1.2.0 update: **2026-12-21**, based on the GitHub Releases bodies for tags `1.3.5` and `prebuilt==1.2.0` and live PyPI `langgraph` metadata (version 1.3.5, requires_python >=3.11, prebuilt>=1.2.0); the chapter examples still pin 1.3.4 as actually run, and no "verified" wording was changed by the upgrade.
- Verification date for the Chapter 9 TypeScript SDK v2.6.0 / 1.32.3 update: **2026-12-22**, based on live reads of the official GitHub Releases bodies for tags `v2.6.0` and `1.32.3` (published 2026-12-17) and the raw server CHANGELOG v2.6.0; all three links return 200. The section is a text cross-check only and was **not actually run**.
- Verification date for the Chapter 9 Python SDK v2.4.0 / v2.4.1 / 1.30.1 update: **2026-12-23**, based on live reads of the official GitHub Releases bodies for tags `v2.4.0`, `v2.4.1` and `v1.30.1` (published 2026-12-18 / 2026-12-21); all three links return 200. The Skills SEP-2640 attribution cross-matches the TS SDK CHANGELOG. The section is a text cross-check only and was **not actually run**.
- Review follow-up (2026-12-23, error-correction review round): the Chapter 9 Python SDK section originally conflated Chapter 19's Agent Skills format specification with SEP-2640; corrected in both languages per the [official SDK Skills docs](https://py.sdk.modelcontextprotocol.io/advanced/skills/) ("SEP-2640 defines a convention for serving Agent Skills over MCP", with the skill format pointing to agentskills.io) to state that SEP-2640 is the serving convention while agentskills.io is the format spec, and the docs link was added to the section's Sources line; all other claims re-verified (three release bodies, links 200, check_repo) with no further issues.
- Verification date for the Chapter 14 langgraph 1.3.6 / checkpoint 4.4.2 update: **2026-12-24**, based on the GitHub Releases bodies for tags `1.3.6` and `checkpoint==4.4.2` (published 2026-12-22) and live PyPI `langgraph` metadata (version 1.3.6, requires_python >=3.11, langgraph-checkpoint<5.0.0,>=4.4.2); both PR links return 200; the chapter examples still pin 1.3.4 as actually run, and no "verified" wording was changed by the upgrade.
- We recommend that readers use [the script in Chapter 11, section 11.5](docs/11-frameworks-2026/README.en-US.md) to check repository activity themselves, rather than relying on snapshot numbers in any tutorial (including this project).

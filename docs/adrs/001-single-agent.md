# ADR-001: Single Agent vs. Multi-Agent System

**Decision:** Single agent with modular internal components and tool-calling.

**Context:** The system performs multiple functions — query understanding, data retrieval (SQL + vector), calculation, guardrail checking, confidence scoring, response formatting, and follow-up suggestions. This raises the question of whether these should be separate agents coordinating with each other.

**Why single agent:**

- **Debuggability.** When something goes wrong in a multi-agent system, you have to trace which agent failed, what it passed downstream, and whether the failure was in the handoff or the execution. A single agent with modular internal components lets you trace every decision through one call chain. For a project whose entire thesis is reliability and auditability, this is critical.
- **Latency.** Every agent-to-agent handoff is another LLM round trip. A multi-agent answer to "What was Apple's gross margin?" could take 8–12 seconds across multiple LLM calls. A single agent with deterministic tooling does it in 2–3 seconds. For demos, this difference is visceral.
- **The complexity is in context, not coordination.** The hard problems here are metric definitions, guardrail logic, and confidence scoring. These are context problems, not delegation problems. Adding more agents doesn't make the metric registry better — it just adds communication overhead.
- **Scope discipline.** Multi-agent systems are seductive to build but brutal to ship. You'd spend weeks on inter-agent protocols, shared state management, and failure handling between agents — engineering effort with zero content or business value for this project.

**What single agent with tools looks like:**

The LLM gets called once (or occasionally twice for complex decomposition), but it's surrounded by deterministic code:

```
User Query
    → Scope Guard (Python — is this in-scope?)
    → Query Router (Python — SQL, vector, or both?)
    → Retrieval Layer (SQL + vector search)
    → Context Assembler (attach metric definitions, domain rules, entity context)
    → LLM Call (single, well-constructed prompt with everything it needs)
    → Output Validation (Python — sanity checks, consistency)
    → Confidence Scoring (Python — structured evaluation, not vibes)
    → Structured Response
```

Most of the intelligence is in the code around the LLM, not in multiple LLMs talking to each other.

**When to reconsider:** If you productize this and need genuinely autonomous subtasks (one agent researching while another analyzes industry trends, a third synthesizing both) or agents with different security boundaries (write-access agent separate from user-facing agent), multi-agent becomes justified. That's a v2 decision.

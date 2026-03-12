# ADR-002: No Agent Framework (No ADK, LangGraph, CrewAI, etc.)

**Decision:** Build directly on LLM API calls (Anthropic Python SDK) with custom Python orchestration. No agent framework.

**Context:** The current landscape includes Google ADK, LangGraph, CrewAI, AutoGen, OpenAI Agents SDK, and others. These frameworks provide abstractions for agent orchestration, tool management, state handling, and multi-agent coordination. The question is whether using one would accelerate this project.

**Why no framework:**

- **Transparency is the product.** Your whole thesis is "I understand what makes agents reliable in production." If you wrap that in a framework, the framework makes the architecture decisions, not you. A prospect looking at your repo should see your guardrail design, your confidence scoring, your metric registry — not ADK configuration files. Every piece should be visible, explainable, and intentional.
- **Orthogonal learning curve.** Time spent learning ADK's event-driven runtime, session management patterns, or LangGraph's graph-based state machines is time not spent on the metric registry, confidence scoring, and failure catalog. That's framework overhead with zero content or business value.
- **Dependency risk.** Agent frameworks are evolving rapidly. ADK's developer experience is still early-stage. If the framework changes its API, your reference implementation breaks. Direct API calls to Claude or GPT are stable and well-documented.
- **Portability.** Your target clients might be on Azure, AWS, GCP, or their own infrastructure. A project built on Google ADK signals "Google ecosystem." A project built on direct API calls with clean Python signals "I can work with whatever you have." This matters for consulting and sales.
- **The orchestration is simple.** Your agent's flow is: classify query → retrieve data → assemble context → call LLM → validate output → score confidence → format response. That's ~100-150 lines of orchestration code. A framework adds abstraction around something that doesn't need abstracting.

**What the stack looks like:**

```
anthropic Python SDK (LLM calls)
    + Python functions (tools: SQL queries, metric lookups, vector search)
    + Your guardrail logic (scope checking, validation, confidence)
    + Your response formatting
    + FastAPI (API layer)
    + Streamlit (demo UI)
```

No framework in between. Every decision is visible in the code.

**What frameworks solve that you don't need:**
- Multi-agent coordination → you have one agent
- Complex state machines with branching/looping → your flow is linear
- Managed deployment to cloud → you're deploying a Streamlit demo
- Session persistence across millions of users → you're demoing to prospects

**When to reconsider:** If you productize this into a platform with multiple agent configurations per client, persistent sessions, cloud deployment at scale, and multi-agent coordination — then LangGraph or ADK earns its weight. Evaluate frameworks based on actual production needs at that point, not speculative ones now.

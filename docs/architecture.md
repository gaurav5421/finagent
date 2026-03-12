# FinAgent Architecture

FinAgent is designed explicitly as a **single-agent** system with robust, deterministic modular tools surrounding the prompt execution. This avoids the latency, debuggability, and unreliability issues of many multi-agent setups.

## Request Flow

```mermaid
graph TD
    %% Define Nodes
    User([User Query])
    ScopeGuard{Scope Guard}
    QueryRouter[Query Router]
    RetSQL[(SQLite DB)]
    RetVec[(Vector DB)]
    Ctx[Context Assembler]
    LLM((Anthropic Claude))
    Val{Output Validation}
    Conf[Confidence Scorer]
    Fmt[Response Formatter]
    Out([Structured Response])
    Refuse([Graceful Refusal])
    DomainRules([Domain Rules])
    MetricReg([Metric Registry])
    EntityCtx([Entity Context])
    
    %% Define Flow
    User --> ScopeGuard
    ScopeGuard -- "Out of Scope" --> Refuse
    ScopeGuard -- "In Scope" --> QueryRouter
    
    QueryRouter -- "Numerical" --> RetSQL
    QueryRouter -- "Qualitative" --> RetVec
    
    RetSQL --> Ctx
    RetVec --> Ctx
    
    DomainRules -.-> Ctx
    MetricReg -.-> Ctx
    EntityCtx -.-> Ctx
    
    Ctx --> LLM
    LLM --> Val
    
    Val -- "Invalid Math/Structure" --> LLM
    Val -- "Valid" --> Conf
    
    Conf --> Fmt
    Fmt --> Out
```

## Component Overview

1. **Scope Guard**: Validates that queries are within the financial domain. Prevents hallucinations on advice or external topics.
2. **Retrieval**: Uses SQLite for definitive numerical lookups (e.g. `query_metric("AAPL", "revenue", 2023, "FY")`). 
3. **Context Assembly**: Intercepts the query entities and injects explicitly defined constraints from the `MetricRegistry`, `DomainRules`, and `EntityContext`.
4. **Validation & Confidence**: Checks generated numbers against logical bounds and scores the response objectively based on data availability, calculation complexity, comparability, and freshness.

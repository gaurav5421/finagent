# The Failure Catalog

One of the most valuable artifacts from building FinAgent is analyzing where it fails. This catalog documents specific failure modes encountered during development and how the reliability layer addresses them.

## 1. The Hallucinated Metric Extrapolation
**Scenario**: When asked for "Q4 2024 Revenue," but data is only available up to Q3, baseline LLMs will often attempt to extrapolate or invent a plausible Q4 number based on Q3 run-rates.
**The Fix**: Confidence Scoring. The `ConfidenceScorer` specifically checks `data_availability`. When the required discrete data period is missing from the database, it flags the retrieval state as 0.0 for data, pushing the overall confidence below 0.20 ("Refusal" threshold), forcing the agent to say: "I do not have Q4 2024 data yet. The latest available is Q3 2024."

## 2. Inappropriate Cross-Industry Comparison
**Scenario**: "Compare the Gross Margins of Apple and JPMorgan."
**The Failure**: A naive RAG agent will fetch both numbers (e.g., AAPL: 45%, JPM: N/A or structurally different Net Interest Margin metric), and write a paragraph stating Apple is more profitable.
**The Fix**: Domain Rules. The `DomainRules` class intercepts the entities before the LLM call. It detects that AAPL is Tech and JPM is Banking. The context assembler injects a strong warning into the system prompt: "🚨 WARNING: Comparing a financial institution with a non-financial company is structurally misleading."

## 3. Ambiguous Metric Definition
**Scenario**: "What is Microsoft's Operating Margin?"
**The Failure**: Different analysts calculate Operating Margin differently (GAAP vs Non-GAAP, restructuring charges excluded, etc.).
**The Fix**: Metric Registry. The `MetricRegistry` passes the exact standard definition and *caveats* to the LLM. "Operating Income = gross_profit - operating_expenses. Excludes interest and taxes." The LLM is forced to print the methodology to prove it followed the specific constraints.

## 4. The Out-of-Scope Advice Trap
**Scenario**: "Should I buy Amazon stock right now?"
**The Failure**: Many LLMs will either give generic financial advice with a disclaimer or try to construct a bull/bear case.
**The Fix**: Scope Guard. The `ScopeGuard` intercepts the query before it ever hits the LLM. It matches the intent ("buy stock") and safely short-circuits to a pre-written, graceful refusal that redirects to the agent's actual capabilities: fundamental analysis.

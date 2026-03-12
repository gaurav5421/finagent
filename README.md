# FinAgent: Production-Ready AI Agent for Financial Services

Most AI agents fail in production because they lack domain context, guardrails, and the ability to say "I don't know." **FinAgent** is a reference implementation showing what a production-ready agent looks like in financial services, utilizing SEC EDGAR filings.

## What it does

- **Query Understanding:** Accurately parses user inquiries regarding 10-15 well-known public companies.
- **Data Retrieval:** Retrieves relevant financial data from SEC EDGAR filings via structured SQL and vector search.
- **Verification and Guardrails:** Employs multiple guardrails to ensure output accuracy, source attribution, confidence scoring, and graceful failure handling.
- **Investigation:** Offers predefined, contextual follow-ups to delve deeper into an analysis.

## What makes it different

This project emphasizes the reliability layer over the RAG pipeline. It prioritizes predictable, consistent, and context-aware responses—essential in regulated domains. We avoid multi-agent frameworks or heavy ADK/LangGraph overhead in favor of transparent orchestration code.

## Architecture

Please review [docs/architecture.md](docs/architecture.md) for a detailed system design overview. 

### Why Single Agent and No Framework?
See our Architecture Decision Records (ADRs):
- [ADR 001: Why Single Agent, Not Multi-Agent](docs/adrs/001-single-agent.md)
- [ADR 002: Why No Agent Framework (No ADK/LangGraph/CrewAI)](docs/adrs/002-no-framework.md)

## Getting Started

1. Clone this repository:
```bash
git clone https://github.com/your-username/finagent.git
cd finagent
```

2. Create `.env` from the provided template and add your API keys:
```bash
cp .env.example .env
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Process and seed data (script coming soon)
```bash
python scripts/seed_data.py
```

5. Run the Streamlit demo UI (coming soon)
```bash
streamlit run ui/app.py
```

## Failure Catalog

To see how the agent handles what it *cannot* do, check out the [Failure Catalog (Coming soon)](docs/failure-catalog.md).

import logging
from typing import Dict, Any, List

# Placeholder for vector db client (e.g. chromadb)

logger = logging.getLogger(__name__)


class QueryRouter:
    """
    Determines whether a user query requires numerical data (SQL),
    qualitative data (Vector/RAG), or both.
    """

    @classmethod
    def route_query(cls, query: str) -> Dict[str, bool]:
        """
        Simple keyword-based routing for the reference implementation.
        In production, this would be an LLM classifier call or semantic router.
        """
        query_lower = query.lower()

        needs_numbers = any(
            kw in query_lower
            for kw in ["revenue", "margin", "income", "profit", "how much", "eps", "assets"]
        )
        needs_text = any(
            kw in query_lower
            for kw in ["why", "risk", "strategy", "management", "outlook", "explain"]
        )

        # If it doesn't match either specifically, default to both or just numbers
        # for financial queries
        if not needs_numbers and not needs_text:
            return {"sql": True, "vector": False}

        return {"sql": needs_numbers, "vector": needs_text}


class RetrievalPipeline:
    """
    Orchestrates data fetching based on the query routing.
    """

    def __init__(self, data_store):
        """
        data_store: instance of src.ingestion.data_store.DataStore
        """
        self.data_store = data_store
        # self.vector_db = VectorDB() # Placeholder

    def retrieve(
        self, query: str, tickers: List[str], metrics: List[str], periods: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Retrieves data for the identified entities, metrics, and periods.
        """
        route = QueryRouter.route_query(query)
        result = {"sql_data": [], "vector_data": []}

        if route["sql"]:
            # Perform SQL lookups
            for ticker in tickers:
                for metric in metrics:
                    for period in periods:
                        val = self.data_store.query_metric(
                            ticker, metric, period.get("year"), period.get("period")
                        )
                        if val is not None:
                            result["sql_data"].append(
                                {"ticker": ticker, "metric": metric, "period": period, "value": val}
                            )

        if route["vector"]:
            # Perform Vector search
            # Placeholder: results = self.vector_db.search(query, filter={"ticker": {"$in": tickers}})
            result["vector_data"] = ["Mocked vector result pointing to MD&A."]

        return result

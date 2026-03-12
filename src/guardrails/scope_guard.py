from typing import Tuple
import re


class ScopeGuard:
    """
    Prevents the agent from answering out-of-domain questions
    (e.g., stock price predictions, non-financial advice).
    """

    OUT_OF_SCOPE_PATTERNS = [
        r"(should\s+i\s+buy|invest|sell|trade)",
        r"(price\s+prediction|target\s+price)",
        r"(crypto|bitcoin|ethereum)",
        r"(what\s+is\s+the\s+meaning\s+of\s+life)",
        r"(who\s+is\s+the\s+ceo\s+of)",  # Maybe out of scope depending on definition, but let's say mostly financial metric focus
        r"(political|election)",
    ]

    @classmethod
    def analyze_query(cls, query: str) -> Tuple[bool, str]:
        """
        Analyzes the user query and determines if it is valid for the agent to process.
        Returns a tuple of (is_in_scope: bool, reason/refusal_message: str).
        """
        query_lower = query.lower()

        # Check explicit out of scope patterns
        for pattern in cls.OUT_OF_SCOPE_PATTERNS:
            if re.search(pattern, query_lower):
                if "buy" in query_lower or "invest" in query_lower:
                    return False, (
                        "I can't provide investment advice or stock recommendations. "
                        "What I can do is help you analyze the financial fundamentals — "
                        "revenue trends, margin analysis, cash flow health — so you have "
                        "better data for your own decision. Want to start there?"
                    )
                return False, (
                    "This question appears to be outside my domain of expertise. "
                    "I am specialized in analyzing SEC EDGAR financial filings for public companies. "
                    "I can answer questions about revenue, margins, and financial trends."
                )

        # Basic check for financial relevance
        # (in reality, an LLM classifier might be used here for higher recall)
        financial_keywords = [
            "revenue",
            "margin",
            "income",
            "profit",
            "assets",
            "debt",
            "cash",
            "trend",
            "quarter",
            "annual",
        ]
        if not any(k in query_lower for k in financial_keywords):
            # We don't necessarily want to block entirely on keyword missing, but we could flag it as partial
            pass

        return True, "Query is in scope."

from typing import List, Dict, Any


class MetricDecomposer:
    """
    Given a top-level metric anomaly or trend, maps out predefined
    investigation paths to drill down into the 'why'.
    """

    DECOMPOSITION_PATHS = {
        "revenue": {
            "dimensions": ["Segment", "Geography", "Price vs Volume"],
            "related_to_check": ["deferred_revenue", "customer_count_growth"],
        },
        "gross_margin": {
            "dimensions": ["COGS breakdown", "Segment Margin Contribution"],
            "related_to_check": ["revenue_growth", "inventory_writedowns", "supply_chain_costs"],
        },
        "operating_margin": {
            "dimensions": ["R&D vs SG&A", "Headcount changes", "Restructuring costs"],
            "related_to_check": ["gross_margin", "stock_based_compensation"],
        },
        "net_income": {
            "dimensions": ["Operating Income", "Interest Expense", "Taxes", "One-time items"],
            "related_to_check": ["tax_rate_changes", "debt_issuance"],
        },
    }

    @classmethod
    def get_decomposition_paths(cls, metric: str) -> Dict[str, Any]:
        """
        Returns structured paths to investigate a metric.
        """
        return cls.DECOMPOSITION_PATHS.get(
            metric,
            {
                "dimensions": ["Historical context (vs 3yr average)", "Peer comparison"],
                "related_to_check": [],
            },
        )

    @classmethod
    def generate_followup_queries(cls, metric: str, ticker: str) -> List[str]:
        """
        Generates concrete follow-up questions based on the decomposition paths.
        """
        paths = cls.get_decomposition_paths(metric)
        queries = []
        for dim in paths["dimensions"]:
            queries.append(f"How did {dim} impact {ticker}'s {metric}?")

        if paths["related_to_check"]:
            queries.append(f"Did {paths['related_to_check'][0]} play a role in the change?")

        return queries

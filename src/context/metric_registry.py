from typing import Dict, Any, List


class MetricRegistry:
    """
    Central registry for financial metrics, formulas, constraints, and caveats.
    Provides the LLM with explicit instructions on how to interpret each metric.
    """

    METRICS = {
        "revenue": {
            "id": "revenue",
            "name": "Revenue",
            "aliases": ["sales", "top line", "net sales"],
            "unit": "currency",
            "formula": "sum of total sales generated",
            "caveats": [
                "Financial companies (like banks) often report 'Net Interest Income' and 'Non-Interest Income' instead of standard industrial revenue.",
                "SaaS companies may emphasize Annual Recurring Revenue (ARR) which is distinct from GAAP revenue.",
            ],
            "related_metrics": ["gross_profit", "operating_income"],
        },
        "cost_of_revenue": {
            "id": "cost_of_revenue",
            "name": "Cost of Revenue (COGS)",
            "unit": "currency",
            "formula": "direct costs attributable to the production of goods/services",
            "caveats": [
                "Definition of COGS varies by industry — tech companies may exclude different items than manufacturers.",
                "Service businesses have lower/distinct cost of revenue profiles.",
            ],
            "related_metrics": ["gross_margin"],
        },
        "gross_margin": {
            "id": "gross_margin",
            "name": "Gross Margin",
            "unit": "percentage",
            "components": ["revenue", "cost_of_revenue"],
            "formula": "(revenue - cost_of_revenue) / revenue",
            "caveats": [
                "Definition of COGS varies by industry — tech companies may exclude different items than manufacturers.",
                "One-time charges can distort single-quarter margins.",
                "Compare within industry, not across industries (e.g., Apple vs Google is okay, Apple vs JPMorgan is misleading).",
            ],
            "related_metrics": ["operating_margin", "net_margin", "revenue_growth"],
            "typical_range": {"tech": [0.40, 0.85], "banking": [None, None]},
            "requires_normalization_for_comparison": True,
        },
        "operating_income": {
            "id": "operating_income",
            "name": "Operating Income",
            "unit": "currency",
            "formula": "gross_profit - operating_expenses",
            "caveats": ["Excludes interest and taxes."],
            "related_metrics": ["operating_margin", "ebitda"],
        },
        "net_income": {
            "id": "net_income",
            "name": "Net Income",
            "aliases": ["profit", "bottom line"],
            "unit": "currency",
            "formula": "total revenue - total expenses",
            "caveats": ["Can be distorted by one-time tax benefits, impairments, or divestitures."],
            "related_metrics": ["eps", "net_margin"],
        },
        "total_assets": {
            "id": "total_assets",
            "name": "Total Assets",
            "unit": "currency",
            "formula": "total_liabilities + stockholders_equity",
            "caveats": [
                "Banks will have significantly higher asset bases due to loans and deposits."
            ],
            "related_metrics": ["roa"],
        },
        "total_liabilities": {
            "id": "total_liabilities",
            "name": "Total Liabilities",
            "unit": "currency",
            "caveats": [],
            "related_metrics": ["debt_to_equity"],
        },
        "stockholders_equity": {
            "id": "stockholders_equity",
            "name": "Stockholders' Equity",
            "aliases": ["book value"],
            "unit": "currency",
            "formula": "total_assets - total_liabilities",
            "caveats": [
                "Can be negative due to large accumulated deficits or massive share buybacks (e.g., Home Depot, McDonald's)."
            ],
            "related_metrics": ["roe"],
        },
    }

    @classmethod
    def get_metric(cls, metric_id: str) -> Dict[str, Any]:
        """Returns the full definition for a given metric."""
        return cls.METRICS.get(metric_id, {})

    @classmethod
    def get_all_metric_names(cls) -> List[str]:
        """Returns all registered metric IDs."""
        return list(cls.METRICS.keys())

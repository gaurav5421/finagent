from typing import Dict


class ProvenanceTracker:
    """
    Tracks the lineage, source, and derived calculations for every claim.
    """

    @classmethod
    def create_citation(
        cls, metric: str, company: str, period: str, source_form: str, filed_date: str
    ) -> str:
        """
        Creates a standard citation string for data points.
        Format: 'AAPL 10-Q, Q3 2024, filed 2024-08-02'
        """
        return f"{company} {source_form}, {period}, filed {filed_date}"

    @classmethod
    def track_calculation(cls, metric_name: str, components: Dict[str, float], formula: str) -> str:
        """
        Generates a calculation chain to demonstrate how a derived value was calculated.
        Format: gross_margin = (revenue - cogs) / revenue = (94.9B - 41.3B) / 94.9B = 56.5%
        """
        # Simplistic demonstration
        # Needs to format large numbers to billions using a helper in a real app
        eval_str = formula
        for var, val in components.items():
            eval_str = eval_str.replace(var, str(val))
        try:
            # We don't actually eval here because the LLM will do the math,
            # this is for demonstrating the chain in the output structure.
            pass
        except Exception:
            pass

        return f"{metric_name} = {formula} = {eval_str}"

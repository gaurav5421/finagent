from typing import Dict, List


class ReasoningEngine:
    """
    Handles multi-step reasoning, query decomposition,
    and calculation verification logic.
    """

    @classmethod
    def decompose_query(cls, query: str) -> List[str]:
        """
        Breaks down a complex query into sequential sub-queries.
        Example: "Why did Apple's margin drop compared to last year?"
        -> [
            "What was Apple's margin this year?",
            "What was Apple's margin last year?",
            "What factors in the MD&A explain the difference?"
           ]
        """
        # Placeholder for LLM decomposition call
        # In a real implementation, we'd prompt the LLM to return a JSON array of sub-queries.
        return [query]

    @classmethod
    def verify_calculation(cls, formula: str, components: Dict[str, float], result: float) -> bool:
        """
        Verifies that the math the LLM produced is actually correct.
        This prevents the LLM from hallucinating arithmetic results.
        """
        # A simple eval-based verifier. Needs safe math parsing in prod.
        # But this acts as the deterministic mathematical guardrail.
        try:
            eval_str = formula
            for var, val in components.items():
                eval_str = eval_str.replace(var, str(val))
            calculated = eval(eval_str)
            # Check if derived value is within a rounding margin
            return abs(calculated - result) < 0.01
        except Exception:
            return False

from typing import Dict, Any


class ConfidenceScorer:
    """
    Evaluates the reliability of the agent's answer based on structural factors
    rather than LLM vibes.
    """

    @classmethod
    def calculate_score(
        cls,
        data_availability: float,
        calculation_complexity: float,
        comparability: float,
        freshness: float,
    ) -> Dict[str, Any]:
        """
        Calculates a composite confidence score [0.0 - 1.0].
        - data_availability: 1.0 (all data direct), 0.5 (some proxy), 0.0 (missing)
        - calculation_complexity: 1.0 (direct lookup), 0.8 (simple addition), 0.5 (multi-step derivation)
        - comparability: 1.0 (same industry, same fiscal periods), 0.3 (apples to oranges)
        - freshness: 1.0 (recent filing), 0.5 (older than 2 years)
        """
        # Weighted simple average
        weights = {"data": 0.4, "calc": 0.3, "comp": 0.2, "fresh": 0.1}

        score = (
            data_availability * weights["data"]
            + calculation_complexity * weights["calc"]
            + comparability * weights["comp"]
            + freshness * weights["fresh"]
        )

        level = "High"
        action = "States answer directly with source."

        if score < 0.20:
            level = "Refuse"
            action = "Explains why and suggests alternatives."
        elif score < 0.50:
            level = "Low"
            action = "Flags uncertainty, explains what's missing."
        elif score < 0.80:
            level = "Medium"
            action = "States answer with caveats and methodology."

        return {
            "score": round(score, 2),
            "level": level,
            "action": action,
            "factors": {
                "data_availability": data_availability,
                "calculation_complexity": calculation_complexity,
                "comparability": comparability,
                "freshness": freshness,
            },
        }

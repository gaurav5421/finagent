from typing import List, Dict, Any
from .decomposition import MetricDecomposer


class FollowUpWorkflow:
    """
    Manages the logic to suggest conversational follow-ups
    based on the current context and findings.
    """

    @classmethod
    def suggest_next_steps(cls, context: Dict[str, Any], current_answer: str) -> List[str]:
        """
        Suggests logical next steps.
        context should contain:
        - tickers involved
        - metrics discussed
        - any significant anomalies flagged (e.g., 'margin_drop': True)
        """
        follow_ups = []
        tickers = context.get("tickers", [])
        metrics = context.get("metrics", [])

        # 1. Provide decomposition if a single metric is primarily discussed
        if len(metrics) == 1 and tickers:
            follow_ups.extend(MetricDecomposer.generate_followup_queries(metrics[0], tickers[0]))

        # 2. Provide peer comparison if a single company is discussed
        if len(tickers) == 1 and len(metrics) == 1:
            ticker = tickers[0]
            metric = metrics[0]
            if ticker == "AAPL":
                follow_ups.append(f"How does {metric} compare to MSFT or GOOGL in the same period?")
            elif ticker == "JPM":
                follow_ups.append(f"How does {metric} compare to BAC or WFC?")

        # 3. Provide temporal trend if a single period is discussed
        if context.get("periods") and len(context["periods"]) == 1:
            period_str = f"{context['periods'][0]['year']} {context['periods'][0]['period']}"
            if tickers and metrics:
                follow_ups.append(
                    f"How does {tickers[0]}'s {metrics[0]} in {period_str} compare to the last 8 quarters?"
                )

        # Ensure we return at most 3 relevant follow-ups
        # Unique the list first
        seen = set()
        unique_follow_ups = []
        for f in follow_ups:
            if f not in seen:
                seen.add(f)
                unique_follow_ups.append(f)

        if not unique_follow_ups:
            unique_follow_ups = [
                "Would you like to analyze a different metric?",
                "Would you like to compare these results against a competitor?",
            ]

        return unique_follow_ups[:3]

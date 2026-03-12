from typing import Dict, Any


class ResponseFormatter:
    """
    Formats the final LLM output into a clean, structured UI-ready format.
    Ensures that provenance, methodology, and confidence are explicitly visualized.
    """

    @classmethod
    def format_terminal(cls, response: Dict[str, Any]) -> str:
        """
        Formats the response for terminal or log output.
        """
        answer = response.get("answer", "No answer provided.")
        methodology = response.get("methodology", "Direct retrieval.")
        sources = response.get("sources", ["No specific source cited."])
        confidence = response.get("confidence", {})
        conf_level = confidence.get("level", "UNKNOWN")
        conf_score = confidence.get("score", 0.0)
        follow_ups = response.get("follow_ups", [])

        output = [
            "┌─────────────────────────────────────────────┐",
            "│ Answer                                      │",
            f"│ {answer}",
            "├─────────────────────────────────────────────┤",
            "│ Methodology                                 │",
            f"│ {methodology}",
            "├─────────────────────────────────────────────┤",
            "│ Sources                                     │",
        ]

        for s in sources:
            output.append(f"│ • {s}")

        output.extend(
            [
                "├─────────────────────────────────────────────┤",
                f"│ Confidence: {conf_level.upper()} ({conf_score})",
                "├─────────────────────────────────────────────┤",
                "│ Explore Further                             │",
            ]
        )

        for f in follow_ups:
            output.append(f"│ → {f}")

        output.append("└─────────────────────────────────────────────┘")

        return "\n".join(output)

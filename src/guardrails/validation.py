from typing import Dict, Any, Tuple


class OutputValidator:
    """
    Performs sanity and consistency checks on the final response
    before it is returned to the user.
    """

    @classmethod
    def sanity_check_percentage(cls, metric: str, value: float) -> Tuple[bool, str]:
        """
        Check if a percentage metric (like margin) makes logical sense.
        """
        if "margin" in metric.lower():
            if (
                value > 1.0 or value < -2.0
            ):  # highly negative margins are possible but rare, >100% is impossible
                return (
                    False,
                    f"{metric} implies a margin of {value*100}%, which is structurally impossible or highly suspicious.",
                )
        return True, "Valid."

    @classmethod
    def consistency_check(cls, responses: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Ensure internal consistency within a response.
        For example, if net_income and revenue are present, net margin should align.
        """
        # Placeholder for complex consistency graph evaluation
        return True, "Valid."

    @classmethod
    def validate_llm_output(cls, structured_output: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validates the overall generated output and forces a retry if it fails structural rules.
        """
        if "answer" not in structured_output:
            return False, "Missing core answer block."

        # If confidence is marked High, ensure sources are present
        if structured_output.get("confidence_level", "").upper() == "HIGH":
            if not structured_output.get("sources"):
                return False, "High confidence claim must have explicit sources attached."

        return True, "Output Validated."

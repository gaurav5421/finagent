from typing import Dict, Any, Optional


class DomainRules:
    """
    Business rules, edge cases, and industry-specific constraints for the AI agent.
    """

    # Industry classifications to determine comparability
    INDUSTRY_MAP = {
        "AAPL": "Consumer Electronics / Tech",
        "MSFT": "Enterprise Software / Tech",
        "GOOGL": "Internet Content & Information / Tech",
        "AMZN": "Retail & Cloud Services / Tech",
        "JPM": "Diversified Banks / Financials",
    }

    # Rules regarding fiscal calendars vs calendar years
    FISCAL_YEAR_END_MAP = {
        "AAPL": "September",
        "MSFT": "June",
        "GOOGL": "December",
        "AMZN": "December",
        "JPM": "December",
    }

    @classmethod
    def check_comparability(cls, ticker1: str, ticker2: str) -> Dict[str, Any]:
        """
        Determines whether comparing two companies is valid and
        returns caveats if the comparison spans industries.
        """
        ind1 = cls.INDUSTRY_MAP.get(ticker1, "Unknown")
        ind2 = cls.INDUSTRY_MAP.get(ticker2, "Unknown")

        if ind1 == "Unknown" or ind2 == "Unknown":
            return {
                "valid": False,
                "caveat": "Cannot determine comparability due to missing industry data.",
            }

        # Simplified rule: If both are tech, they might be comparable.
        # If one is a bank and another is tech, comparison of margins/assets is highly discouraged.
        is_bank_involved = "Banks" in ind1 or "Banks" in ind2
        if is_bank_involved and ind1 != ind2:
            return {
                "valid": False,
                "caveat": f"Comparing a financial institution ({ticker1 if 'Bank' in ind1 else ticker2}) with a non-financial company is structurally misleading. Banks have fundamentally different balance sheets and revenue models.",
            }

        return {
            "valid": True,
            "caveat": "Always consider that business segment mixes differ even within the same broad sector.",
        }

    @classmethod
    def get_fiscal_alignment_warning(cls, ticker: str) -> Optional[str]:
        """Returns a warning if the company's fiscal year does not align with the calendar year."""
        month = cls.FISCAL_YEAR_END_MAP.get(ticker)
        if month and month != "December":
            return f"{ticker}'s fiscal year ends in {month}. Q1 is therefore not Jan-Mar."
        return None

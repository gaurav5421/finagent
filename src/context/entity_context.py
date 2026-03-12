from typing import Dict, Any


class EntityContext:
    """
    Provides company-specific context (e.g., business segments, recent events)
    to enrich the LLM's understanding prior to generating a response.
    """

    COMPANIES = {
        "AAPL": {
            "name": "Apple Inc.",
            "description": "Designs, manufactures, and markets smartphones, personal computers, tablets, wearables, and accessories worldwide.",
            "major_segments": [
                "iPhone",
                "Mac",
                "iPad",
                "Wearables, Home and Accessories",
                "Services",
            ],
            "notable_context": "Service revenue has become an increasingly important high-margin growth driver.",
        },
        "MSFT": {
            "name": "Microsoft Corporation",
            "description": "Develops, licenses, and supports software, services, devices, and solutions worldwide.",
            "major_segments": [
                "Productivity and Business Processes",
                "Intelligent Cloud",
                "More Personal Computing",
            ],
            "notable_context": "Azure cloud growth is heavily scrutinized. Completed Activision Blizzard acquisition.",
        },
        "AMZN": {
            "name": "Amazon.com, Inc.",
            "description": "Engages in the retail sale of consumer products and subscriptions through online and physical stores.",
            "major_segments": ["North America", "International", "AWS"],
            "notable_context": "AWS (Amazon Web Services) accounts for a disproportionate share of operating profit compared to retail operations.",
        },
        "GOOGL": {
            "name": "Alphabet Inc.",
            "description": "Offers various software, platforms, tech services, and hardware products.",
            "major_segments": [
                "Google Search",
                "YouTube Ads",
                "Google Network",
                "Google Cloud",
                "Other Bets",
            ],
            "notable_context": "Deeply reliant on advertising revenue, though Cloud is growing. Facing search antitrust scrutiny.",
        },
        "JPM": {
            "name": "JPMorgan Chase & Co.",
            "description": "Operates as a financial services company worldwide.",
            "major_segments": [
                "Consumer & Community Banking",
                "Corporate & Investment Bank",
                "Commercial Banking",
                "Asset & Wealth Management",
            ],
            "notable_context": "Acquired First Republic Bank in 2023. Net Interest Income (NII) is highly sensitive to interest rate policy.",
        },
    }

    @classmethod
    def get_context(cls, ticker: str) -> Dict[str, Any]:
        return cls.COMPANIES.get(ticker, {})

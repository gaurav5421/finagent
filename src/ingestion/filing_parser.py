import logging
import re
from typing import Dict, Any, List, Optional
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class FilingParser:
    """
    Parses financial data and text sections from SEC filings.
    Utilizes SEC's API for structured XBRL data and BeautifulSoup for text extraction.
    """

    # Mapping of common financial concepts to standard metric names
    # SEC XBRL tags vary significantly between companies.
    CONCEPT_MAP = {
        "revenue": [
            "Revenues",
            "SalesRevenueNet",
            "RevenueFromContractWithCustomerExcludingAssessedTax",
            "SalesRevenueGoodsNet",
        ],
        "cost_of_revenue": ["CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfServices"],
        "gross_profit": ["GrossProfit"],
        "operating_income": ["OperatingIncomeLoss"],
        "net_income": ["NetIncomeLoss"],
        "total_assets": ["Assets"],
        "total_liabilities": ["Liabilities"],
        "stockholders_equity": [
            "StockholdersEquity",
            "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
        ],
    }

    def __init__(self):
        pass

    def extract_metrics_from_facts(self, facts_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extracts and normalizes numerical metrics from the SEC company facts JSON.
        Returns a list of records: {metric, value, period, end_date, ...}
        """
        extracted = []
        us_gaap = facts_data.get("facts", {}).get("us-gaap", {})

        for standardized_metric, sec_tags in self.CONCEPT_MAP.items():
            for tag in sec_tags:
                if tag in us_gaap:
                    tag_data = us_gaap[tag]
                    # Typically facts are reported in USD
                    units = tag_data.get("units", {})
                    usd_data = units.get("USD", [])

                    for item in usd_data:
                        # Only take 10-K and 10-Q representations
                        if item.get("form") in ["10-K", "10-Q"]:
                            extracted.append(
                                {
                                    "metric": standardized_metric,
                                    "original_tag": tag,
                                    "value": item.get("val"),
                                    "start_date": item.get("start"),
                                    "end_date": item.get("end"),
                                    "fiscal_year": item.get("fy"),
                                    "fiscal_period": item.get("fp"),
                                    "form": item.get("form"),
                                    "filed_date": item.get("filed"),
                                }
                            )
                    # Once we find a matching tag that yields data, we could optionally break,
                    # but companies sometimes change tags over time, so we collect all and deduplicate later.

        return extracted

    def parse_mda_section(self, html_content: str) -> Optional[str]:
        """
        Heuristically extracts the Management's Discussion and Analysis (MD&A) section
        from a raw HTML 10-K or 10-Q filing.
        """
        # Parsing SEC HTML is notoriously difficult due to formatting inconsistencies.
        # This is a simplified extraction placeholder.
        soup = BeautifulSoup(html_content, "lxml")
        text = soup.get_text(separator="\n")

        # Simple regex heuristic to find the MD&A section
        # "Item 2. Management's Discussion and Analysis of Financial Condition and Results of Operations"
        mda_start = re.search(
            r"Item\s+[27]\.\s+Management['’]s\s+Discussion\s+and\s+Analysis", text, re.IGNORECASE
        )
        mda_end = re.search(
            r"Item\s+[38]\.\s+Quantitative\s+and\s+Qualitative\s+Disclosures", text, re.IGNORECASE
        )

        if mda_start and mda_end:
            return text[mda_start.end() : mda_end.start()].strip()

        return None

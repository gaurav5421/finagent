import os
import time
import httpx
import asyncio
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class EdgarClient:
    """
    Client for interacting with the SEC EDGAR API.
    Respects the SEC limits of 10 requests per second.
    Requires a valid User-Agent defined in the environment variables (e.g., SEC_EDGAR_USER_AGENT).
    """

    BASE_URL = "https://data.sec.gov/submissions/"
    COMPANY_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"

    def __init__(self, user_agent: Optional[str] = None):
        self.user_agent = user_agent or os.getenv("SEC_EDGAR_USER_AGENT")
        if not self.user_agent:
            raise ValueError(
                "SEC_EDGAR_USER_AGENT must be provided either as an argument or in environment variables."
            )
        self.headers = {
            "User-Agent": self.user_agent,
            "Accept-Encoding": "gzip, deflate",
            "Host": "data.sec.gov",
        }
        self.last_request_time = 0.0
        self.rate_limit_delay = 0.11  # slightly over 0.1 to reliably stay under 10 requests/second

    async def _rate_limit(self) -> None:
        """Enforces the 10 requests per second rate limit asynchronously."""
        now = time.time()
        time_since_last = now - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            await asyncio.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()

    async def get_cik_map(self) -> Dict[str, str]:
        """Fetches the mapping of tickers to CIKs."""
        await self._rate_limit()
        # The SEC company tickers endpoint is on www.sec.gov, not data.sec.gov
        headers = {
            "User-Agent": self.user_agent,
            "Accept-Encoding": "gzip, deflate",
            "Host": "www.sec.gov",
        }
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(self.COMPANY_TICKERS_URL, headers=headers)
                response.raise_for_status()
                data = response.json()
                # data is a dict: {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."}, ...}
                return {item["ticker"]: str(item["cik_str"]).zfill(10) for item in data.values()}
            except httpx.HTTPError as e:
                logger.error(f"Failed to fetch CIK map: {e}")
                raise

    async def get_company_submissions(self, cik: str) -> Dict[str, Any]:
        """Fetches all recent submissions for a given CIK."""
        await self._rate_limit()
        url = f"{self.BASE_URL}CIK{cik}.json"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error(f"Failed to fetch submissions for CIK {cik}: {e}")
                raise

    def filter_filings(
        self, submissions_data: Dict[str, Any], form_types: List[str], limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Filters submissions for specific form types and limits the results."""
        filings = []
        recent_filings = submissions_data.get("filings", {}).get("recent", {})
        if not recent_filings:
            return filings

        forms = recent_filings.get("form", [])
        accession_numbers = recent_filings.get("accessionNumber", [])
        filing_dates = recent_filings.get("filingDate", [])
        primary_documents = recent_filings.get("primaryDocument", [])

        count = 0
        for i, form in enumerate(forms):
            if count >= limit:
                break
            if form in form_types:
                cik_formatted = submissions_data["cik"].lstrip("0")
                acc_no = accession_numbers[i].replace("-", "")
                primary_doc = primary_documents[i]
                url = f"https://www.sec.gov/Archives/edgar/data/{cik_formatted}/{acc_no}/{primary_doc}"

                filing = {
                    "accession_number": accession_numbers[i],
                    "form": form,
                    "filing_date": filing_dates[i],
                    "document_url": url,
                }
                filings.append(filing)
        return filings

    async def get_company_facts(self, cik: str) -> Dict[str, Any]:
        """Fetches all XBRL company facts for a given CIK."""
        await self._rate_limit()
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error(f"Failed to fetch facts for CIK {cik}: {e}")
                raise

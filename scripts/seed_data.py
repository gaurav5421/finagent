import asyncio
import logging

# Assuming run from the root finagent folder
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ingestion.edgar_client import EdgarClient
from src.ingestion.filing_parser import FilingParser
from src.ingestion.data_store import DataStore

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

COMPANIES = [
    {"ticker": "AAPL", "name": "Apple Inc."},
    {"ticker": "MSFT", "name": "Microsoft Corporation"},
    {"ticker": "JPM", "name": "JPMorgan Chase & Co."},
    {"ticker": "AMZN", "name": "Amazon.com, Inc."},
    {"ticker": "GOOGL", "name": "Alphabet Inc."},
]


async def seed_data():
    client = EdgarClient(user_agent="YourName/FinAgentReference (your.email@example.com)")
    parser = FilingParser()
    store = DataStore()

    logger.info("Fetching CIK map...")
    cik_map = await client.get_cik_map()

    for comp in COMPANIES:
        ticker = comp["ticker"]
        name = comp["name"]

        # Look up CIK
        cik = cik_map.get(ticker)
        if not cik:
            logger.warning(f"Could not find CIK for {ticker}")
            continue

        logger.info(f"Processing {ticker} (CIK: {cik})...")
        store.upsert_company(cik, ticker, name)

        try:
            facts = await client.get_company_facts(cik)
            metrics = parser.extract_metrics_from_facts(facts)
            logger.info(f"Extracted {len(metrics)} metric records for {ticker}.")
            store.insert_financial_line_items(cik, metrics)
        except Exception as e:
            logger.error(f"Failed to process {ticker}: {e}")


async def run_quality_checks():
    store = DataStore()
    conn = store._get_connection()
    logger.info("\n--- Data Quality Report ---")

    # Check 1: Record counts by company
    logger.info("\nRecords by Company:")
    cursor = conn.execute(
        "SELECT c.ticker, COUNT(f.id) as cnt FROM companies c LEFT JOIN financial_line_items f ON c.cik = f.cik GROUP BY c.ticker"
    )
    for row in cursor:
        logger.info(f"  {row['ticker']}: {row['cnt']} records")

    # Check 2: Available metrics
    logger.info("\nAvailable Metrics overall:")
    cursor = conn.execute(
        "SELECT metric, COUNT(id) as cnt FROM financial_line_items GROUP BY metric ORDER BY cnt DESC"
    )
    for row in cursor:
        logger.info(f"  {row['metric']}: {row['cnt']} records")

    # Check 3: Do balance sheets balance? (Assets = Liabilities + Equity)
    # This is a simplified check for a specific company and period to ensure parsing works
    # Usually this requires aligning fiscal_year and fiscal_period exactly
    logger.info("\nBalance Sheet Sanity (Assets vs Liabilities+Equity) for AAPL (FY2023 FY):")
    assets = store.query_metric("AAPL", "total_assets", 2023, "FY")
    liab = store.query_metric("AAPL", "total_liabilities", 2023, "FY")
    equity = store.query_metric("AAPL", "stockholders_equity", 2023, "FY")

    if assets and liab and equity:
        diff = assets - (liab + equity)
        diff_pct = abs(diff) / assets * 100
        logger.info(f"  Assets: {assets:,.0f}")
        logger.info(f"  Liabilities + Equity: {(liab + equity):,.0f}")
        logger.info(f"  Difference: {diff:,.0f} ({diff_pct:.4f}%)")
        if diff_pct < 1.0:
            logger.info("  -> Balance Sheet Balances (within 1% threshold).")
        else:
            logger.warning("  -> Balance Sheet does NOT balance!")
    else:
        logger.info("  -> Incomplete data for balance sheet check (AAPL 2023 FY).")


if __name__ == "__main__":
    asyncio.run(seed_data())
    asyncio.run(run_quality_checks())

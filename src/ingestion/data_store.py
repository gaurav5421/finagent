import sqlite3
import os
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class DataStore:
    """
    SQLite wrapper for storing and querying financial data.
    """

    def __init__(self, db_path: str = "data/finagent.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self._initialize_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize_db(self) -> None:
        """Creates the necessary tables if they don't exist."""
        script = """
        CREATE TABLE IF NOT EXISTS companies (
            cik TEXT PRIMARY KEY,
            ticker TEXT,
            name TEXT
        );

        CREATE TABLE IF NOT EXISTS filings (
            accession_number TEXT PRIMARY KEY,
            cik TEXT,
            form TEXT,
            filing_date TEXT,
            document_url TEXT,
            FOREIGN KEY (cik) REFERENCES companies (cik)
        );

        CREATE TABLE IF NOT EXISTS financial_line_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cik TEXT,
            metric TEXT,
            value REAL,
            start_date TEXT,
            end_date TEXT,
            fiscal_year INTEGER,
            fiscal_period TEXT,
            form TEXT,
            filed_date TEXT,
            FOREIGN KEY (cik) REFERENCES companies (cik)
        );
        
        -- Creating indices for fast retrieval
        CREATE INDEX IF NOT EXISTS idx_financials_cik_metric_period ON financial_line_items(cik, metric, fiscal_year, fiscal_period);
        CREATE INDEX IF NOT EXISTS idx_filings_cik_date ON filings(cik, filing_date);

        CREATE TABLE IF NOT EXISTS filing_sections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            accession_number TEXT,
            section_name TEXT,
            text_content TEXT,
            FOREIGN KEY (accession_number) REFERENCES filings (accession_number)
        );
        """
        with self._get_connection() as conn:
            conn.executescript(script)
            conn.commit()
        logger.info(f"Database initialized at {self.db_path}")

    def upsert_company(self, cik: str, ticker: str, name: str) -> None:
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO companies (cik, ticker, name) VALUES (?, ?, ?) ON CONFLICT(cik) DO UPDATE SET ticker=excluded.ticker, name=excluded.name",
                (cik, ticker, name),
            )
            conn.commit()

    def insert_filing(
        self, accession_number: str, cik: str, form: str, filing_date: str, document_url: str
    ) -> None:
        with self._get_connection() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO filings (accession_number, cik, form, filing_date, document_url) VALUES (?, ?, ?, ?, ?)",
                (accession_number, cik, form, filing_date, document_url),
            )
            conn.commit()

    def insert_financial_line_items(self, cik: str, metrics: List[Dict[str, Any]]) -> None:
        """Bulk inserts financial metrics."""
        query = """
        INSERT INTO financial_line_items (cik, metric, value, start_date, end_date, fiscal_year, fiscal_period, form, filed_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        data = [
            (
                cik,
                m.get("metric"),
                m.get("value"),
                m.get("start_date"),
                m.get("end_date"),
                m.get("fiscal_year"),
                m.get("fiscal_period"),
                m.get("form"),
                m.get("filed_date"),
            )
            for m in metrics
        ]
        with self._get_connection() as conn:
            conn.executemany(query, data)
            conn.commit()

    def query_metric(
        self, ticker: str, metric: str, fiscal_year: int, fiscal_period: str
    ) -> Optional[float]:
        """Convenience method to look up a specific metric value."""
        query = """
        SELECT f.value 
        FROM financial_line_items f
        JOIN companies c ON f.cik = c.cik
        WHERE c.ticker = ? AND f.metric = ? AND f.fiscal_year = ? AND f.fiscal_period = ?
        ORDER BY f.end_date DESC
        LIMIT 1
        """
        with self._get_connection() as conn:
            row = conn.execute(query, (ticker, metric, fiscal_year, fiscal_period)).fetchone()
            if row:
                return row["value"]
            return None

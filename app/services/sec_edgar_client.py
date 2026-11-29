

import hashlib
import json
import os
import re
import time
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv


class SECClientError(Exception):
    """Raised when an SEC API request fails."""


class SECEdgarClient:
    """Client for retrieving company filings and XBRL facts from SEC EDGAR."""

    BASE_URL = "https://data.sec.gov"
    ARCHIVES_URL = "https://www.sec.gov/Archives/edgar/data"

    def __init__(
        self,
        cache_dir: str = "data/cache/sec",
        cache_ttl: int = 3600,
    ):
        load_dotenv()

        user_agent = os.getenv("SEC_USER_AGENT")

        if not user_agent or "@" not in user_agent:
            raise ValueError(
                "Configure SEC_USER_AGENT with an application name "
                "and contact email in your .env file."
            )

        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.cache_ttl = cache_ttl
        self.last_request_time = 0.0

        self.client = httpx.Client(
            headers={
                "User-Agent": user_agent,
                "Accept": "application/json",
                "Accept-Encoding": "gzip, deflate",
            },
            timeout=30.0,
        )

    @staticmethod
    def _normalize_cik(cik: str) -> str:
        """Validate and format a company CIK as ten digits."""

        if not re.fullmatch(r"\d{1,10}", cik):
            raise ValueError("CIK must contain between 1 and 10 digits.")

        return cik.zfill(10)

    def _get_cache_path(self, url: str) -> Path:
        """Generate a unique cache filename for an SEC URL."""

        cache_key = hashlib.sha256(url.encode()).hexdigest()
        return self.cache_dir / f"{cache_key}.json"

    def _get_json(self, url: str) -> dict[str, Any]:
        """Retrieve JSON from SEC, using local caching and rate limiting."""

        cache_path = self._get_cache_path(url)

        if cache_path.exists():
            age = time.time() - cache_path.stat().st_mtime

            if age < self.cache_ttl:
                return json.loads(cache_path.read_text(encoding="utf-8"))

        for attempt in range(3):
            try:
                # Keep requests at no more than 5 per second per client.
                elapsed = time.monotonic() - self.last_request_time
                wait_time = 0.2 - elapsed

                if wait_time > 0:
                    time.sleep(wait_time)

                self.last_request_time = time.monotonic()

                response = self.client.get(url)

                if response.status_code == 429 or response.status_code >= 500:
                    if attempt == 2:
                        response.raise_for_status()

                    retry_after = response.headers.get("Retry-After")

                    try:
                        delay = float(retry_after) if retry_after else 2 ** attempt
                    except ValueError:
                        delay = 2 ** attempt

                    time.sleep(min(delay, 30))
                    continue

                response.raise_for_status()
                data = response.json()

                cache_path.write_text(
                    json.dumps(data),
                    encoding="utf-8",
                )

                return data

            except (httpx.HTTPError, ValueError) as exc:
                if attempt == 2:
                    raise SECClientError(
                        f"SEC request failed: {exc}"
                    ) from exc

                time.sleep(2 ** attempt)

        raise SECClientError("SEC request failed after retries.")

    def get_company_submissions(self, cik: str) -> dict[str, Any]:
        """Retrieve company filing history from SEC."""

        cik = self._normalize_cik(cik)

        url = f"{self.BASE_URL}/submissions/CIK{cik}.json"

        return self._get_json(url)

    def get_company_facts(self, cik: str) -> dict[str, Any]:
        """Retrieve company XBRL facts from SEC."""

        cik = self._normalize_cik(cik)

        url = f"{self.BASE_URL}/api/xbrl/companyfacts/CIK{cik}.json"

        return self._get_json(url)

    def get_recent_10k_filings(self, cik: str) -> list[dict[str, Any]]:
        """Return recent 10-K filings with their SEC document URLs."""

        cik = self._normalize_cik(cik)
        submissions = self.get_company_submissions(cik)

        recent = submissions.get("filings", {}).get("recent", {})

        forms = recent.get("form", [])
        accessions = recent.get("accessionNumber", [])
        filing_dates = recent.get("filingDate", [])
        report_dates = recent.get("reportDate", [])
        documents = recent.get("primaryDocument", [])

        filings = []

        for index, form in enumerate(forms):
            if form != "10-K":
                continue

            accession = accessions[index]
            document = documents[index]

            document_url = (
                f"{self.ARCHIVES_URL}/{int(cik)}/"
                f"{accession.replace('-', '')}/{document}"
            )

            filings.append({
                "company_cik": cik,
                "form_type": form,
                "accession_number": accession,
                "filing_date": filing_dates[index],
                "report_date": (
                    report_dates[index]
                    if index < len(report_dates)
                    else None
                ),
                "primary_document_url": document_url,
            })

        return filings

    def close(self) -> None:
        """Close the HTTP connection."""

        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


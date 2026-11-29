
from pathlib import Path

import pytest

from app.knowledge.filing_parser import FilingParser
from app.knowledge.bm25_retriever import BM25Retriever


FILING_PATH = Path("data/cache/sec/filings/msft-20260630.htm")


@pytest.fixture
def indexed_filing():
    if not FILING_PATH.exists():
        pytest.skip("Cached Microsoft 10-K filing is not available.")

    html = FILING_PATH.read_text(encoding="utf-8")

    sections = FilingParser().parse(
        html,
        company_cik="0000789019",
        fiscal_year=2026,
    )

    retriever = BM25Retriever()
    retriever.index_sections(sections)

    return retriever


def test_search_finds_microsoft_mda(indexed_filing):
    results = indexed_filing.search("operating income", top_k=5)

    assert results
    assert any(result["item"] == "7" for result in results)


def test_search_finds_microsoft_risk_factors(indexed_filing):
    results = indexed_filing.search("cybersecurity risks", top_k=5)

    assert results
    assert any(result["item"] == "1A" for result in results)


def test_search_returns_filing_metadata(indexed_filing):
    results = indexed_filing.search("revenue", top_k=5)

    assert results
    assert all(result["company_cik"] == "0000789019" for result in results)
    assert all(result["fiscal_year"] == 2026 for result in results)
    assert all(result["passage_id"] for result in results)

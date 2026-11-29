
import pytest

from app.knowledge.bm25_retriever import BM25Retriever


@pytest.fixture
def sample_sections():
    return [
        {
            "company_cik": "0000789019",
            "fiscal_year": 2025,
            "item": "7",
            "text": "Microsoft revenue increased due to cloud computing growth.",
        },
        {
            "company_cik": "0000789019",
            "fiscal_year": 2025,
            "item": "1A",
            "text": "Cybersecurity threats and competition are key business risks.",
        },
        {
            "company_cik": "0001652044",
            "fiscal_year": 2025,
            "item": "7",
            "text": "Alphabet advertising revenue and cloud revenue increased.",
        },
    ]


def test_index_sections_creates_documents(sample_sections):
    retriever = BM25Retriever()
    retriever.index_sections(sample_sections)

    assert len(retriever.documents) == 3


def test_search_returns_relevant_passage(sample_sections):
    retriever = BM25Retriever()
    retriever.index_sections(sample_sections)

    results = retriever.search("cybersecurity threats", top_k=2)

    assert results
    assert results[0]["item"] == "1A"
    assert results[0]["company_cik"] == "0000789019"


def test_search_respects_top_k(sample_sections):
    retriever = BM25Retriever()
    retriever.index_sections(sample_sections)

    results = retriever.search("revenue cloud", top_k=1)

    assert len(results) <= 1


def test_search_returns_empty_for_unmatched_query(sample_sections):
    retriever = BM25Retriever()
    retriever.index_sections(sample_sections)

    results = retriever.search("volcanic eruption", top_k=5)

    assert results == []


def test_search_returns_empty_for_empty_index():
    retriever = BM25Retriever()

    assert retriever.search("revenue") == []


def test_search_rejects_invalid_top_k():
    retriever = BM25Retriever()

    with pytest.raises(ValueError):
        retriever.search("revenue", top_k=0)

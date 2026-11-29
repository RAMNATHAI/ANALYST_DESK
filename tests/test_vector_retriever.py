
import pytest

from app.knowledge.vector_retriever import VectorRetriever


@pytest.fixture
def retriever(tmp_path):
    vector_retriever = VectorRetriever(
        collection_name="test_filings"
    )
    vector_retriever.client = __import__("chromadb").PersistentClient(
        path=str(tmp_path / "vector_db")
    )
    vector_retriever.collection = (
        vector_retriever.client.get_or_create_collection(
            name="test_filings",
            embedding_function=vector_retriever.embedding_function,
            metadata={"hnsw:space": "cosine"},
        )
    )
    return vector_retriever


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
    ]


def test_index_sections(retriever, sample_sections):
    retriever.index_sections(sample_sections)

    assert retriever.collection.count() == 2


def test_search_returns_relevant_passage(retriever, sample_sections):
    retriever.index_sections(sample_sections)

    results = retriever.search(
        "cybersecurity threats",
        top_k=2,
    )

    assert results
    assert results[0]["item"] == "1A"


def test_search_returns_metadata(retriever, sample_sections):
    retriever.index_sections(sample_sections)

    results = retriever.search("cloud revenue", top_k=2)

    assert results
    assert results[0]["company_cik"] == "0000789019"
    assert results[0]["fiscal_year"] == 2025
    assert results[0]["passage_id"]


def test_search_rejects_invalid_top_k(retriever):
    with pytest.raises(ValueError):
        retriever.search("revenue", top_k=0)


def test_search_returns_empty_for_blank_query(retriever):
    assert retriever.search("   ") == []


from unittest.mock import Mock

import pytest

from app.knowledge.filings_kb import FilingsKnowledgeBase
from app.knowledge.passage_chunker import PassageChunker


@pytest.fixture
def knowledge_base():
    kb = FilingsKnowledgeBase.__new__(FilingsKnowledgeBase)

    kb.parser = Mock()
    kb.chunker = PassageChunker(max_chars=100, overlap_chars=10)
    kb.bm25 = Mock()
    kb.vector = Mock()
    kb.fusion = Mock()
    kb.reranker = Mock()

    kb.sections_by_id = {}
    kb.passages_by_id = {}

    return kb


@pytest.fixture
def sample_sections():
    return [
        {
            "company_cik": "0000789019",
            "fiscal_year": 2025,
            "item": "7",
            "text": "Revenue increased due to cloud growth.",
        },
        {
            "company_cik": "0000789019",
            "fiscal_year": 2025,
            "item": "1A",
            "text": "Cybersecurity risks affect the company.",
        },
    ]


def test_index_sections_stores_passages(knowledge_base, sample_sections):
    knowledge_base.index_sections(sample_sections)

    assert len(knowledge_base.sections_by_id) == 2
    assert len(knowledge_base.passages_by_id) == 2

    assert "0000789019-2025-ITEM-7" in knowledge_base.sections_by_id
    assert "0000789019-2025-ITEM-1A" in knowledge_base.sections_by_id


def test_index_sections_updates_both_retrievers(
    knowledge_base, sample_sections
):
    knowledge_base.index_sections(sample_sections)

    knowledge_base.bm25.index_sections.assert_called_once()
    knowledge_base.vector.index_sections.assert_called_once()

    bm25_passages = knowledge_base.bm25.index_sections.call_args[0][0]
    vector_passages = knowledge_base.vector.index_sections.call_args[0][0]

    assert len(bm25_passages) == 2
    assert len(vector_passages) == 2

    assert all("passage_id" in passage for passage in vector_passages)


def test_index_filing_parses_and_indexes(
    knowledge_base, sample_sections
):
    knowledge_base.parser.parse.return_value = sample_sections

    count = knowledge_base.index_filing(
        "<html>Filing</html>",
        "0000789019",
        2025,
    )

    assert count == 2
    knowledge_base.parser.parse.assert_called_once()
    knowledge_base.bm25.index_sections.assert_called_once()
    knowledge_base.vector.index_sections.assert_called_once()


def test_search_runs_hybrid_pipeline(knowledge_base):
    bm25_results = [{"passage_id": "A", "text": "Revenue growth"}]
    vector_results = [{"passage_id": "B", "text": "Cloud growth"}]
    fused_results = bm25_results + vector_results
    final_results = [bm25_results[0]]

    knowledge_base.bm25.search.return_value = bm25_results
    knowledge_base.vector.search.return_value = vector_results
    knowledge_base.fusion.fuse.return_value = fused_results
    knowledge_base.reranker.rerank.return_value = final_results

    results = knowledge_base.search("revenue growth", top_k=1)

    assert results == final_results
    knowledge_base.bm25.search.assert_called_once()
    knowledge_base.vector.search.assert_called_once()
    knowledge_base.fusion.fuse.assert_called_once()
    knowledge_base.reranker.rerank.assert_called_once()


def test_search_returns_empty_for_blank_query(knowledge_base):
    assert knowledge_base.search("   ") == []
    knowledge_base.bm25.search.assert_not_called()
    knowledge_base.vector.search.assert_not_called()


def test_search_rejects_invalid_top_k(knowledge_base):
    with pytest.raises(ValueError):
        knowledge_base.search("revenue", top_k=0)


def test_search_rejects_invalid_candidate_k(knowledge_base):
    with pytest.raises(ValueError):
        knowledge_base.search("revenue", candidate_k=0)

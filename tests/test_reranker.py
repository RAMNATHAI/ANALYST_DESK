
from unittest.mock import Mock

import pytest

from app.knowledge.reranker import PassageReranker


@pytest.fixture
def reranker():
    instance = PassageReranker.__new__(PassageReranker)
    instance.model = Mock()
    return instance


@pytest.fixture
def passages():
    return [
        {"passage_id": "A", "text": "Revenue increased by 10%."},
        {"passage_id": "B", "text": "Cybersecurity risks increased."},
        {"passage_id": "C", "text": "Operating income improved."},
    ]


def test_reranks_passages_by_score(reranker, passages):
    reranker.model.predict.return_value = [0.2, 0.9, 0.5]

    results = reranker.rerank(
        "What are the cybersecurity risks?",
        passages,
    )

    assert results[0]["passage_id"] == "B"
    assert results[1]["passage_id"] == "C"
    assert results[2]["passage_id"] == "A"


def test_respects_top_k(reranker, passages):
    reranker.model.predict.return_value = [0.2, 0.9, 0.5]

    results = reranker.rerank("financial performance", passages, top_k=2)

    assert len(results) == 2


def test_adds_rerank_scores(reranker, passages):
    reranker.model.predict.return_value = [0.2, 0.9, 0.5]

    results = reranker.rerank("financial performance", passages)

    assert results[0]["rerank_score"] == pytest.approx(0.9)


def test_returns_empty_for_blank_query(reranker, passages):
    results = reranker.rerank("   ", passages)

    assert results == []
    reranker.model.predict.assert_not_called()


def test_returns_empty_for_no_passages(reranker):
    results = reranker.rerank("revenue growth", [])

    assert results == []
    reranker.model.predict.assert_not_called()


def test_rejects_invalid_top_k(reranker):
    with pytest.raises(ValueError):
        reranker.rerank("revenue", [], top_k=0)

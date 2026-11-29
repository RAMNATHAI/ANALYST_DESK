
import pytest

from app.knowledge.rank_fusion import ReciprocalRankFusion


@pytest.fixture
def fusion():
    return ReciprocalRankFusion()


def test_fuses_two_ranked_lists(fusion):
    bm25_results = [
        {"passage_id": "A", "text": "Revenue"},
        {"passage_id": "B", "text": "Operating income"},
    ]

    vector_results = [
        {"passage_id": "B", "text": "Operating income"},
        {"passage_id": "C", "text": "Cloud growth"},
    ]

    results = fusion.fuse(
        [bm25_results, vector_results],
        top_k=3,
    )

    assert results[0]["passage_id"] == "B"
    assert len(results) == 3


def test_rrf_combines_scores(fusion):
    results = fusion.fuse([
        [{"passage_id": "A", "text": "Revenue"}],
        [{"passage_id": "A", "text": "Revenue"}],
    ])

    assert results[0]["rrf_score"] == pytest.approx(2 / 61)


def test_respects_top_k(fusion):
    results = fusion.fuse([
        [
            {"passage_id": "A"},
            {"passage_id": "B"},
            {"passage_id": "C"},
        ]
    ], top_k=2)

    assert len(results) == 2


def test_rejects_invalid_top_k(fusion):
    with pytest.raises(ValueError):
        fusion.fuse([], top_k=0)


def test_rejects_invalid_rrf_constant():
    with pytest.raises(ValueError):
        ReciprocalRankFusion(k=0)

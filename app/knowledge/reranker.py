
from typing import Any

from sentence_transformers import CrossEncoder


class PassageReranker:
    """Reranks retrieved filing passages against the research query."""

    def __init__(
        self,
        model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
    ) -> None:
        self.model = CrossEncoder(model_name)

    def rerank(
        self,
        query: str,
        passages: list[dict[str, Any]],
        top_k: int = 5,
    ) -> list[dict[str, Any]]:

        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        if not query.strip() or not passages:
            return []

        pairs = [
            (query, passage["text"])
            for passage in passages
        ]

        scores = self.model.predict(pairs)

        ranked = []

        for passage, score in zip(passages, scores):
            result = passage.copy()
            result["rerank_score"] = float(score)
            ranked.append(result)

        ranked.sort(
            key=lambda item: item["rerank_score"],
            reverse=True,
        )

        return ranked[:top_k]

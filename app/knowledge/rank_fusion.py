
from typing import Any


class ReciprocalRankFusion:
    """Combines multiple ranked retrieval result lists using RRF."""

    def __init__(self, k: int = 60) -> None:
        if k < 1:
            raise ValueError("k must be at least 1.")

        self.k = k

    def fuse(
        self,
        ranked_lists: list[list[dict[str, Any]]],
        top_k: int = 5,
    ) -> list[dict[str, Any]]:

        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        fused: dict[str, dict[str, Any]] = {}

        for ranked_list in ranked_lists:
            seen_in_list = set()

            for rank, result in enumerate(ranked_list, start=1):
                passage_id = result["passage_id"]

                if passage_id in seen_in_list:
                    continue

                seen_in_list.add(passage_id)

                if passage_id not in fused:
                    fused[passage_id] = {
                        **result,
                        "rrf_score": 0.0,
                    }

                fused[passage_id]["rrf_score"] += (
                    1.0 / (self.k + rank)
                )

        results = sorted(
            fused.values(),
            key=lambda item: item["rrf_score"],
            reverse=True,
        )

        return results[:top_k]

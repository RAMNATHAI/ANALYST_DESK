

import re
from typing import Any

from rank_bm25 import BM25Okapi


class BM25Retriever:
    """Keyword-based retrieval over SEC filing passages."""

    def __init__(self) -> None:
        self.documents: list[dict[str, Any]] = []
        self.index: BM25Okapi | None = None

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return re.findall(r"[a-zA-Z0-9]+", text.lower())

    def index_sections(
        self,
        sections: list[dict[str, Any]],
    ) -> None:
        self.documents = []

        for section in sections:
            text = section.get("text", "").strip()

            if not text:
                continue

            passage_id = section.get("passage_id")

            if not passage_id:
                passage_id = (
                    f"{section['company_cik']}-"
                    f"{section['fiscal_year']}-"
                    f"ITEM-{section['item']}"
                )

            document = {
                **section,
                "passage_id": passage_id,
                "text": text,
            }

            self.documents.append(document)

        if not self.documents:
            self.index = None
            return

        tokenized_documents = [
            self._tokenize(document["text"])
            for document in self.documents
        ]

        self.index = BM25Okapi(tokenized_documents)

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:

        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        if self.index is None:
            return []

        query_tokens = self._tokenize(query)

        if not query_tokens:
            return []

        scores = self.index.get_scores(query_tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True,
        )

        results = []

        for index in ranked_indices:
            if scores[index] <= 0:
                continue

            result = self.documents[index].copy()
            result["score"] = float(scores[index])
            results.append(result)

            if len(results) >= top_k:
                break

        return results

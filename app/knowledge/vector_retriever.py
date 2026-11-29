
from typing import Any

import chromadb
from chromadb.utils import embedding_functions


class VectorRetriever:
    """Semantic retrieval over parsed SEC filing sections."""

    def __init__(self, collection_name: str = "sec_filings") -> None:
        self.client = chromadb.PersistentClient(
            path="data/vector_db"
        )

        self.embedding_function = (
            embedding_functions.DefaultEmbeddingFunction()
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"},
        )

    def index_sections(
        self,
        sections: list[dict[str, Any]],
    ) -> None:
        for section in sections:
            text = section.get("text", "").strip()

            if not text:
                continue

            passage_id = (
                f"{section['company_cik']}-"
                f"{section['fiscal_year']}-"
                f"ITEM-{section['item']}"
            )

            self.collection.upsert(
                ids=[passage_id],
                documents=[text],
                metadatas=[{
                    "company_cik": section["company_cik"],
                    "fiscal_year": section["fiscal_year"],
                    "item": section["item"],
                }],
            )

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:

        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        if not query.strip():
            return []

        results = self.collection.query(
            query_texts=[query],
            n_results=min(top_k, self.collection.count()),
        )

        matches = []

        if not results["ids"] or not results["ids"][0]:
            return matches

        for i, passage_id in enumerate(results["ids"][0]):
            metadata = results["metadatas"][0][i]

            matches.append({
                "passage_id": passage_id,
                "company_cik": metadata["company_cik"],
                "fiscal_year": metadata["fiscal_year"],
                "item": metadata["item"],
                "text": results["documents"][0][i],
                "score": 1 - results["distances"][0][i],
            })

        return matches

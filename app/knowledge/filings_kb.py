from typing import Any

from app.knowledge.filing_parser import FilingParser
from app.knowledge.passage_chunker import PassageChunker
from app.knowledge.bm25_retriever import BM25Retriever
from app.knowledge.vector_retriever import VectorRetriever
from app.knowledge.rank_fusion import ReciprocalRankFusion
from app.knowledge.reranker import PassageReranker


class FilingsKnowledgeBase:
    """Coordinates filing ingestion and hybrid evidence retrieval."""

    def __init__(
        self,
        collection_name: str = "sec_filings",
        reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
    ) -> None:
        self.parser = FilingParser()
        self.chunker = PassageChunker()
        self.bm25 = BM25Retriever()
        self.vector = VectorRetriever(collection_name)
        self.fusion = ReciprocalRankFusion()
        self.reranker = PassageReranker(reranker_model)

        self.sections_by_id: dict[str, dict[str, Any]] = {}
        self.passages_by_id: dict[str, dict[str, Any]] = {}

    def index_filing(
        self,
        html: str,
        company_cik: str,
        fiscal_year: int,
    ) -> int:
        sections = self.parser.parse(html, company_cik, fiscal_year)
        self.index_sections(sections)
        return len(sections)

    def index_sections(self, sections: list[dict[str, Any]]) -> None:
        new_passages = []

        for section in sections:
            section_id = (
                f"{section['company_cik']}-"
                f"{section['fiscal_year']}-"
                f"ITEM-{section['item']}"
            )
            self.sections_by_id[section_id] = section

            passages = self.chunker.chunk_section(section)

            for passage in passages:
                passage_id = passage["passage_id"]
                self.passages_by_id[passage_id] = passage
                new_passages.append(passage)

        self.bm25.index_sections(list(self.passages_by_id.values()))
        self.vector.index_sections(new_passages)

    def search(
        self,
        query: str,
        top_k: int = 5,
        candidate_k: int = 20,
    ) -> list[dict[str, Any]]:
        if top_k <= 0 or candidate_k <= 0:
            raise ValueError("top_k and candidate_k must be positive.")

        if not query.strip():
            return []

        bm25_results = self.bm25.search(query, top_k=candidate_k)
        vector_results = self.vector.search(query, top_k=candidate_k)

        fused_results = self.fusion.fuse(
            [bm25_results, vector_results],
            top_k=candidate_k,
        )

        return self.reranker.rerank(
            query,
            fused_results,
            top_k=top_k,
        )

from typing import Any

from fastmcp import FastMCP

from app.knowledge.filings_kb import FilingsKnowledgeBase


mcp = FastMCP("AnalystDesk Filings Knowledge Base")

knowledge_base: FilingsKnowledgeBase | None = None


def get_knowledge_base() -> FilingsKnowledgeBase:
    """Initialize the knowledge base when first needed."""

    global knowledge_base

    if knowledge_base is None:
        knowledge_base = FilingsKnowledgeBase(
            collection_name="sec_filings"
        )

    return knowledge_base


@mcp.tool
def search_filings(
    query: str,
    top_k: int = 5,
    candidate_k: int = 20,
) -> list[dict[str, Any]]:
    """Search SEC filing passages using hybrid retrieval and reranking."""

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    results = get_knowledge_base().search(
        query=query,
        top_k=top_k,
        candidate_k=candidate_k,
    )

    return results


@mcp.tool
def index_filing(
    html: str,
    company_cik: str,
    fiscal_year: int,
) -> dict[str, int]:
    """Parse and index an SEC filing into the knowledge base."""

    section_count = get_knowledge_base().index_filing(
        html=html,
        company_cik=company_cik,
        fiscal_year=fiscal_year,
    )

    return {
        "sections_indexed": section_count,
        "passages_indexed": len(
            get_knowledge_base().passages_by_id
        ),
    }


if __name__ == "__main__":
    mcp.run()

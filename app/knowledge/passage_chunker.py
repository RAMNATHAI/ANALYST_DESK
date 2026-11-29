
from typing import Any


class PassageChunker:
    """Splits filing sections into smaller passages while preserving metadata."""

    def __init__(
        self,
        max_chars: int = 3000,
        overlap_chars: int = 300,
    ) -> None:
        if max_chars <= 0:
            raise ValueError("max_chars must be positive.")
        if overlap_chars < 0 or overlap_chars >= max_chars:
            raise ValueError("overlap_chars must be smaller than max_chars.")

        self.max_chars = max_chars
        self.overlap_chars = overlap_chars

    def chunk_section(
        self,
        section: dict[str, Any],
    ) -> list[dict[str, Any]]:
        text = section["text"].strip()

        if not text:
            return []

        chunks = []
        start = 0
        chunk_number = 1

        while start < len(text):
            end = min(start + self.max_chars, len(text))

            if end < len(text):
                boundary = text.rfind(" ", start, end)
                if boundary > start:
                    end = boundary

            passage_text = text[start:end].strip()

            if passage_text:
                chunks.append({
                    **section,
                    "passage_id": (
                        f"{section['company_cik']}-"
                        f"{section['fiscal_year']}-"
                        f"ITEM-{section['item']}-"
                        f"{chunk_number}"
                    ),
                    "text": passage_text,
                    "chunk_number": chunk_number,
                })
                chunk_number += 1

            if end >= len(text):
                break

            start = end - self.overlap_chars

        return chunks

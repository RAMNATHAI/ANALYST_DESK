
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class ResearchRequest(BaseModel):
    """Represents an analyst's equity research request."""

    companies: list[str] = Field(min_length=1, max_length=5)

    research_question: str = Field(
        min_length=10,
        max_length=2000,
    )

    start_fiscal_year: int = Field(ge=1900, le=2100)
    end_fiscal_year: int = Field(ge=1900, le=2100)

    analysis_types: list[
        Literal[
            "financial_performance",
            "peer_comparison",
            "risk_analysis",
        ]
    ] = Field(min_length=1)

    output_format: Literal[
        "research_note",
        "analytical_summary",
    ] = "research_note"

    @model_validator(mode="after")
    def validate_fiscal_year_range(self):
        if self.start_fiscal_year > self.end_fiscal_year:
            raise ValueError(
                "Start fiscal year cannot exceed end fiscal year."
            )

        return self

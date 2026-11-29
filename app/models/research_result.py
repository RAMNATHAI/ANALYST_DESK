
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class ResearchFinding(BaseModel):
    """A research conclusion supported by financial evidence."""

    statement: str = Field(min_length=1, max_length=2000)

    supporting_fact_ids: list[str] = Field(min_length=1)


class ResearchCalculation(BaseModel):
    """A calculation performed using verified financial facts."""

    metric_name: str = Field(min_length=1, max_length=150)

    formula: str = Field(min_length=1, max_length=500)

    result: Decimal

    unit: str = Field(min_length=1, max_length=50)

    input_fact_ids: list[str] = Field(min_length=1)


class ResearchResult(BaseModel):
    """Structured output produced by the research agent."""

    request_id: str = Field(min_length=1)

    company_ciks: list[str] = Field(min_length=1)

    summary: str = Field(min_length=1, max_length=5000)

    findings: list[ResearchFinding] = Field(min_length=1)

    calculations: list[ResearchCalculation] = Field(
        default_factory=list
    )

    status: Literal[
        "draft",
        "completed",
        "needs_review",
        "failed",
    ] = "draft"

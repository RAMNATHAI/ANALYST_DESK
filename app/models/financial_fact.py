from pydantic import BaseModel, Field, model_validator
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class FinancialFact(BaseModel):
    """Represents a financial fact extracted from SEC XBRL data."""

    company_cik: str = Field(pattern=r"^\d{10}$")

    concept: str = Field(min_length=1, max_length=150)

    value: Decimal

    unit: Literal["USD", "shares", "USD/shares", "pure"]

    period_start: date | None = None
    period_end: date

    fiscal_year: int = Field(ge=1900, le=2100)

    accession_number: str = Field(
        pattern=r"^\d{10}-\d{2}-\d{6}$"
    )

    source_fact_id: str = Field(min_length=1, max_length=200)

    form_type: Literal["10-K", "10-Q"]
    @model_validator(mode="after")
    def validate_reporting_period(self):
        if (
            self.period_start is not None
            and self.period_start > self.period_end
        ):
            raise ValueError(
                "Period start cannot be after period end."
            )

        return self

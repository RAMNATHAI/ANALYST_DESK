
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class Filing(BaseModel):
    """Represents an SEC filing submitted by a public company."""

    company_cik: str = Field(pattern=r"^\d{10}$")

    accession_number: str = Field(
        pattern=r"^\d{10}-\d{2}-\d{6}$"
    )

    form_type: Literal["10-K", "10-Q", "8-K"]

    filing_date: date
    report_period: date

    fiscal_year: int = Field(ge=1900, le=2100)

    primary_document_url: HttpUrl

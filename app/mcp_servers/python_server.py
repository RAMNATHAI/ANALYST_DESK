
from datetime import date
from decimal import Decimal
from typing import Literal

from fastmcp import FastMCP

from app.models.financial_fact import FinancialFact
from app.tools.financial_calculator_tool import FinancialCalculatorTool


mcp = FastMCP("AnalystDesk Python Server")

calculator = FinancialCalculatorTool()


@mcp.tool
def calculate_margin(
    company_cik: str,
    numerator_concept: str,
    numerator_value: Decimal,
    numerator_fact_id: str,
    revenue_concept: str,
    revenue_value: Decimal,
    revenue_fact_id: str,
    period_start: date,
    period_end: date,
    fiscal_year: int,
    accession_number: str,
    form_type: Literal["10-K", "10-Q"],
) -> dict:
    """Calculate a financial margin from two verified USD facts."""

    numerator = FinancialFact(
        company_cik=company_cik,
        concept=numerator_concept,
        value=numerator_value,
        unit="USD",
        period_start=period_start,
        period_end=period_end,
        fiscal_year=fiscal_year,
        accession_number=accession_number,
        source_fact_id=numerator_fact_id,
        form_type=form_type,
    )

    revenue = FinancialFact(
        company_cik=company_cik,
        concept=revenue_concept,
        value=revenue_value,
        unit="USD",
        period_start=period_start,
        period_end=period_end,
        fiscal_year=fiscal_year,
        accession_number=accession_number,
        source_fact_id=revenue_fact_id,
        form_type=form_type,
    )

    result = calculator.calculate_margin(
        numerator,
        revenue,
        "Operating Margin",
    )

    return result.model_dump(mode="json")


if __name__ == "__main__":
    mcp.run()

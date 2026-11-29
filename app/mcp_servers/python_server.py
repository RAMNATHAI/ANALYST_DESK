
from decimal import Decimal

from fastmcp import FastMCP

from app.models.financial_fact import FinancialFact
from app.tools.financial_calculator_tool import FinancialCalculatorTool


mcp = FastMCP("AnalystDesk Python Server")

calculator = FinancialCalculatorTool()


@mcp.tool
def calculate_margin(
    numerator_value: Decimal,
    revenue_value: Decimal,
    numerator_fact_id: str,
    revenue_fact_id: str,
) -> dict:
    """Calculate a financial margin from two verified USD facts."""

    numerator = FinancialFact(
        company_cik="0000789019",
        concept="OperatingIncomeLoss",
        value=numerator_value,
        unit="USD",
        period_start="2025-07-01",
        period_end="2026-06-30",
        fiscal_year=2026,
        accession_number="0001193125-26-323660",
        source_fact_id=numerator_fact_id,
        form_type="10-K",
    )

    revenue = FinancialFact(
        company_cik="0000789019",
        concept="Revenue",
        value=revenue_value,
        unit="USD",
        period_start="2025-07-01",
        period_end="2026-06-30",
        fiscal_year=2026,
        accession_number="0001193125-26-323660",
        source_fact_id=revenue_fact_id,
        form_type="10-K",
    )

    result = calculator.calculate_margin(
        numerator,
        revenue,
        "Operating Margin",
    )

    return result.model_dump(mode="json")


if __name__ == "__main__":
    mcp.run()


from datetime import date
from decimal import Decimal

from app.models.financial_fact import FinancialFact
from app.tools.financial_calculator_tool import FinancialCalculatorTool


def create_fact(concept, value, fact_id):
    return FinancialFact(
        company_cik="0000789019",
        concept=concept,
        value=Decimal(str(value)),
        unit="USD",
        period_start=date(2025, 7, 1),
        period_end=date(2026, 6, 30),
        fiscal_year=2026,
        accession_number="0001193125-26-323660",
        source_fact_id=fact_id,
        form_type="10-K",
    )


def test_financial_calculator_tool_calculates_margin():
    tool = FinancialCalculatorTool()

    operating_income = create_fact(
        "OperatingIncomeLoss", 150, "fact_operating_income"
    )
    revenue = create_fact(
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        300,
        "fact_revenue",
    )

    result = tool.calculate_margin(
        operating_income,
        revenue,
        "Operating Margin",
    )

    assert result.result == Decimal("50")
    assert result.unit == "%"
    assert len(result.input_fact_ids) == 2


def test_financial_calculator_tool_calculates_growth():
    tool = FinancialCalculatorTool()

    previous = create_fact(
        "Revenue", 200, "previous_revenue"
    )

    current = create_fact(
        "Revenue", 250, "current_revenue"
    ).model_copy(
        update={
            "period_start": date(2026, 7, 1),
            "period_end": date(2027, 6, 30),
            "fiscal_year": 2027,
        }
    )

    result = tool.calculate_growth(
        current,
        previous,
        "Revenue Growth",
    )

    assert result.result == Decimal("25")
    assert result.unit == "%"

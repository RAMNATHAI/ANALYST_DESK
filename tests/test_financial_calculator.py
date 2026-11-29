
from datetime import date
from decimal import Decimal

import pytest

from app.models.financial_fact import FinancialFact
from app.services.financial_calculator import FinancialCalculator


def create_fact(concept, value, fact_id, start, end):
    return FinancialFact(
        company_cik="0000789019",
        concept=concept,
        value=Decimal(str(value)),
        unit="USD",
        period_start=date.fromisoformat(start),
        period_end=date.fromisoformat(end),
        fiscal_year=2026,
        accession_number="0001193125-26-323660",
        source_fact_id=fact_id,
        form_type="10-K",
    )


def test_calculates_operating_margin():
    operating_income = create_fact(
        "OperatingIncomeLoss",
        155237000000,
        "operating-income-2026",
        "2025-07-01",
        "2026-06-30",
    )

    revenue = create_fact(
        "Revenue",
        331839000000,
        "revenue-2026",
        "2025-07-01",
        "2026-06-30",
    )

    result = FinancialCalculator().calculate_margin(
        operating_income,
        revenue,
        "Operating Margin",
    )

    assert result.result.quantize(Decimal("0.01")) == Decimal("46.78")
    assert len(result.input_fact_ids) == 2


def test_calculates_revenue_growth():
    current = create_fact(
        "Revenue",
        331839000000,
        "revenue-2026",
        "2025-07-01",
        "2026-06-30",
    )

    previous = create_fact(
        "Revenue",
        281724000000,
        "revenue-2025",
        "2024-07-01",
        "2025-06-30",
    )

    result = FinancialCalculator().calculate_growth(
        current,
        previous,
        "Revenue Growth",
    )

    expected = (
        (Decimal("331839000000") - Decimal("281724000000"))
        / Decimal("281724000000")
    ) * Decimal("100")

    assert result.result == expected
    assert len(result.input_fact_ids) == 2


def test_rejects_zero_revenue():
    operating_income = create_fact(
        "OperatingIncomeLoss",
        100,
        "operating-income",
        "2025-07-01",
        "2026-06-30",
    )

    revenue = create_fact(
        "Revenue",
        0,
        "revenue",
        "2025-07-01",
        "2026-06-30",
    )

    with pytest.raises(ValueError, match="Revenue cannot be zero"):
        FinancialCalculator().calculate_margin(
            operating_income,
            revenue,
            "Operating Margin",
        )


def test_rejects_different_companies():
    current = create_fact(
        "Revenue",
        200,
        "revenue-current",
        "2025-07-01",
        "2026-06-30",
    )

    previous = create_fact(
        "Revenue",
        100,
        "revenue-previous",
        "2024-07-01",
        "2025-06-30",
    )

    previous.company_cik = "0001652044"

    with pytest.raises(ValueError, match="same company"):
        FinancialCalculator().calculate_growth(
            current,
            previous,
            "Revenue Growth",
        )

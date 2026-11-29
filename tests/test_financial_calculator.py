
from datetime import date
from decimal import Decimal

import pytest

from app.models.financial_fact import FinancialFact
from app.services.financial_calculator import FinancialCalculator



def create_fact(
    concept,
    value,
    fact_id,
    start,
    end,
    company_cik="0000789019",
    fiscal_year=2026,
    unit="USD",
):
    return FinancialFact(
        company_cik=company_cik,
        concept=concept,
        value=Decimal(str(value)),
        unit=unit,
        period_start=date.fromisoformat(start),
        period_end=date.fromisoformat(end),
        fiscal_year=fiscal_year,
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

def test_allows_peer_comparison_with_different_fiscal_year_ends():
    microsoft = create_fact(
        "OperatingIncomeLoss",
        155237000000,
        "microsoft-operating-income",
        "2025-07-01",
        "2026-06-30",
        company_cik="0000789019",
    )

    alphabet = create_fact(
        "OperatingIncomeLoss",
        129000000000,
        "alphabet-operating-income",
        "2026-01-01",
        "2026-12-31",
        company_cik="0001652044",
    )

    FinancialCalculator().validate_peer_comparison(
        microsoft,
        alphabet,
    )


def test_rejects_peer_comparison_with_different_fiscal_years():
    first = create_fact(
        "Revenue", 100, "fact-1",
        "2025-07-01", "2026-06-30",
    )

    second = create_fact(
        "Revenue", 200, "fact-2",
        "2024-01-01", "2024-12-31",
        company_cik="0001652044",
        fiscal_year=2024,
    )

    with pytest.raises(ValueError, match="same fiscal year"):
        FinancialCalculator().validate_peer_comparison(first, second)


def test_rejects_peer_comparison_with_different_concepts():
    first = create_fact(
        "Revenue", 100, "fact-1",
        "2025-07-01", "2026-06-30",
    )

    second = create_fact(
        "OperatingIncomeLoss", 50, "fact-2",
        "2026-01-01", "2026-12-31",
        company_cik="0001652044",
    )

    with pytest.raises(ValueError, match="same financial concept"):
        FinancialCalculator().validate_peer_comparison(first, second)


def test_rejects_peer_comparison_with_different_units():
    first = create_fact(
        "Revenue", 100, "fact-1",
        "2025-07-01", "2026-06-30",
    )

    second = create_fact(
        "Revenue", 50, "fact-2",
        "2026-01-01", "2026-12-31",
        company_cik="0001652044",
        unit="shares",
    )

    with pytest.raises(ValueError, match="matching units"):
        FinancialCalculator().validate_peer_comparison(first, second)

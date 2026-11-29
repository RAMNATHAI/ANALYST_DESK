
import pytest
from datetime import date
from decimal import Decimal
from pydantic import ValidationError

from app.models.financial_fact import FinancialFact


def test_valid_financial_fact():
    fact = FinancialFact(
        company_cik="0000789019",
        concept="Revenues",
        value=Decimal("245122000000"),
        unit="USD",
        period_start=date(2023, 7, 1),
        period_end=date(2024, 6, 30),
        fiscal_year=2024,
        accession_number="0000789019-24-000123",
        source_fact_id="us-gaap:Revenues",
        form_type="10-K",
    )

    assert fact.value == Decimal("245122000000")
    assert fact.unit == "USD"
    assert fact.fiscal_year == 2024


def test_invalid_cik_is_rejected():
    with pytest.raises(ValidationError):
        FinancialFact(
            company_cik="789019",
            concept="Revenues",
            value=Decimal("245122000000"),
            unit="USD",
            period_end=date(2024, 6, 30),
            fiscal_year=2024,
            accession_number="0000789019-24-000123",
            source_fact_id="us-gaap:Revenues",
            form_type="10-K",
        )


def test_invalid_unit_is_rejected():
    with pytest.raises(ValidationError):
        FinancialFact(
            company_cik="0000789019",
            concept="Revenues",
            value=Decimal("245122000000"),
            unit="EURO",
            period_end=date(2024, 6, 30),
            fiscal_year=2024,
            accession_number="0000789019-24-000123",
            source_fact_id="us-gaap:Revenues",
            form_type="10-K",
        )


def test_missing_source_fact_id_is_rejected():
    with pytest.raises(ValidationError):
        FinancialFact(
            company_cik="0000789019",
            concept="Revenues",
            value=Decimal("245122000000"),
            unit="USD",
            period_end=date(2024, 6, 30),
            fiscal_year=2024,
            accession_number="0000789019-24-000123",
            source_fact_id="",
            form_type="10-K",
        )

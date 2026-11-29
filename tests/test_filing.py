
import pytest
from datetime import date
from pydantic import ValidationError

from app.models.filing import Filing


def test_valid_filing_creation():
    filing = Filing(
        company_cik="0000789019",
        accession_number="0000789019-24-000123",
        form_type="10-K",
        filing_date=date(2024, 7, 30),
        report_period=date(2024, 6, 30),
        fiscal_year=2024,
        primary_document_url=(
            "https://www.sec.gov/Archives/edgar/data/"
            "789019/000078901924000123/example.htm"
        ),
    )

    assert filing.company_cik == "0000789019"
    assert filing.form_type == "10-K"
    assert filing.fiscal_year == 2024


def test_invalid_cik_is_rejected():
    with pytest.raises(ValidationError):
        Filing(
            company_cik="789019",
            accession_number="0000789019-24-000123",
            form_type="10-K",
            filing_date=date(2024, 7, 30),
            report_period=date(2024, 6, 30),
            fiscal_year=2024,
            primary_document_url="https://www.sec.gov/example.htm",
        )


def test_invalid_form_type_is_rejected():
    with pytest.raises(ValidationError):
        Filing(
            company_cik="0000789019",
            accession_number="0000789019-24-000123",
            form_type="10-K/A",
            filing_date=date(2024, 7, 30),
            report_period=date(2024, 6, 30),
            fiscal_year=2024,
            primary_document_url="https://www.sec.gov/example.htm",
        )


def test_invalid_accession_number_is_rejected():
    with pytest.raises(ValidationError):
        Filing(
            company_cik="0000789019",
            accession_number="invalid-number",
            form_type="10-K",
            filing_date=date(2024, 7, 30),
            report_period=date(2024, 6, 30),
            fiscal_year=2024,
            primary_document_url="https://www.sec.gov/example.htm",
        )

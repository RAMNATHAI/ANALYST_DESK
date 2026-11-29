
import pytest
from pydantic import ValidationError

from app.models.company import Company


def test_company_creation():
    company = Company(
        name="Microsoft Corporation",
        ticker="msft",
        cik="0000789019",
    )

    assert company.name == "Microsoft Corporation"
    assert company.ticker == "MSFT"
    assert company.cik == "0000789019"


def test_ticker_is_normalized():
    company = Company(
        name="Microsoft Corporation",
        ticker=" msft ",
        cik="0000789019",
    )

    assert company.ticker == "MSFT"


def test_invalid_cik_is_rejected():
    with pytest.raises(ValidationError):
        Company(
            name="Microsoft Corporation",
            ticker="MSFT",
            cik="789019",
        )


def test_empty_company_name_is_rejected():
    with pytest.raises(ValidationError):
        Company(
            name="",
            ticker="MSFT",
            cik="0000789019",
        )

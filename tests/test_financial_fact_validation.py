
import pytest
from pydantic import ValidationError

from tests.test_financial_calculator import create_fact
from app.models.financial_fact import FinancialFact


def test_rejects_invalid_reporting_period():
    fact_data = create_fact(
        "Revenue",
        "100",
        "revenue_001",
        "2025-07-01",
        "2026-06-30",
    ).model_dump()

    fact_data["period_start"] = "2026-07-01"
    fact_data["period_end"] = "2026-06-30"

    with pytest.raises(ValidationError):
        FinancialFact(**fact_data)

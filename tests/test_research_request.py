
import pytest
from pydantic import ValidationError

from app.models.research_request import ResearchRequest


def test_valid_research_request():
    request = ResearchRequest(
        companies=["MSFT", "GOOGL"],
        research_question=(
            "Compare operating margins and risk factors."
        ),
        start_fiscal_year=2022,
        end_fiscal_year=2024,
        analysis_types=[
            "financial_performance",
            "peer_comparison",
            "risk_analysis",
        ],
    )

    assert len(request.companies) == 2
    assert request.end_fiscal_year == 2024
    assert request.output_format == "research_note"


def test_invalid_fiscal_year_range():
    with pytest.raises(ValidationError):
        ResearchRequest(
            companies=["MSFT"],
            research_question="Analyse company performance.",
            start_fiscal_year=2025,
            end_fiscal_year=2022,
            analysis_types=["financial_performance"],
        )


def test_invalid_analysis_type():
    with pytest.raises(ValidationError):
        ResearchRequest(
            companies=["MSFT"],
            research_question="Analyse company performance.",
            start_fiscal_year=2022,
            end_fiscal_year=2024,
            analysis_types=["stock_recommendation"],
        )


def test_empty_company_list_is_rejected():
    with pytest.raises(ValidationError):
        ResearchRequest(
            companies=[],
            research_question="Analyse company performance.",
            start_fiscal_year=2022,
            end_fiscal_year=2024,
            analysis_types=["financial_performance"],
        )

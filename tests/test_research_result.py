
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.models.research_result import ResearchResult


def test_valid_research_result():
    result = ResearchResult(
        request_id="REQ-001",
        company_ciks=["0000789019"],
        summary="Microsoft revenue increased during FY2024.",
        findings=[
            {
                "statement": "Revenue increased during FY2024.",
                "supporting_fact_ids": ["FACT-001"],
            }
        ],
        calculations=[
            {
                "metric_name": "Revenue growth",
                "formula": "(Current revenue - Previous revenue) / Previous revenue",
                "result": Decimal("0.16"),
                "unit": "percentage",
                "input_fact_ids": ["FACT-001", "FACT-002"],
            }
        ],
        status="completed",
    )

    assert result.request_id == "REQ-001"
    assert result.status == "completed"
    assert result.calculations[0].result == Decimal("0.16")


def test_finding_without_evidence_is_rejected():
    with pytest.raises(ValidationError):
        ResearchResult(
            request_id="REQ-001",
            company_ciks=["0000789019"],
            summary="Research summary.",
            findings=[
                {
                    "statement": "Revenue increased.",
                    "supporting_fact_ids": [],
                }
            ],
        )


def test_calculation_without_input_facts_is_rejected():
    with pytest.raises(ValidationError):
        ResearchResult(
            request_id="REQ-001",
            company_ciks=["0000789019"],
            summary="Research summary.",
            findings=[
                {
                    "statement": "Revenue increased.",
                    "supporting_fact_ids": ["FACT-001"],
                }
            ],
            calculations=[
                {
                    "metric_name": "Revenue growth",
                    "formula": "Revenue growth formula",
                    "result": Decimal("0.16"),
                    "unit": "percentage",
                    "input_fact_ids": [],
                }
            ],
        )


def test_invalid_status_is_rejected():
    with pytest.raises(ValidationError):
        ResearchResult(
            request_id="REQ-001",
            company_ciks=["0000789019"],
            summary="Research summary.",
            findings=[
                {
                    "statement": "Revenue increased.",
                    "supporting_fact_ids": ["FACT-001"],
                }
            ],
            status="approved",
        )

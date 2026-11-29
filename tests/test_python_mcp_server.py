
import json

import pytest
from fastmcp import Client

from app.mcp_servers.python_server import mcp


@pytest.mark.anyio
async def test_financial_calculation_tool_execution():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "calculate_margin",
            {
                "company_cik": "0000789019",
                "numerator_concept": "OperatingIncomeLoss",
                "numerator_value": "150",
                "numerator_fact_id": "operating_income_001",
                "revenue_concept": "Revenue",
                "revenue_value": "300",
                "revenue_fact_id": "revenue_001",
                "period_start": "2025-07-01",
                "period_end": "2026-06-30",
                "fiscal_year": 2026,
                "accession_number": "0001193125-26-323660",
                "form_type": "10-K",
            },
        )

    assert result.is_error is False

    calculation = json.loads(result.content[0].text)

    assert calculation["metric_name"] == "Operating Margin"
    assert float(calculation["result"]) == 50.0
    assert calculation["unit"] == "%"
    assert len(calculation["input_fact_ids"]) == 2

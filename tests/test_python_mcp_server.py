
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
                "numerator_value": "150",
                "revenue_value": "300",
                "numerator_fact_id": "operating_income_001",
                "revenue_fact_id": "revenue_001",
            },
        )

    assert result.is_error is False

    calculation = json.loads(result.content[0].text)

    assert calculation["metric_name"] == "Operating Margin"
    assert float(calculation["result"]) == 50.0
    assert calculation["unit"] == "%"
    assert len(calculation["input_fact_ids"]) == 2

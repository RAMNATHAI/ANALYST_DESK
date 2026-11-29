
from fastmcp import FastMCP

from app.models.financial_fact import FinancialFact
from app.tools.financial_calculator_tool import FinancialCalculatorTool


mcp = FastMCP("AnalystDesk Python Server")

calculator = FinancialCalculatorTool()


@mcp.tool
def calculate_margin(
    numerator_fact: dict,
    revenue_fact: dict,
    metric_name: str = "Operating Margin",
) -> dict:
    """Calculate a margin using two independently validated SEC facts."""

    numerator = FinancialFact.model_validate(numerator_fact)
    revenue = FinancialFact.model_validate(revenue_fact)

    result = calculator.calculate_margin(
        numerator=numerator,
        revenue=revenue,
        metric_name=metric_name,
    )

    return result.model_dump(mode="json")


if __name__ == "__main__":
    mcp.run()

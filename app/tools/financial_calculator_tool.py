
from app.models.financial_fact import FinancialFact
from app.models.research_result import ResearchCalculation
from app.services.financial_calculator import FinancialCalculator


class FinancialCalculatorTool:
    """Provides financial calculation capabilities to the research agent."""

    def __init__(self):
        self.calculator = FinancialCalculator()

    def calculate_margin(
        self,
        numerator: FinancialFact,
        revenue: FinancialFact,
        metric_name: str,
    ) -> ResearchCalculation:
        """Calculate a financial margin."""

        return self.calculator.calculate_margin(
            numerator=numerator,
            revenue=revenue,
            metric_name=metric_name,
        )

    def calculate_growth(
        self,
        current: FinancialFact,
        previous: FinancialFact,
        metric_name: str,
    ) -> ResearchCalculation:
        """Calculate financial growth."""

        return self.calculator.calculate_growth(
            current=current,
            previous=previous,
            metric_name=metric_name,
        )

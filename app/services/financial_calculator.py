
from decimal import Decimal, DivisionByZero

from app.models.financial_fact import FinancialFact
from app.models.research_result import ResearchCalculation


class FinancialCalculator:
    """Calculates financial metrics using verified SEC financial facts."""

    def calculate_margin(
        self,
        numerator: FinancialFact,
        revenue: FinancialFact,
        metric_name: str,
    ) -> ResearchCalculation:
        """Calculate a financial margin as a percentage of revenue."""

        if revenue.value == 0:
            raise ValueError("Revenue cannot be zero.")

        if numerator.company_cik != revenue.company_cik:
            raise ValueError("Financial facts must belong to the same company.")

        if numerator.period_start != revenue.period_start:
            raise ValueError("Financial facts must have matching start dates.")

        if numerator.period_end != revenue.period_end:
            raise ValueError("Financial facts must have matching end dates.")

        if numerator.unit != "USD" or revenue.unit != "USD":
            raise ValueError("Both financial facts must use USD.")

        result = (
            numerator.value / revenue.value
        ) * Decimal("100")

        return ResearchCalculation(
            metric_name=metric_name,
            formula="Numerator / Revenue * 100",
            result=result,
            unit="%",
            input_fact_ids=[
                numerator.source_fact_id,
                revenue.source_fact_id,
            ],
        )

    def calculate_growth(
        self,
        current: FinancialFact,
        previous: FinancialFact,
        metric_name: str,
    ) -> ResearchCalculation:
        """Calculate percentage growth between two reporting periods."""

        if previous.value == 0:
            raise ValueError("Previous period value cannot be zero.")

        if current.company_cik != previous.company_cik:
            raise ValueError("Financial facts must belong to the same company.")

        if current.unit != previous.unit:
            raise ValueError("Financial facts must use matching units.")

        if current.period_end <= previous.period_end:
            raise ValueError("Current period must follow previous period.")

        result = (
            (current.value - previous.value) / previous.value
        ) * Decimal("100")

        return ResearchCalculation(
            metric_name=metric_name,
            formula="(Current Value - Previous Value) / Previous Value * 100",
            result=result,
            unit="%",
            input_fact_ids=[
                current.source_fact_id,
                previous.source_fact_id,
            ],
        )

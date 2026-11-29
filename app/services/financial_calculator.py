
from decimal import Decimal

from app.models.financial_fact import FinancialFact
from app.models.research_result import ResearchCalculation


class FinancialCalculator:
    """Calculates financial metrics using verified SEC facts."""

    def calculate_margin(
        self,
        numerator: FinancialFact,
        revenue: FinancialFact,
        metric_name: str,
    ) -> ResearchCalculation:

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

        result = (numerator.value / revenue.value) * Decimal("100")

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

    def validate_peer_comparison(
        self,
        first: FinancialFact,
        second: FinancialFact,
    ) -> None:
        """Validate annual financial facts for peer comparison."""

        if first.company_cik == second.company_cik:
            raise ValueError(
                "Peer comparison requires two different companies."
            )

        if first.fiscal_year != second.fiscal_year:
            raise ValueError(
                "Financial facts must belong to the same fiscal year."
            )

        if first.concept != second.concept:
            raise ValueError(
                "Financial facts must use the same financial concept."
            )

        if first.unit != second.unit:
            raise ValueError(
                "Financial facts must use matching units."
            )

        if first.unit != "USD":
            raise ValueError(
                "Peer comparison currently supports USD facts only."
            )

        if first.period_start is None or second.period_start is None:
            raise ValueError(
                "Both facts must have reporting-period start dates."
            )

        first_duration = (
            first.period_end - first.period_start
        ).days

        second_duration = (
            second.period_end - second.period_start
        ).days

        if not 350 <= first_duration <= 380:
            raise ValueError(
                "First fact is not an annual reporting period."
            )

        if not 350 <= second_duration <= 380:
            raise ValueError(
                "Second fact is not an annual reporting period."
            )

        if abs(first_duration - second_duration) > 7:
            raise ValueError(
                "Reporting periods have materially different durations."
            )

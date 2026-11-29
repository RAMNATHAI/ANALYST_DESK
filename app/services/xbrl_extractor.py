
from datetime import date
from decimal import Decimal
from typing import Any

from app.models.financial_fact import FinancialFact


class XBRLExtractor:
    """Extracts validated financial facts from SEC company XBRL data."""

    CONCEPTS = {
        "revenue": "RevenueFromContractWithCustomerExcludingAssessedTax",
        "operating_income": "OperatingIncomeLoss",
        "net_income": "NetIncomeLoss",
    }

    def extract_annual_facts(
        self,
        company_facts: dict[str, Any],
        fiscal_year: int,
        company_cik: str,
    ) -> list[FinancialFact]:

        us_gaap = company_facts.get("facts", {}).get("us-gaap", {})
        extracted_facts = []

        for concept in self.CONCEPTS.values():
            concept_data = us_gaap.get(concept, {})
            units = concept_data.get("units", {})

            for unit, records in units.items():
                if unit != "USD":
                    continue

                annual_records = [
                    record
                    for record in records
                    if record.get("form") == "10-K"
                    and record.get("fp") == "FY"
                    and record.get("end") == f"{fiscal_year}-06-30"
                    and record.get("start")
                ]

                if not annual_records:
                    continue

                selected = max(
                    annual_records,
                    key=lambda record: record["filed"],
                )

                fact = FinancialFact(
                    company_cik=company_cik.zfill(10),
                    concept=concept,
                    value=Decimal(str(selected["val"])),
                    unit="USD",
                    period_start=date.fromisoformat(selected["start"]),
                    period_end=date.fromisoformat(selected["end"]),
                    fiscal_year=fiscal_year,
                    accession_number=selected["accn"],
                    source_fact_id=(
                        f"{concept}:{selected['accn']}:"
                        f"{selected['start']}:{selected['end']}"
                    ),
                    form_type="10-K",
                )

                extracted_facts.append(fact)

        return extracted_facts

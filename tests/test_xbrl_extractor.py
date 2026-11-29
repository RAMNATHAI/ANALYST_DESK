
from app.services.sec_edgar_client import SECEdgarClient
from app.services.xbrl_extractor import XBRLExtractor


def main():
    cik = "0000789019"

    with SECEdgarClient() as sec:
        print("Retrieving Microsoft's SEC XBRL facts...")

        company_facts = sec.get_company_facts(cik)

        extractor = XBRLExtractor()
        facts = extractor.extract_annual_facts(
            company_facts=company_facts,
            fiscal_year=2026,
            company_cik=cik,
        )

        print(f"\nFinancial facts extracted: {len(facts)}")

        for fact in facts:
            print(f"\nConcept: {fact.concept}")
            print(f"Value: ${fact.value:,.0f}")
            print(f"Fiscal year: {fact.fiscal_year}")
            print(f"Period: {fact.period_start} to {fact.period_end}")
            print(f"Accession: {fact.accession_number}")
            print(f"Source ID: {fact.source_fact_id}")

        print("\nXBRL extraction test completed!")


if __name__ == "__main__":
    main()

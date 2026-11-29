
from app.services.sec_edgar_client import SECEdgarClient


def main():
    try:
        with SECEdgarClient() as sec:
            print("Retrieving Microsoft SEC filing history...")

            submissions = sec.get_company_submissions(
                "0000789019"
            )

            company_name = submissions.get("name")
            cik = submissions.get("cik")

            print(f"Company: {company_name}")
            print(f"CIK: {cik}")

            filings = sec.get_recent_10k_filings(
                "0000789019"
            )

            print(f"Recent 10-K filings found: {len(filings)}")

            for filing in filings[:3]:
                print(
                    filing["filing_date"],
                    filing["accession_number"],
                    filing["primary_document_url"],
                )

            print("\nSEC integration test successful!")

    except Exception as error:
        print(f"SEC integration test failed: {error}")


if __name__ == "__main__":
    main()


from datetime import date

from fastmcp import FastMCP

from app.services.sec_edgar_client import SECEdgarClient
from app.services.xbrl_extractor import XBRLExtractor


mcp = FastMCP("AnalystDesk EDGAR Server")

extractor = XBRLExtractor()


@mcp.tool
def get_company_submissions(company_cik: str) -> dict:
    """Retrieve SEC filing history for a company."""

    with SECEdgarClient() as sec:
        return sec.get_company_submissions(company_cik)


@mcp.tool
def get_company_facts(company_cik: str) -> dict:
    """Retrieve raw SEC XBRL financial facts."""

    with SECEdgarClient() as sec:
        return sec.get_company_facts(company_cik)


@mcp.tool
def get_recent_10k_filings(company_cik: str) -> list[dict]:
    """Retrieve recent 10-K filing details."""

    with SECEdgarClient() as sec:
        return sec.get_recent_10k_filings(company_cik)


@mcp.tool
def get_annual_financial_facts(
    company_cik: str,
    fiscal_year: int,
) -> list[dict]:
    """Retrieve and extract annual financial facts from SEC XBRL."""

    with SECEdgarClient() as sec:
        company_facts = sec.get_company_facts(company_cik)

    facts = extractor.extract_annual_facts(
        company_facts=company_facts,
        fiscal_year=fiscal_year,
        company_cik=company_cik,
    )

    return [
        fact.model_dump(mode="json")
        for fact in facts
    ]


if __name__ == "__main__":
    mcp.run()

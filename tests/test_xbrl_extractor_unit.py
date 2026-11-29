
from app.services.xbrl_extractor import XBRLExtractor


def test_extracts_correct_fiscal_year_period():
    company_facts = {
        "facts": {
            "us-gaap": {
                "RevenueFromContractWithCustomerExcludingAssessedTax": {
                    "units": {
                        "USD": [
                            {
                                "fy": 2026,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2026-07-29",
                                "start": "2023-07-01",
                                "end": "2024-06-30",
                                "val": 245122000000,
                                "accn": "0001193125-26-323660",
                            },
                            {
                                "fy": 2026,
                                "fp": "FY",
                                "form": "10-K",
                                "filed": "2026-07-29",
                                "start": "2025-07-01",
                                "end": "2026-06-30",
                                "val": 331839000000,
                                "accn": "0001193125-26-323660",
                            },
                        ]
                    }
                }
            }
        }
    }

    facts = XBRLExtractor().extract_annual_facts(
        company_facts,
        fiscal_year=2026,
        company_cik="0000789019",
    )

    assert len(facts) == 1
    assert facts[0].value == 331839000000
    assert facts[0].period_end.isoformat() == "2026-06-30"


def test_extracts_all_three_financial_metrics():
    company_facts = {
        "facts": {
            "us-gaap": {
                "RevenueFromContractWithCustomerExcludingAssessedTax": {
                    "units": {
                        "USD": [
                            {
                                "form": "10-K",
                                "fp": "FY",
                                "filed": "2026-07-29",
                                "start": "2025-07-01",
                                "end": "2026-06-30",
                                "val": 331839000000,
                                "accn": "0001193125-26-323660",
                            }
                        ]
                    }
                },
                "OperatingIncomeLoss": {
                    "units": {
                        "USD": [
                            {
                                "form": "10-K",
                                "fp": "FY",
                                "filed": "2026-07-29",
                                "start": "2025-07-01",
                                "end": "2026-06-30",
                                "val": 155237000000,
                                "accn": "0001193125-26-323660",
                            }
                        ]
                    }
                },
                "NetIncomeLoss": {
                    "units": {
                        "USD": [
                            {
                                "form": "10-K",
                                "fp": "FY",
                                "filed": "2026-07-29",
                                "start": "2025-07-01",
                                "end": "2026-06-30",
                                "val": 133749000000,
                                "accn": "0001193125-26-323660",
                            }
                        ]
                    }
                },
            }
        }
    }

    facts = XBRLExtractor().extract_annual_facts(
        company_facts,
        fiscal_year=2026,
        company_cik="0000789019",
    )

    extracted = {fact.concept: fact.value for fact in facts}

    assert len(facts) == 3
    assert extracted == {
        "RevenueFromContractWithCustomerExcludingAssessedTax": 331839000000,
        "OperatingIncomeLoss": 155237000000,
        "NetIncomeLoss": 133749000000,
    }

def test_extracts_alphabet_december_fiscal_year():
    company_facts = {
        "facts": {
            "us-gaap": {
                "RevenueFromContractWithCustomerExcludingAssessedTax": {
                    "units": {
                        "USD": [
                            {
                                "form": "10-K",
                                "fp": "FY",
                                "filed": "2027-02-05",
                                "start": "2026-01-01",
                                "end": "2026-12-31",
                                "val": 350000000000,
                                "accn": "0001652044-27-000001",
                            }
                        ]
                    }
                }
            }
        }
    }

    facts = XBRLExtractor().extract_annual_facts(
        company_facts,
        fiscal_year=2026,
        company_cik="0001652044",
    )

    assert len(facts) == 1
    assert facts[0].value == 350000000000
    assert facts[0].period_start.isoformat() == "2026-01-01"
    assert facts[0].period_end.isoformat() == "2026-12-31"

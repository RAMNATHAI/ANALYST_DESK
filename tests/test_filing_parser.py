
from app.knowledge.filing_parser import FilingParser


SAMPLE_10K_HTML = """
<html>
<body>
    <h1>ITEM 1. Business</h1>
    <p>Microsoft develops software and cloud services.</p>

    <h1>ITEM 1A. Risk Factors</h1>
    <p>The company faces competition and cybersecurity risks.</p>

    <h1>ITEM 7. Management Discussion and Analysis</h1>
    <p>Revenue increased during the reporting period.</p>

    <table>
        <tr>
            <th>Fiscal Year</th>
            <th>Revenue</th>
        </tr>
        <tr>
            <td>2025</td>
            <td>1000000</td>
        </tr>
    </table>

    <h1>ITEM 8. Financial Statements</h1>
    <p>Consolidated financial statements follow.</p>
</body>
</html>
"""


def test_parser_extracts_filing_items():
    parser = FilingParser()

    sections = parser.parse(
        html=SAMPLE_10K_HTML,
        company_cik="789019",
        fiscal_year=2025,
    )

    item_numbers = [section["item"] for section in sections]

    assert item_numbers == ["1", "1A", "7", "8"]


def test_parser_attaches_company_and_year_metadata():
    parser = FilingParser()

    sections = parser.parse(
        html=SAMPLE_10K_HTML,
        company_cik="789019",
        fiscal_year=2025,
    )

    for section in sections:
        assert section["company_cik"] == "0000789019"
        assert section["fiscal_year"] == 2025


def test_parser_preserves_tables_as_html():
    parser = FilingParser()

    sections = parser.parse(
        html=SAMPLE_10K_HTML,
        company_cik="789019",
        fiscal_year=2025,
    )

    item_7 = next(
        section for section in sections
        if section["item"] == "7"
    )

    assert len(item_7["tables"]) == 1
    assert "<table>" in item_7["tables"][0]
    assert "1000000" in item_7["tables"][0]


def test_parser_extracts_section_text():
    parser = FilingParser()

    sections = parser.parse(
        html=SAMPLE_10K_HTML,
        company_cik="789019",
        fiscal_year=2025,
    )

    item_1a = next(
        section for section in sections
        if section["item"] == "1A"
    )

    assert "cybersecurity risks" in item_1a["text"]


def test_parser_splits_combined_items():
    html = """
    <html>
    <body>
        <div>
            <p>PART I Item 1B, 1C</p>
        </div>
        <div class="main-content-container">
            <p>ITEM 1B. UNRESOLVED STAFF COMMENTS</p>
            <p>No unresolved comments.</p>
            <p>ITEM 1C. CYBERSECURITY</p>
            <p>Cybersecurity risks are managed.</p>
        </div>
    </body>
    </html>
    """

    sections = FilingParser().parse(html, "789019", 2025)

    assert [section["item"] for section in sections] == ["1B", "1C"]
    assert "No unresolved comments" in sections[0]["text"]
    assert "Cybersecurity risks" in sections[1]["text"]


def test_parser_keeps_tables_with_correct_combined_item():
    html = """
    <html>
    <body>
        <div>
            <p>PART I Item 2, 3, 4</p>
        </div>
        <div class="main-content-container">
            <p>ITEM 2. PROPERTIES</p>
            <p>Microsoft owns and leases facilities.</p>
            <table>
                <tr><td>Owned</td><td>58</td></tr>
            </table>
            <p>ITEM 3. LEGAL PROCEEDINGS</p>
            <p>Refer to Note 14.</p>
            <p>ITEM 4. MINE SAFETY DISCLOSURES</p>
            <p>Not applicable.</p>
        </div>
    </body>
    </html>
    """

    sections = FilingParser().parse(html, "789019", 2025)

    assert [section["item"] for section in sections] == ["2", "3", "4"]
    assert len(sections[0]["tables"]) == 1
    assert len(sections[1]["tables"]) == 0
    assert len(sections[2]["tables"]) == 0
    assert "58" in sections[0]["tables"][0]
    assert "Not applicable" in sections[2]["text"]


def test_parser_excludes_table_of_contents_entries():
    html = """
    <html>
    <body>
        <table>
            <tr><td><p>Item 2.</p></td><td>Properties</td></tr>
        </table>
        <div>
            <p>PART I Item 2, 3, 4</p>
        </div>
        <div class="main-content-container">
            <p>ITEM 2. PROPERTIES</p>
            <p>Actual properties content.</p>
        </div>
    </body>
    </html>
    """

    sections = FilingParser().parse(html, "789019", 2025)

    assert [section["item"] for section in sections] == ["2"]
    assert "Actual properties content" in sections[0]["text"]


import re
from typing import Any

from bs4 import BeautifulSoup, Tag


class FilingParser:
    """Extracts individual sections and tables from SEC 10-K filings."""

    VALID_ITEMS = {
        "1", "1A", "1B", "1C", "2", "3", "4",
        "5", "6", "7", "7A", "8", "9", "9A",
        "9B", "9C", "10", "11", "12", "13",
        "14", "15", "16",
    }

    HEADER_PATTERN = re.compile(
        r"\bITEM\s+((?:\d{1,2}[A-Z]?\s*,\s*)*\d{1,2}[A-Z]?)",
        re.IGNORECASE,
    )

    SECTION_PATTERN = re.compile(
        r"^\s*ITEM\s+(\d{1,2}[A-Z]?)"
        r"(?:\s*[.\-:]\s*|\s+|$)",
        re.IGNORECASE,
    )

    SIMPLE_ITEM_PATTERN = re.compile(
        r"^\s*ITEM\s+(\d{1,2}[A-Z]?)(?:[\.\s:\-]+.*)?$",
        re.IGNORECASE,
    )

    def parse(
        self,
        html: str,
        company_cik: str,
        fiscal_year: int,
    ) -> list[dict[str, Any]]:

        soup = BeautifulSoup(html, "html.parser")

        for unwanted in soup(["script", "style", "ix:header"]):
            unwanted.decompose()

        sections = self._parse_sec_page_layout(
            soup, company_cik, fiscal_year
        )

        if sections:
            return self._merge_consecutive_sections(sections)

        sections = self._parse_simple_layout(
            soup, company_cik, fiscal_year
        )

        return self._merge_consecutive_sections(sections)

    def _parse_sec_page_layout(
        self,
        soup: BeautifulSoup,
        company_cik: str,
        fiscal_year: int,
    ) -> list[dict[str, Any]]:

        sections = []

        for container in soup.find_all(
            "div", class_="main-content-container"
        ):
            header = container.find_previous_sibling("div")

            if header is None:
                continue

            header_text = header.get_text(" ", strip=True)

            if not re.search(r"\bPART\b", header_text, re.IGNORECASE):
                continue

            match = self.HEADER_PATTERN.search(header_text)

            if not match:
                continue

            item_numbers = [
                item.strip().upper()
                for item in match.group(1).split(",")
            ]

            item_numbers = [
                item for item in item_numbers
                if item in self.VALID_ITEMS
            ]

            if len(item_numbers) == 1:
                sections.append(
                    self._build_section(
                        item_numbers[0],
                        str(container),
                        company_cik,
                        fiscal_year,
                    )
                )

            elif len(item_numbers) > 1:
                split_sections = self._split_content_container(
                    container,
                    company_cik,
                    fiscal_year,
                )

                if split_sections:
                    sections.extend(split_sections)
                else:
                    sections.append(
                        self._build_section(
                            item_numbers[0],
                            str(container),
                            company_cik,
                            fiscal_year,
                        )
                    )

        return sections

    def _split_content_container(
        self,
        container: Tag,
        company_cik: str,
        fiscal_year: int,
    ) -> list[dict[str, Any]]:

        elements = container.find_all(["p", "table"])
        sections = []
        current_item = None
        current_parts = []

        for element in elements:
            text = element.get_text(" ", strip=True)
            match = self.SECTION_PATTERN.match(text)

            if match:
                item_number = match.group(1).upper()

                if item_number in self.VALID_ITEMS:
                    if current_item is not None:
                        sections.append(
                            self._build_section(
                                current_item,
                                "\n".join(current_parts),
                                company_cik,
                                fiscal_year,
                            )
                        )

                    current_item = item_number
                    current_parts = [str(element)]
                    continue

            if current_item is not None:
                current_parts.append(str(element))

        if current_item is not None:
            sections.append(
                self._build_section(
                    current_item,
                    "\n".join(current_parts),
                    company_cik,
                    fiscal_year,
                )
            )

        return sections

    def _parse_simple_layout(
        self,
        soup: BeautifulSoup,
        company_cik: str,
        fiscal_year: int,
    ) -> list[dict[str, Any]]:

        sections = []
        current_item = None
        current_parts = []

        for element in soup.find_all(
            ["h1", "h2", "h3", "h4", "h5", "h6", "p", "table"]
        ):
            text = element.get_text(" ", strip=True)
            match = self.SIMPLE_ITEM_PATTERN.match(text)

            if element.name != "table" and match:
                item_number = match.group(1).upper()

                if item_number in self.VALID_ITEMS:
                    if current_item is not None:
                        sections.append(
                            self._build_section(
                                current_item,
                                "\n".join(current_parts),
                                company_cik,
                                fiscal_year,
                            )
                        )

                    current_item = item_number
                    current_parts = []
                    continue

            if current_item is not None:
                current_parts.append(str(element))

        if current_item is not None:
            sections.append(
                self._build_section(
                    current_item,
                    "\n".join(current_parts),
                    company_cik,
                    fiscal_year,
                )
            )

        return sections

    def _merge_consecutive_sections(
        self,
        sections: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:

        merged = []

        for section in sections:
            if merged and merged[-1]["item"] == section["item"]:
                merged[-1]["html"] += "\n" + section["html"]
                merged[-1]["text"] += " " + section["text"]
                merged[-1]["tables"].extend(section["tables"])
            else:
                merged.append(section.copy())

        return merged

    def _build_section(
        self,
        item_number: str,
        content_html: str,
        company_cik: str,
        fiscal_year: int,
    ) -> dict[str, Any]:

        content_soup = BeautifulSoup(content_html, "html.parser")

        tables = [
            str(table)
            for table in content_soup.find_all("table")
        ]

        return {
            "company_cik": company_cik.strip().zfill(10),
            "fiscal_year": fiscal_year,
            "item": item_number,
            "text": content_soup.get_text(" ", strip=True),
            "html": content_html,
            "tables": tables,
        }

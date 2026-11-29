from pydantic import BaseModel, Field, field_validator


class Company(BaseModel):
    """Represents a publicly listed company."""

    name: str = Field(min_length=1, max_length=150)
    ticker: str = Field(min_length=1, max_length=10)
    cik: str = Field(pattern=r"^\d{10}$")

    @field_validator("ticker")
    @classmethod
    def normalize_ticker(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("cik")
    @classmethod
    def normalize_cik(cls, value: str) -> str:
        return value.strip()
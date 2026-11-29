from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class QuarterRecord(BaseModel):
    """Financial fields shared by a snapshot and a supporting CSV row."""

    quarter_end: date
    borrower: str = Field(min_length=1)
    debt_usd_m: Decimal | None = None
    eligible_cash_usd_m: Decimal | None = None
    ttm_adjusted_ebitda_usd_m: Decimal | None = None
    acquisition_election: Literal["inactive", "active", "unknown"] = "unknown"
    evidence_id: str | None = None


class LimitRule(BaseModel):
    maximum: Decimal
    locator: str
    scope: Literal["on", "from", "after_closing_through"]
    source_phrase: str


class CovenantTerms(BaseModel):
    source_title: str
    source_url: HttpUrl
    section: str
    metric: str
    limits: dict[date, LimitRule]
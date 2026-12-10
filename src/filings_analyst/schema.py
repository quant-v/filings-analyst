"""Pydantic schema for an extracted income statement.

Three levels, mirroring the table in a filing:
    ReportedFigure  - one cell: value, unit, and the source text it came from
    Period          - one column: a fiscal period and its line items
    IncomeStatement - the whole table: company plus a list of periods
"""

from datetime import date
from typing import Literal, Optional
from pydantic import BaseModel, model_validator


class ReportedFigure(BaseModel):  # one CELL of the table
    value: Optional[float]
    reported_unit: Literal["ones", "thousands", "millions", "billions"]
    source_quote: Optional[str]

    @model_validator(mode="after")
    def number_needs_evidence(self):
        if self.value is not None and not self.source_quote:
            raise ValueError("value given without a source_quote")
        return self


class Period(BaseModel):  # one COLUMN (one year)
    fiscal_year: int
    fiscal_period: Literal["FY", "Q1", "Q2", "Q3", "Q4"]
    period_end_date: date
    revenue: ReportedFigure
    cost_of_goods_sold: ReportedFigure
    gross_profit: ReportedFigure
    operating_income: ReportedFigure
    net_income: ReportedFigure


class IncomeStatement(BaseModel):  # the whole TABLE
    company_name: str
    periods: list[Period]

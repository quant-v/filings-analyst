"""Pydantic schema for an extracted income statement.

Three levels, mirroring the table in a filing:
    ReportedFigure  - one cell: value, unit, and the source text it came from
    Period          - one column: a fiscal period and its line items
    IncomeStatement - the whole table: company plus a list of periods
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class ReportedFigure(BaseModel):  # one CELL of the table
    value: float | None
    reported_unit: Literal["ones", "thousands", "millions", "billions"]
    source_quote: str | None = Field(
        description=(
            "The entire line from the filing that contains this value, copied exactly "
            "as written: the label followed by every column's value, in order. "
            "Do not drop other years' values, shorten, or rephrase. Every period "
            "quotes the same full line. Null only when value is null."
        )
    )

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
    net_income: ReportedFigure = Field(
        description=(
            "Net income attributable to common stockholders: the line used for EPS. "
            "Not the line labelled exactly 'Net income' (the total, before subtracting "
            "noncontrolling interests), and not the line attributable to "
            "noncontrolling interests."
        )
    )


class IncomeStatement(BaseModel):  # the whole TABLE
    company_name: str
    periods: list[Period]

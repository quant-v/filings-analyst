"""Tests for checks.py, built from cases found while developing.

Write one test per case. Each case below caught (or would catch) a real bug.
"""

from datetime import date
from pathlib import Path

from filings_analyst.checks import check_figure, check_identity
from filings_analyst.schema import Period, ReportedFigure

TESLA = (
    Path(__file__).parent.parent / "data/samples/tesla_fy2025_income_statement.txt"
).read_text()


def fig(v):
    return ReportedFigure(
        value=v, reported_unit="millions", source_quote=None if v is None else "test"
    )


def make_period(revenue=94827, cogs=77733, gross_profit=17094):
    return Period(
        fiscal_year=2025,
        fiscal_period="FY",
        period_end_date=date(2025, 12, 31),
        revenue=fig(revenue),
        cost_of_goods_sold=fig(cogs),
        gross_profit=fig(gross_profit),
        operating_income=fig(4355),
        net_income=fig(3855),
    )


def test_identity_passes_on_tesla_2025():
    assert check_identity(make_period(), tol=1.5) is True


def test_gross_profit_too_high():
    assert check_identity(make_period(gross_profit=18094), tol=1.5) is False


def test_revenue_swapped():
    assert check_identity(make_period(revenue=96773), tol=1.5) is False


def test_gross_profit_none():
    assert check_identity(make_period(gross_profit=None), tol=1.5) is None


def test_rounding_gap():
    assert check_identity(make_period(gross_profit=17093), tol=1.5) is True


def test_gap_beyond_tolerance_fails():
    assert check_identity(make_period(gross_profit=17097), tol=1.5) is False


def test_figure_gross_profit_passes():
    assert check_figure("Gross profit", 17094.0, TESLA) is True


def test_figure_dropped_digit_fails():
    assert check_figure("Gross profit", 7094.0, TESLA) is False


def test_figure_repeated_label_passes():
    assert check_figure("Automotive sales", 56267.0, TESLA) is True


def test_figure_wrong_revenue_fails():
    assert check_figure("Total revenues", 12345.0, TESLA) is False


def test_figure_negative_passes():
    assert check_figure("Interest expense", -338.0, TESLA) is True


def test_missing_figure_fails():
    assert check_figure("Goodwill", 100.0, TESLA) is False

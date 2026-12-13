"""Tests for checks.py, built from cases found while developing.

Write one test per case. Each case below caught (or would catch) a real bug.
"""

from datetime import date
from pathlib import Path

from filings_analyst.checks import (
    check_column,
    check_figure,
    check_identity,
    parse_value,
)
from filings_analyst.schema import Period, ReportedFigure

TESLA = (
    Path(__file__).parent.parent / "data/samples/tesla_fy2025_income_statement.txt"
).read_text(encoding="utf-8")


def fig(v):
    return ReportedFigure(
        value=v, reported_unit="millions", source_quote=None if v is None else "test"
    )


SAMPLE = """2025   2024   2023
Total revenues   94,827   97,690   96,773
Restructuring and other   —   351   (338)"""

SAMPLE_NO_YEAR = """Total revenues   94,827   97,690   96,773
Restructuring and other   —   351   (338)"""

SAMPLE_UNPARSABLE = """2025   2024   2023
Total revenues   n/a   97,690   96,773
Restructuring and other  —   351   (338)"""

SAMPLE_FOOTNOTE = """2025   2024   2023
Total revenues   n/a   97,690   96,773
Restructuring and other  (1)  —   351   (338)"""

SAMPLE_DOLLAR = """2025   2024   2023
Total revenues   94,827   $97,690   96,773
"""


def make_period(revenue=94827, cogs=77733, gross_profit=17094):
    return Period(
        fiscal_year=2025,
        fiscal_period="FY",
        period_end_date=date(2025, 12, 31),
        revenue=fig(revenue),
        cost_of_goods_sold=fig(cogs),
        gross_profit=fig(gross_profit),
        operating_income=fig(4355),
        net_income=fig(3794),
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


def test_em_dash_is_zero():
    assert parse_value("\u2014") == 0.0


def test_comma_thousands():
    assert parse_value("94,827") == 94827.0


def test_plain_number():
    assert parse_value("351") == 351.0


def test_parenthesis_negative():
    assert parse_value("(338)") == -338.0


def test_parenthesis_with_comma():
    assert parse_value("(1,234)") == -1234.0


def test_hyphen_negative():
    assert parse_value("-338") == -338.0


def test_word_returns_none():
    assert parse_value("Total") is None


def test_empty_string_returns_none():
    assert parse_value("") is None


def test_footnote_marker_known_limitation():
    assert parse_value("(1)") == -1.0


def test_swapped_columns():
    assert check_column(SAMPLE, "Total revenues", "2025", 97690) is False


def test_label_not_found():
    assert check_column(SAMPLE, "Net income", "2025", 97690) is None


def test_correct_value_passes():
    assert check_column(SAMPLE, "Total revenues", "2025", 94827) is True


def test_no_header():
    assert check_column(SAMPLE_NO_YEAR, "Total revenues", "2025", 94827) is None


def test_unparseable_token():
    assert check_column(SAMPLE_UNPARSABLE, "Total revenues", "2025", 94827) is None


def test_count_mismatch():
    assert (
        check_column(SAMPLE_FOOTNOTE, "Restructuring and other", "2025", 94827) is None
    )


def test_year_not_in_header():
    assert check_column(SAMPLE, "Total revenues", "2022", 94827) is None


def test_dash_with_none_value_fails():
    assert check_column(SAMPLE, "Restructuring and other", "2025", None) is False


def test_dollar_sign_line_passes():
    assert check_column(TESLA, "Automotive sales", "2025", 65821) is True


def test_dollar_sign_number_passes():
    assert check_column(SAMPLE_DOLLAR, "Total revenues", "2024", 97690) is True


def test_em_dash_line_in_tesla_file():
    assert check_column(TESLA, "Restructuring and other", "2023", 0) is True


def test_net_income_attributable_line():
    assert (
        check_column(
            TESLA, "Net income attributable to common stockholders", "2025", 3794
        )
        is True
    )

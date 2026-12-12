"""Run extract_income_statement once on the Tesla sample (costs a real API call)."""

from pathlib import Path

from filings_analyst.extract import extract_income_statement

text = Path("data/samples/tesla_fy2025_income_statement.txt").read_text(
    encoding="utf-8"
)
stmt = extract_income_statement(text)

print(stmt.company_name)
for period in stmt.periods:
    print(
        period.fiscal_year,
        period.fiscal_period,
        "revenue:",
        period.revenue.value,
        period.revenue.reported_unit,
        "| quote:",
        period.revenue.source_quote,
    )

print(stmt.model_dump_json(indent=2))  # the full structured result as JSON

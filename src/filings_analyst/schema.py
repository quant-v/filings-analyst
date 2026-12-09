"""Pydantic schema for an extracted income statement.

Three levels, mirroring the table in a filing:
    ReportedFigure  - one cell: value, unit, and the source text it came from
    Period          - one column: a fiscal period and its line items
    IncomeStatement - the whole table: company plus a list of periods
"""

# TODO: paste ReportedFigure (with the number_needs_evidence validator),
#       Period and IncomeStatement from your Colab notebook.

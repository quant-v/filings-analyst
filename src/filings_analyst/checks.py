"""Deterministic checks on extracted figures.

The model reads; code verifies. A check returns True when the extraction passes.
"""


def check_figure(label: str, value: float, text: str) -> bool:
    """True if `value`, formatted as filings print it, appears as a whole number
    on a line of `text` that contains `label`. Accepts negatives as -338 or (338).
    """
    targets = {f"{value:,.0f}"}
    if value < 0:
        targets.add(f"({abs(value):,.0f})")
    string_list = text.splitlines()
    for line in string_list:
        if label in line and any(t in line.split() for t in targets):
            return True
    return False


def check_identity(period, tol: float) -> bool | None:
    values = [
        period.revenue.value,
        period.cost_of_goods_sold.value,
        period.gross_profit.value,
    ]
    if any(v is None for v in values):
        return None  # couldn't check
    revenue, cogs, gross_profit = values
    return abs(revenue - cogs - gross_profit) <= tol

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
    lines = text.splitlines()
    for line in lines:
        if label in line and any(t in line.split() for t in targets):
            return True
    return False


def check_identity(period, tol: float) -> bool | None:
    """Check that revenue - cost_of_goods_sold equals gross_profit, within `tol`.

    Catches a figure taken from the wrong line or the wrong year's column:
    changing one of the three numbers breaks the identity.

    Args:
        period: One Period (one column of the income statement).
        tol: Allowed gap, in the filing's reported units. Each figure can be
            off by up to half a unit from rounding, so 1.5 covers the worst
            case of all three rounding the same way. Compare before
            converting units.

    Returns:
        True if the identity holds within `tol`, False if it doesn't, and
        None if any of the three values is missing, so it can't be checked.
        Callers should test `is None` explicitly: None is falsy.
    """
    values = [
        period.revenue.value,
        period.cost_of_goods_sold.value,
        period.gross_profit.value,
    ]
    if any(v is None for v in values):
        return None  # couldn't check
    revenue, cogs, gross_profit = values
    return abs(revenue - cogs - gross_profit) <= tol

"""Deterministic checks on extracted figures.

The model reads; code verifies. A check returns True when the extraction passes.
"""


def check_figure(label: str, value: float, text: str) -> bool:
    """True if `value`, formatted as filings print it, appears as a whole number
    on a line of `text` that contains `label`. Accepts negatives as -338 or (338).
    """
    # TODO: paste your working version from Colab.
    raise NotImplementedError


def check_identity(period, tol: float) -> bool:
    """True if revenue - cost_of_goods_sold is within `tol` of gross_profit.

    Choose `tol` from rounding: each of the three figures can be off by up to
    half a reported unit.
    """
    # TODO: your pending task.
    raise NotImplementedError

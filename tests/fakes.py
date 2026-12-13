"""Test doubles for the Anthropic client, so extract tests run offline, free and deterministic.

A FakeClient replays one scripted outcome: either a response object, or an error to raise.
It also records the arguments it was called with, so a test can check what your code sent.
"""

from datetime import date
from types import SimpleNamespace

import anthropic
import httpx2
from pydantic import ValidationError

from filings_analyst.schema import IncomeStatement, Period, ReportedFigure


class FakeClient:
    """Stands in for anthropic.Anthropic(). Only client.messages.parse(...) is implemented."""

    def __init__(self, response=None, error=None):
        self.messages = (
            self  # so client.messages.parse(...) resolves to self.parse(...)
        )
        self._response = response
        self._error = error
        self.calls = []  # the keyword arguments of every parse() call, in order

    def parse(self, **kwargs):
        self.calls.append(kwargs)
        if self._error is not None:
            raise self._error
        return self._response


def fake_response(
    parsed_output, stop_reason="end_turn", input_tokens=1943, output_tokens=1728
):
    """A response shaped like the SDK's: .parsed_output, .stop_reason, .usage."""
    return SimpleNamespace(
        parsed_output=parsed_output,
        stop_reason=stop_reason,
        usage=SimpleNamespace(input_tokens=input_tokens, output_tokens=output_tokens),
    )


def tesla_statement() -> IncomeStatement:
    """A valid one-period IncomeStatement (Tesla FY2025), for happy-path responses."""

    def fig(value, quote):
        return ReportedFigure(value=value, reported_unit="millions", source_quote=quote)

    return IncomeStatement(
        company_name="Tesla Inc.",
        periods=[
            Period(
                fiscal_year=2025,
                fiscal_period="FY",
                period_end_date=date(2025, 12, 31),
                revenue=fig(94827.0, "Total revenues 94,827 97,690 96,773"),
                cost_of_goods_sold=fig(
                    77733.0, "Total cost of revenues 77,733 80,240 79,113"
                ),
                gross_profit=fig(17094.0, "Gross profit 17,094 17,450 17,660"),
                operating_income=fig(
                    4355.0, "Income from operations 4,355 7,076 8,891"
                ),
                net_income=fig(
                    3794.0,
                    "Net income attributable to common stockholders $ 3,794 $ 7,091 $ 14,997",
                ),
            )
        ],
    )


def validation_error() -> ValidationError:
    """A real pydantic ValidationError: a value with no source_quote breaks number_needs_evidence."""
    try:
        ReportedFigure(value=94827.0, reported_unit="millions", source_quote=None)
    except ValidationError as err:
        return err
    raise AssertionError("expected the schema to reject a value without a source_quote")


def connection_error() -> anthropic.APIConnectionError:
    """An SDK error for a request that never reached the API (network down)."""
    return anthropic.APIConnectionError(
        request=httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    )

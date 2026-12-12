"""Extract an IncomeStatement from filing text with the Claude API (structured outputs)."""

import anthropic
from pydantic import ValidationError

from filings_analyst.schema import IncomeStatement

PROMPT = "Extract the income statement from this filing text:\n\n"


class ExtractionError(Exception):
    """The Anthropic API answered, but the output can't be used (truncated, refused, or invalid)."""


def extract_income_statement(
    filing_text: str,
    model: str = "claude-haiku-5-5",
    max_tokens: int = 4096,
    client: anthropic.Anthropic | None = None,
) -> IncomeStatement:
    """Extract an IncomeStatement from filing text with the Claude API (structured outputs).

    The model fills in the IncomeStatement schema; Pydantic validates the result,
    including the rule that every value has a source_quote. This function does not
    check the numbers against the filing: that is checks.py's job.

    Args:
        filing_text: Text of the income statement section of a filing.
        model: Claude model to call.
        max_tokens: Ceiling on output tokens. Too low truncates the JSON (about
            575 tokens per period on the Tesla sample), so leave headroom.
        client: An anthropic.Anthropic client. If None, one is created and reads
            the key from the ANTHROPIC_API_KEY environment variable. Pass a fake
            client in tests.

    Returns:
        The extracted IncomeStatement.

    Raises:
        ExtractionError: The API answered but the output can't be used: the model
            stopped early (max_tokens or refusal), the output failed validation,
            or nothing was parsed.

    SDK errors (authentication, network, rate limits, server errors after the
    SDK's retries) are not caught and pass through unchanged, so callers can
    tell "bad output" apart from "the call failed".
    """
    if client is None:
        client = anthropic.Anthropic()
    try:
        response = client.messages.parse(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": PROMPT + filing_text}],
            output_format=IncomeStatement,
        )
    # Convert only output problems into ExtractionError. API errors (auth, network,
    # rate limits) pass through on purpose, so callers can tell "bad output" apart
    # from "the call failed".
    except ValidationError as err:
        raise ExtractionError(f"output failed validation: {err}") from err
    # Log usage before the checks below, so a truncated or refused response is
    # still measured (that is when knowing how close we got to max_tokens matters)
    print(
        f"input_tokens={response.usage.input_tokens} "
        f"output_tokens={response.usage.output_tokens}"
    )
    if response.stop_reason in ["max_tokens", "refusal"]:
        raise ExtractionError(
            f"model stopped early: stop_reason={response.stop_reason}, max_tokens={max_tokens}"
        )
    if response.parsed_output is None:
        raise ExtractionError(f"no parsed output (stop_reason={response.stop_reason})")
    return response.parsed_output

"""Tests for extract.py. The API is faked with tests/fakes.py: no key, no network, no cost."""

import anthropic
import pytest
from fakes import (
    FakeClient,
    connection_error,
    fake_response,
    tesla_statement,
    validation_error,
)
from pydantic import ValidationError

from filings_analyst.extract import ExtractionError, extract_income_statement


def test_happy_path_returns_statement():
    # Arrange: a FakeClient whose response wraps tesla_statement().
    # Act:     call extract_income_statement with any text and client=your fake.
    # Assert:  the result is the statement (check company_name or a revenue value),
    #          and client.calls[0]["model"] is the model you passed in.
    mock_client = FakeClient(response=fake_response(tesla_statement()))
    stmt = extract_income_statement(
        filing_text="mock filing text",
        model="test-model",
        max_tokens=4096,
        client=mock_client,
    )
    assert stmt.company_name == "Tesla Inc."
    assert mock_client.calls[0]["model"] == "test-model"


def test_truncated_response_raises():
    # A response with parsed_output=None and stop_reason="max_tokens".
    # Assert it raises ExtractionError (use pytest.raises).
    mock_client = FakeClient(
        response=fake_response(parsed_output=None, stop_reason="max_tokens")
    )
    with pytest.raises(
        ExtractionError, match="model stopped early: stop_reason=max_tokens"
    ):
        extract_income_statement(filing_text="mock filing text", client=mock_client)


def test_refusal_response_raises():
    # A response with parsed_output=None and stop_reason="refusal".
    # Assert it raises ExtractionError (use pytest.raises).
    mock_client = FakeClient(
        response=fake_response(parsed_output=None, stop_reason="refusal")
    )
    with pytest.raises(
        ExtractionError, match="model stopped early: stop_reason=refusal"
    ):
        extract_income_statement(filing_text="mock filing text", client=mock_client)


def test_validation_failure_raises():
    # A FakeClient that raises validation_error() when parse is called.
    # Assert your function turns it into ExtractionError.
    mock_client = FakeClient(error=validation_error())
    with pytest.raises(ExtractionError, match="output failed validation") as excinfo:
        extract_income_statement(filing_text="mock filing text", client=mock_client)
    assert isinstance(excinfo.value.__cause__, ValidationError)


def test_sdk_error_passes_through():
    # A FakeClient that raises connection_error().
    # Assert it raises anthropic.APIConnectionError, NOT ExtractionError:
    # this proves you didn't swallow errors that aren't extraction failures.
    mock_client = FakeClient(error=connection_error())
    with pytest.raises(anthropic.APIConnectionError):
        extract_income_statement(filing_text="mock filing text", client=mock_client)

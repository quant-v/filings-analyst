"""HTTP API for filings-analyst: POST /extract."""

import anthropic
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from filings_analyst.extract import ExtractionError, extract_income_statement
from filings_analyst.schema import IncomeStatement

app = FastAPI(title="filings-analyst")


class ExtractRequest(BaseModel):
    filing_text: str = Field(min_length=1, max_length=50_000)


@app.post("/extract")
def extract(request: ExtractRequest) -> IncomeStatement:
    try:
        return extract_income_statement(request.filing_text)
    except ExtractionError as err:
        raise HTTPException(
            status_code=502, detail=f"extraction failed: {err}"
        ) from err
    except anthropic.AuthenticationError:
        raise
    except anthropic.APIError as err:
        raise HTTPException(
            status_code=502, detail="upstream model service unavailable"
        ) from err

# filings-analyst

LLM extraction and Q&A over SEC filings, with evaluation built in.

**Status:** in progress. Income statement extraction and verification checks are under way.

## What it does

1. **Extract**: reads the income statement from a 10-K and returns structured data
   (value, unit and source quote for every figure) using schema-constrained output.
2. **Verify**: deterministic checks in code, not by the model:
   - each number appears on the filing line it was taken from
   - accounting identities hold (revenue minus cost of revenue equals gross profit), within rounding tolerance
3. **Answer questions** over filings with retrieval, measured on a labeled test set (planned).

## Why verification lives in code

Constrained decoding guarantees the *format* of the output, never its *meaning*. A well-formed
wrong number is the most dangerous failure, so every figure must be checkable against its source.

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows; use source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
pytest
```

## Layout

| Path | Contents |
| --- | --- |
| `src/filings_analyst/schema.py` | Pydantic schema: figure, period, statement |
| `src/filings_analyst/checks.py` | Verification checks |
| `src/filings_analyst/extract.py` | Claude API call |
| `tests/` | Tests for the checks |
| `data/samples/` | Public SEC filing excerpts used in tests |
| `notebooks/` | Exploration |

## Data

All data comes from public SEC filings (EDGAR).

# filings-analyst
![CI](https://github.com/quant-v/filings-analyst/actions/workflows/ci.yml/badge.svg)
Extracts financial statements from SEC filings with Claude, then verifies every number in code.

**Status:** income statement extraction works end to end on a real 10-K excerpt, with three
deterministic verification checks and 37 offline tests. Next: an HTTP API (FastAPI), Docker, and a
deployment on AWS. Question answering over filings (RAG) and an evaluation harness follow.

## Why verification lives in code

Structured outputs guarantee the *format* of a model's answer, never its *meaning*. A well-formed
wrong number, such as last year's revenue in this year's field, is the most dangerous failure in
financial data because nothing looks broken. So the model reads and the code verifies: every
extracted figure carries the quote it came from, and deterministic checks test it against the
filing.

## How it works

```
filing text
   │
   ▼
extract_income_statement()      Claude fills in a Pydantic schema (structured outputs);
   │                            Pydantic validates it on return
   ▼
IncomeStatement                 company, periods, and per figure: value, unit, source quote
   │
   ▼
checks.py                       deterministic checks against the filing text
```

### 1. Extraction (`extract.py`)

`extract_income_statement(filing_text)` returns an `IncomeStatement`: for each fiscal period,
revenue, cost of revenue, gross profit, operating income and net income attributable to common stockholders. Every figure has a
value, a reported unit and a `source_quote`, and the schema rejects any value without a quote.

Failures are split by cause, so callers can respond correctly:

| What happened | Result |
| --- | --- |
| The model stopped early (`max_tokens` or a refusal), the output failed validation, or nothing was parsed | `ExtractionError`, with the reason in the message |
| The API call itself failed (authentication, network, rate limits after the SDK's retries) | The SDK's own exception, passed through unchanged |

### 2. Verification (`checks.py`)

| Check | Catches |
| --- | --- |
| `check_figure(label, value, text)` | A number that doesn't appear on the line it was supposedly taken from (a dropped digit, an invented figure) |
| `check_identity(period, tol)` | Revenue − cost of revenue ≠ gross profit, beyond rounding tolerance: a figure from the wrong line or year |
| `check_column(text, label, year, value)` | A real number from the wrong year's column, which the other two checks can miss |

`check_column` handles the formats filings actually use: thousands separators, negatives in
parentheses, em dashes for zero, and dollar signs either standalone (`$ 65,821`) or attached
(`$65,821`). A check returns `None` when it can't decide (for example, the label isn't found),
so "couldn't check" is never mistaken for "failed" or "passed".

## Results on the Tesla FY2025 sample

Run on `data/samples/tesla_fy2025_income_statement.txt` with `claude-haiku-5-5`:

- All 15 figures (5 line items × 3 years) extracted correctly, each with its source line.
- 1,943 input tokens (about 1,000 of them are the schema) and 1,728 output tokens, about 575 per
  period. That is why `max_tokens` defaults to 4096: a quarterly filing with four columns would be
  truncated at 2,000.

## Quickstart

Requires Python 3.10+ and an Anthropic API key.

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Set your key as an environment variable named `ANTHROPIC_API_KEY` (never in code), then run the
extraction once on the Tesla sample. This makes one real, paid API call:

```bash
# Windows PowerShell
$env:PYTHONPATH = "src"
python scripts/try_extract.py

# macOS/Linux
PYTHONPATH=src python scripts/try_extract.py
```

It prints each year's revenue with its source quote, then the full result as JSON.

## Tests

```bash
pytest
```

All tests run offline: the Claude client is replaced by a fake (`tests/fakes.py`) that replays
scripted responses, so the suite needs no API key, makes no network calls and costs nothing. The
extraction tests cover the happy path, truncation, refusal, a validation failure, and an SDK
error that must pass through untranslated. Model quality is measured separately, by the planned
evaluation harness, with real API calls.

## Layout

| Path | Contents |
| --- | --- |
| `src/filings_analyst/schema.py` | Pydantic schema: figure, period, statement |
| `src/filings_analyst/extract.py` | Claude API call and `ExtractionError` |
| `src/filings_analyst/checks.py` | Verification checks and the value parser |
| `tests/` | Tests for the checks and the extraction, plus the fake client |
| `scripts/try_extract.py` | Runs one real extraction on the Tesla sample |
| `data/samples/` | Public SEC filing excerpts |
| `notebooks/` | Exploration |

## Known limitations

- **Repeated labels:** `check_column` uses the first matching line after the header. Labels that
  appear under both revenue and cost of revenue (for example "Energy generation and storage") are
  checked against the revenue line. The extracted totals have unique labels, so they are not
  affected.
- **Footnote markers:** a marker such as `(1)` parses as −1, so a line with one fails the
  column-count guard and returns `None` rather than a wrong answer.
- **Source quotes are not yet verified:** the model normalizes whitespace (tabs become spaces), so
  a quote check must normalize both sides before comparing.
- **Scope:** income statements only, five line items.

## Roadmap

- HTTP API: `POST /extract` (FastAPI), returning the statement with its check results
- Docker image and deployment on AWS, with logging of cost and latency per filing
- Question answering over full filings with retrieval (RAG)
- Evaluation harness: pass rates of each check across many labeled filings

## Data

All data comes from public SEC filings (EDGAR).

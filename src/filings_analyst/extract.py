"""Extract an IncomeStatement from filing text with the Claude API (structured outputs)."""

# TODO: move the client.messages.parse(...) call from Colab into a function:
#
#     def extract_income_statement(filing_text: str, model: str = "claude-haiku-5-5"):
#         ...
#
# Read the API key from the ANTHROPIC_API_KEY environment variable. Never put it in code.

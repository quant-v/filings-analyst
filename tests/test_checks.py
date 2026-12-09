"""Tests for checks.py, built from cases found while developing.

Write one test per case. Each case below caught (or would catch) a real bug.
"""
from pathlib import Path

TESLA = (Path(__file__).parent.parent / "data/samples/tesla_fy2025_income_statement.txt").read_text()

# TODO: write these as pytest functions using check_figure and TESLA:
#   - Gross profit 17,094 passes
#   - Gross profit 7,094 fails (substring of 17,094: the false-pass bug)
#   - Automotive sales 56,267 passes (label appears on two lines)
#   - Total revenues 12,345 fails (number not on the line)
#   - Interest expense -338 passes (filing prints it as (338))
#   - A label that is not in the text returns False, not None

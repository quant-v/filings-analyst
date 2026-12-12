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

def find_header_years(text:str)-> tuple[list[str], int] | None:
    """Find the header line and return a list of years in order and the line index of the years.

    Returns:
        List of years as strings and index of the years, or None if no header is found.
    """
    lines = text.splitlines()
    
    for i, line in enumerate(lines):
        tokens = line.split()
        count = 0
        for token in tokens:
            if token.isdigit() and 1990 <= int(token) <= 2100:
                count += 1
        if count >= 2 and count == len(tokens):  # assume header has at least 2 years
            return tokens, i
    return None

def find_label_line(text: str, header_line: int, label: str) -> str | None:
    """ Begins searching after header_line and Finds the first line containing the label and returns it. If not found, returns None. """
    lines = text.splitlines()
    for line in lines[header_line + 1:]:  # Start searching after the header line
        if label in line:
            return line
    return None

def parse_value(token: str) -> float | None:
    """Parse a token as a float, handling commas and parentheses for negatives. Returns None if the token is not a valid number. Strips , and $ """
    EM_DASH = "\u2014"   # —
    if token == EM_DASH:
        return 0
    token = token.replace(",","")
    token = token.replace("$","")
    multiplier = 1
    if "(" in token:
        multiplier = -1
    token = token.replace("(", "")
    token = token.replace(")", "")
    try: 
        return multiplier * float(token)
    except ValueError:
        return None

def check_column(text: str, label: str, year: str, value: float) -> bool | None:
    """ Find the header and get the year's index. If the year isn't there, return None.
    Find the label's line and parse its numbers, keeping dashes as placeholders. If the label isn't found, or the count doesn't match the header, return None.
    Skips standalone '$'
    Limitation of label appearing twice, find label line only takes first appearance
    Compare the number at that index to the extracted value: True or False.
    """
    header_years = find_header_years(text)
    if header_years is None:
        return None  # No header found
    header_year_list, header_line = header_years
    label_line = find_label_line(text, header_line, label)
    if label_line is None:
        return None  # Label not found
    parsed = []
    for token in label_line.split(label)[1].split():
        if token == '$':
            continue
        parsed_token = parse_value(token)
        if parsed_token is None:
            return None
        parsed.append(parsed_token)
    if len(parsed) != len(header_year_list):
        return None
    try:
        year_index = header_year_list.index(year)
    except ValueError:
        return None
    return parsed[year_index] == value
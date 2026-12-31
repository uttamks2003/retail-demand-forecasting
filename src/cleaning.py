"""Clean the raw sales lines.

Splits the raw table into:
  - sales:   lines that count as demand (the Day 11 target)
  - returns: cancellations and negative-quantity lines, kept for later analysis
and returns a report showing how many rows each rule removed.
"""

import pandas as pd

# Non-product codes confirmed on Day 11 (see README "Data decisions")
NON_PRODUCT_CODES = [
    "POST", "DOT", "M", "m", "C2", "D", "S", "B", "BANK CHARGES",
    "ADJUST", "ADJUST2", "AMAZONFEE", "CRUK", "TEST001", "TEST002",
]


def clean_sales(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Return (sales, returns, report) from the raw table.

    The rules run in a fixed order, so every row is counted in exactly one bucket.
    """
    report = {"raw_rows": len(raw)}

    # Step 1: remove exact duplicate lines from the export
    df = raw.drop_duplicates()
    report["duplicates_removed"] = len(raw) - len(df)

    # Step 2: remove lines with no product description (stock adjustments, not sales)
    before = len(df)
    df = df[df["Description"].notna()]
    report["missing_description_removed"] = before - len(df)

    # Step 3: split out returns. A cancellation invoice starts with 'C';
    # any negative quantity is also a return. Returns are kept separately.
    is_cancellation = df["Invoice"].astype(str).str.startswith("C")
    is_return = is_cancellation | (df["Quantity"] < 0)
    returns = df[is_return]
    report["returns_rows"] = len(returns)
    df = df[~is_return]

    # Step 4: remove non-product codes (fees, adjustments, tests, gift vouchers).
    # Build the codes from the current df, so the row index always matches.
    before = len(df)
    codes = df["StockCode"].astype(str)
    is_non_product = codes.isin(NON_PRODUCT_CODES) | codes.str.startswith("gift_")
    df = df[~is_non_product]
    report["non_product_removed"] = before - len(df)

    # Step 5: remove free items and price errors (no paid demand)
    before = len(df)
    df = df[df["Price"] > 0]
    report["zero_price_removed"] = before - len(df)

    # Step 6: remove zero-quantity lines (negatives were already moved to returns)
    before = len(df)
    df = df[df["Quantity"] > 0]
    report["zero_quantity_removed"] = before - len(df)

    report["sales_rows"] = len(df)

    # Safety check: every raw row must land in exactly one bucket
    dropped = sum(v for k, v in report.items() if k.endswith("_removed"))
    assert len(df) + len(returns) + dropped == len(raw), "Row accounting does not add up"

    return df, returns, report